import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray

from reel_voice import models
from reel_voice.synth import RequestError, load_request, synthesize

VOICE_DIR = Path(__file__).resolve().parent.parent


class FakeEngine:
    """Returns a 0.5 s, 440 Hz sine wave at 24 kHz."""

    def create(
        self, text: str, voice: str, speed: float, lang: str
    ) -> tuple[NDArray[np.float32], int]:
        t = np.arange(12000, dtype=np.float32) / 24000
        return (0.5 * np.sin(2 * np.pi * 440 * t)).astype(np.float32), 24000


def write_request(tmp_path: Path, segments: list[dict[str, str]], **extra: object) -> Path:
    path = tmp_path / "request.json"
    path.write_text(
        json.dumps({"voice": "af_heart", "speed": 1.0, "segments": segments, **extra}),
        encoding="utf-8",
    )
    return path


def test_writes_one_wav_per_segment(tmp_path: Path) -> None:
    request_path = write_request(
        tmp_path,
        [
            {"id": "a", "text": "Hello.", "out_path": "a.wav"},
            {"id": "b", "text": "World.", "out_path": "sub/b.wav"},
        ],
    )
    synthesize(load_request(request_path), FakeEngine())
    for name in ("a.wav", "sub/b.wav"):
        with wave.open(str(tmp_path / name), "rb") as wav:
            assert wav.getframerate() == 24000
            assert wav.getnchannels() == 1
            assert wav.getsampwidth() == 2
            assert wav.getnframes() == 12000


def test_clips_out_of_range_samples(tmp_path: Path) -> None:
    class Loud:
        def create(
            self, text: str, voice: str, speed: float, lang: str
        ) -> tuple[NDArray[np.float32], int]:
            return np.array([2.0, -2.0], dtype=np.float32), 24000

    request_path = write_request(tmp_path, [{"id": "a", "text": "x", "out_path": "a.wav"}])
    synthesize(load_request(request_path), Loud())
    with wave.open(str(tmp_path / "a.wav"), "rb") as wav:
        samples = np.frombuffer(wav.readframes(2), dtype="<i2")
    assert samples.tolist() == [32767, -32767]


@pytest.mark.parametrize("bad", ["../escape.wav", "/abs/escape.wav", "a/../../escape.wav"])
def test_rejects_out_path_outside_request_dir(tmp_path: Path, bad: str) -> None:
    request_path = write_request(tmp_path, [{"id": "a", "text": "Hi.", "out_path": bad}])
    with pytest.raises(RequestError):
        load_request(request_path)


def test_rejects_empty_text(tmp_path: Path) -> None:
    request_path = write_request(tmp_path, [{"id": "a", "text": "  ", "out_path": "a.wav"}])
    with pytest.raises(RequestError):
        load_request(request_path)


def test_rejects_unknown_g2p_and_bad_speed(tmp_path: Path) -> None:
    seg = [{"id": "a", "text": "Hi.", "out_path": "a.wav"}]
    with pytest.raises(RequestError):
        load_request(write_request(tmp_path, seg, g2p="other"))
    with pytest.raises(RequestError):
        load_request(write_request(tmp_path, seg, speed=0))


def test_g2p_defaults_to_espeak(tmp_path: Path) -> None:
    request = load_request(
        write_request(tmp_path, [{"id": "a", "text": "Hi.", "out_path": "a.wav"}])
    )
    assert request.g2p == "espeak"


def test_cli_bad_request_exits_2(tmp_path: Path) -> None:
    bad = tmp_path / "request.json"
    bad.write_text("{not json", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-m", "reel_voice", "synth", str(bad)],
        capture_output=True,
        text=True,
        cwd=VOICE_DIR,
        check=False,
    )
    assert result.returncode == 2
    assert len(result.stderr.strip().splitlines()) == 1


@pytest.mark.model
@pytest.mark.skipif(not models.model_files_present(), reason="Kokoro model files not downloaded")
def test_real_model_says_hello(tmp_path: Path) -> None:
    request_path = write_request(
        tmp_path, [{"id": "a", "text": "Hello from Bytes Explained.", "out_path": "a.wav"}]
    )
    synthesize(load_request(request_path), models.load_engine("espeak"))
    with wave.open(str(tmp_path / "a.wav"), "rb") as wav:
        duration = wav.getnframes() / wav.getframerate()
    assert 1.0 <= duration <= 4.0
