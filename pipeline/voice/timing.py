import wave
from pathlib import Path

from pipeline.config.models import RenderConfig
from pipeline.voice.base import VoiceError


def wav_duration_ms(path: Path) -> int:
    try:
        with wave.open(str(path), "rb") as handle:
            return round(handle.getnframes() * 1000 / handle.getframerate())
    except (wave.Error, EOFError, OSError, ZeroDivisionError) as error:
        raise VoiceError(f"cannot read WAV duration: {path.name}") from error


def scene_frames(duration_ms: int, render: RenderConfig) -> int:
    """Whole frames for a scene: audio plus padding, floored at the minimum, rounded up."""
    total_ms = max(duration_ms + render.scene_padding_ms, render.min_scene_ms)
    return -(-total_ms * render.fps // 1000)
