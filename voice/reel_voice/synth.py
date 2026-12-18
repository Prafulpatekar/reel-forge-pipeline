"""Request validation and WAV writing. The engine is injected so tests need no model."""

import json
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Protocol

import numpy as np
from numpy.typing import NDArray

LANG = "en-us"
SAMPLE_RATE = 24000


class RequestError(ValueError):
    """The request file is malformed or unsafe."""


class Engine(Protocol):
    def create(
        self, text: str, voice: str, speed: float, lang: str
    ) -> tuple[NDArray[np.float32], int]: ...


@dataclass(frozen=True)
class Segment:
    id: str
    text: str
    out_path: Path  # absolute, verified inside the request directory


@dataclass(frozen=True)
class SynthRequest:
    voice: str
    speed: float
    g2p: Literal["espeak", "misaki"]
    segments: list[Segment]


def _text(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise RequestError(f"{field} must be a non-empty string")
    return value


def _resolve_inside(base: Path, raw: str) -> Path:
    resolved = (base / raw).resolve()
    if not resolved.is_relative_to(base):
        raise RequestError(f"out_path escapes the request directory: {raw}")
    return resolved


def parse_request(data: object, base_dir: Path) -> SynthRequest:
    if not isinstance(data, dict):
        raise RequestError("request must be a JSON object")
    base = base_dir.resolve()
    voice = _text(data.get("voice"), "voice")
    speed = data.get("speed")
    if isinstance(speed, bool) or not isinstance(speed, int | float) or not 0.5 <= speed <= 2.0:
        raise RequestError("speed must be a number between 0.5 and 2.0")
    g2p = data.get("g2p", "espeak")
    if g2p not in ("espeak", "misaki"):
        raise RequestError("g2p must be 'espeak' or 'misaki'")
    raw_segments = data.get("segments")
    if not isinstance(raw_segments, list) or not raw_segments:
        raise RequestError("segments must be a non-empty list")
    segments: list[Segment] = []
    seen: set[Path] = set()
    for item in raw_segments:
        if not isinstance(item, dict):
            raise RequestError("each segment must be an object")
        out_path = _resolve_inside(base, _text(item.get("out_path"), "out_path"))
        if out_path in seen:
            raise RequestError(f"duplicate out_path: {out_path.name}")
        seen.add(out_path)
        segments.append(
            Segment(_text(item.get("id"), "id"), _text(item.get("text"), "text"), out_path)
        )
    return SynthRequest(voice=voice, speed=float(speed), g2p=g2p, segments=segments)


def load_request(path: Path) -> SynthRequest:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise RequestError(f"cannot read request: {exc}") from exc
    return parse_request(data, path.parent)


def _write_wav(path: Path, samples: NDArray[np.float32], rate: int) -> None:
    pcm = (np.clip(samples, -1.0, 1.0) * 32767.0).astype("<i2")
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(pcm.tobytes())


def synthesize(request: SynthRequest, engine: Engine) -> None:
    for segment in request.segments:
        samples, rate = engine.create(segment.text, request.voice, request.speed, LANG)
        _write_wav(segment.out_path, samples, rate)
