import hashlib
import json
import os
import shutil
import uuid
from pathlib import Path

from pipeline.config.models import VoiceConfig
from pipeline.voice.base import VoiceProvider, VoiceResult, VoiceSegment
from pipeline.voice.speech import to_speech
from pipeline.voice.timing import wav_duration_ms


def cache_key(text: str, settings: VoiceConfig) -> str:
    """Hash of the spoken text plus everything that changes the audio."""
    payload = json.dumps(
        [settings.provider, settings.voice, settings.speed, text], separators=(",", ":")
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class CachedVoiceProvider:
    """Reuses audio for unchanged segments; only new text reaches the inner provider."""

    def __init__(self, inner: VoiceProvider, cache_dir: Path, settings: VoiceConfig) -> None:
        self.name = inner.name
        self._inner = inner
        self._cache_dir = cache_dir
        self._settings = settings

    def _cached_path(self, segment: VoiceSegment) -> Path:
        return self._cache_dir / f"{cache_key(to_speech(segment.text), self._settings)}.wav"

    def _store(self, source: Path, destination: Path) -> None:
        """Copy via a temp file and rename, so a crash never leaves a partial cache hit."""
        temporary = self._cache_dir / f".{uuid.uuid4().hex}.tmp"
        try:
            shutil.copyfile(source, temporary)
            os.replace(temporary, destination)
        except BaseException:
            temporary.unlink(missing_ok=True)
            raise

    def synthesize(self, segments: list[VoiceSegment], out_dir: Path) -> list[VoiceResult]:
        self._cache_dir.mkdir(parents=True, exist_ok=True)
        out_dir.mkdir(parents=True, exist_ok=True)
        misses = [s for s in segments if not self._cached_path(s).exists()]
        if misses:
            for result in self._inner.synthesize(misses, out_dir):
                self._store(result.path, self._cached_path(_by_id(misses, result.id)))
        results = []
        for segment in segments:
            target = out_dir / f"{segment.id}.wav"
            shutil.copyfile(self._cached_path(segment), target)
            results.append(VoiceResult(segment.id, target, wav_duration_ms(target)))
        return results


def _by_id(segments: list[VoiceSegment], segment_id: str) -> VoiceSegment:
    return next(s for s in segments if s.id == segment_id)
