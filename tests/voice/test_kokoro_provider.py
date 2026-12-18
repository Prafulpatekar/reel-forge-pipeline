import json
from pathlib import Path

import pytest

from pipeline.config.models import VoiceConfig
from pipeline.voice.base import VoiceError, VoiceSegment
from pipeline.voice.kokoro import KokoroVoiceProvider
from tests.voice.test_timing import write_wav

CONFIG = VoiceConfig(provider="kokoro", voice="af_heart", speed=1.0)


def test_builds_request_and_measures_output(tmp_path: Path) -> None:
    commands: list[list[str]] = []

    def runner(command: list[str], timeout: int) -> tuple[int, str]:
        commands.append(command)
        request_path = Path(command[-1])
        request = json.loads(request_path.read_text(encoding="utf-8"))
        assert request["voice"] == "af_heart"
        assert request["speed"] == 1.0
        assert "g2p" not in request
        for segment in request["segments"]:
            write_wav(request_path.parent / segment["out_path"], 0.75)
        return 0, ""

    provider = KokoroVoiceProvider(CONFIG, tmp_path / "voice", runner=runner)
    out_dir = tmp_path / "out"
    results = provider.synthesize([VoiceSegment("hook", "Hello there")], out_dir)

    assert results[0].path == out_dir / "hook.wav"
    assert results[0].duration_ms == 750
    command = commands[0]
    assert command[1:7] == ["run", "--project", str(tmp_path / "voice"), "python", "-m", "reel_voice"]
    assert command[7] == "synth"
    assert command[-1] == str(out_dir / "request.json")


def test_failed_tool_raises_voice_error_with_stderr_tail(tmp_path: Path) -> None:
    def runner(command: list[str], timeout: int) -> tuple[int, str]:
        return 1, "x" * 2000 + "model file missing"

    provider = KokoroVoiceProvider(CONFIG, tmp_path, runner=runner)
    with pytest.raises(VoiceError) as caught:
        provider.synthesize([VoiceSegment("a", "hi")], tmp_path / "out")
    message = str(caught.value)
    assert "model file missing" in message
    assert len(message) < 700


@pytest.mark.parametrize("bad_id", ["../evil", "A", "a/b", "", "x" * 65, "a.b"])
def test_rejects_unsafe_segment_ids(tmp_path: Path, bad_id: str) -> None:
    def runner(command: list[str], timeout: int) -> tuple[int, str]:
        raise AssertionError("runner must not be called")

    provider = KokoroVoiceProvider(CONFIG, tmp_path, runner=runner)
    with pytest.raises(VoiceError):
        provider.synthesize([VoiceSegment(bad_id, "hi")], tmp_path / "out")
