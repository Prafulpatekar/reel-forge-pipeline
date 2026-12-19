import json
import logging
from pathlib import Path

import pytest

from pipeline.cli import main
from pipeline.voice.base import VoiceResult, VoiceSegment
from tests.voice.test_timing import write_wav

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "scenes" / "fixtures" / "minimal_reel.json"
CONFIG = ROOT / "config"


class FakeVoice:
    name = "fake"

    def __init__(self) -> None:
        self.received: list[list[str]] = []

    def synthesize(self, segments: list[VoiceSegment], out_dir: Path) -> list[VoiceResult]:
        self.received.append([s.id for s in segments])
        results = []
        for segment in segments:
            path = out_dir / f"{segment.id}.wav"
            write_wav(path, 1.0)
            results.append(VoiceResult(segment.id, path, 1000))
        return results


class FakeRenderer:
    def __init__(self) -> None:
        self.calls: list[tuple[Path, Path, Path]] = []

    def __call__(
        self, props_path: Path, public_dir: Path, out_path: Path, renderer_dir: Path
    ) -> None:
        self.calls.append((props_path, public_dir, out_path))
        out_path.write_bytes(b"mp4")


def run(tmp_path: Path, voice: FakeVoice, renderer: FakeRenderer, cache: Path | None = None) -> int:
    return main(
        ["render", str(FIXTURE), "--out", str(tmp_path / "out"), "--config", str(CONFIG)],
        make_voice=lambda _config: voice,
        render=renderer,
        audio_cache_dir=cache or tmp_path / "cache",
    )


def test_render_runs_pipeline_with_fakes(tmp_path: Path) -> None:
    voice, renderer = FakeVoice(), FakeRenderer()
    assert run(tmp_path, voice, renderer) == 0
    version = tmp_path / "out" / "php-eol" / "v1"
    assert (version / "reel.json").read_bytes() == FIXTURE.read_bytes()
    assert sorted(p.name for p in (version / "audio").glob("*.wav")) == [
        "s1.wav",
        "s2.wav",
        "s3.wav",
        "s4.wav",
        "s5.wav",
        "s6.wav",
    ]
    assert (version / "reel.mp4").read_bytes() == b"mp4"
    props = json.loads((version / "props.json").read_text(encoding="utf-8"))
    assert [s["audio_src"] for s in props["scenes"]] == [
        "audio/s1.wav",
        "audio/s2.wav",
        "audio/s3.wav",
        "audio/s4.wav",
        "audio/s5.wav",
        "audio/s6.wav",
    ]
    assert renderer.calls == [(version / "props.json", version, version / "reel.mp4")]


def test_second_run_makes_new_version_and_hits_cache(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    voice, renderer = FakeVoice(), FakeRenderer()
    run(tmp_path, voice, renderer)
    with caplog.at_level(logging.INFO, logger="pipeline"):
        assert run(tmp_path, voice, renderer) == 0
    assert (tmp_path / "out" / "php-eol" / "v2" / "reel.mp4").is_file()
    assert voice.received == [["s1", "s2", "s3", "s4", "s5", "s6"]]
    assert "voice process did not run" in caplog.text
    assert "cache hit: s1, s2, s3, s4, s5, s6" in caplog.text


def test_invalid_reel_returns_error_without_traceback(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    bad = tmp_path / "bad.json"
    bad.write_text("{}", encoding="utf-8")
    code = main(
        ["render", str(bad), "--out", str(tmp_path / "out"), "--config", str(CONFIG)],
        make_voice=lambda _config: FakeVoice(),
        render=FakeRenderer(),
        audio_cache_dir=tmp_path / "cache",
    )
    assert code == 1
    assert "bad.json" in capsys.readouterr().err


def test_cli_stops_before_render_when_too_long(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    class LongVoice(FakeVoice):
        def synthesize(self, segments: list[VoiceSegment], out_dir: Path) -> list[VoiceResult]:
            results = []
            for segment in segments:
                path = out_dir / f"{segment.id}.wav"
                seconds = 61 / len(segments)
                write_wav(path, seconds)
                results.append(VoiceResult(segment.id, path, round(seconds * 1000)))
            return results

    renderer = FakeRenderer()
    assert run(tmp_path, LongVoice(), renderer) == 1
    assert renderer.calls == []
    assert "the limit is 60 s" in capsys.readouterr().err
    assert (tmp_path / "out" / "php-eol" / "v1" / "props.json").is_file()
