import wave
from pathlib import Path

from pipeline.config.models import RenderConfig
from pipeline.voice.timing import scene_frames, wav_duration_ms

RENDER = RenderConfig(fps=30, width=1080, height=1920, scene_padding_ms=350, min_scene_ms=2000, max_reel_ms=60000
)


def write_wav(path: Path, seconds: float, rate: int = 24000) -> None:
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes(b"\x00\x00" * int(rate * seconds))


def test_scene_frames_adds_padding_and_rounds_up() -> None:
    assert scene_frames(3000, RENDER) == 101  # ceil(3350 * 30 / 1000)
    assert scene_frames(2001, RENDER) == 71  # ceil(2351 * 30 / 1000)


def test_short_audio_uses_min_scene_length() -> None:
    assert scene_frames(300, RENDER) == 60


def test_wav_duration_ms(tmp_path: Path) -> None:
    path = tmp_path / "a.wav"
    write_wav(path, 0.75)
    assert wav_duration_ms(path) == 750
