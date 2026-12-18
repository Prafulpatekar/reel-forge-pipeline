from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


class VoiceError(Exception):
    """Synthesis failed or was asked to do something unsafe."""


@dataclass(frozen=True)
class VoiceSegment:
    id: str
    text: str


@dataclass(frozen=True)
class VoiceResult:
    id: str
    path: Path
    duration_ms: int


class VoiceProvider(Protocol):
    name: str

    def synthesize(self, segments: list[VoiceSegment], out_dir: Path) -> list[VoiceResult]: ...
