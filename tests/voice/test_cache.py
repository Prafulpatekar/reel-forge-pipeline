import shutil
from pathlib import Path

import pytest

from pipeline.config.models import VoiceConfig
from pipeline.voice.base import VoiceResult, VoiceSegment
from pipeline.voice.cache import CachedVoiceProvider, cache_key
from tests.voice.test_timing import write_wav

BASE = VoiceConfig(provider="kokoro", voice="af_heart", speed=1.0)


class CountingProvider:
    name = "fake"

    def __init__(self) -> None:
        self.received: list[list[str]] = []

    def synthesize(self, segments: list[VoiceSegment], out_dir: Path) -> list[VoiceResult]:
        self.received.append([s.id for s in segments])
        results = []
        for segment in segments:
            path = out_dir / f"{segment.id}.wav"
            write_wav(path, 0.5)
            results.append(VoiceResult(segment.id, path, 500))
        return results


def test_cache_key_changes_with_voice_and_speed() -> None:
    base = cache_key("hello", BASE)
    assert cache_key("hello", BASE.model_copy(update={"voice": "af_bella"})) != base
    assert cache_key("hello", BASE.model_copy(update={"speed": 1.1})) != base
    assert cache_key("other", BASE) != base


def test_cache_key_stable_for_same_input() -> None:
    assert cache_key("hello", BASE) == cache_key("hello", BASE)
    assert len(cache_key("hello", BASE)) == 64


def test_cached_provider_reuses_unchanged_segments(tmp_path: Path) -> None:
    inner = CountingProvider()
    provider = CachedVoiceProvider(inner, tmp_path / "cache", BASE)
    first = [VoiceSegment("a", "one"), VoiceSegment("b", "two")]
    provider.synthesize(first, tmp_path / "out1")
    results = provider.synthesize(
        [VoiceSegment("a", "one"), VoiceSegment("b", "changed")], tmp_path / "out2"
    )
    assert inner.received == [["a", "b"], ["b"]]
    assert [r.id for r in results] == ["a", "b"]
    assert all(r.path.exists() and r.duration_ms == 500 for r in results)
    assert results[0].path == tmp_path / "out2" / "a.wav"


def test_failed_cache_write_never_becomes_a_hit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    real_copyfile = shutil.copyfile

    def crashing_copyfile(src: Path, dst: Path) -> Path:
        if Path(dst).parent.name == "cache":
            Path(dst).write_bytes(b"RIFF-truncated")
            raise OSError("disk full")
        return real_copyfile(src, dst)

    inner = CountingProvider()
    provider = CachedVoiceProvider(inner, tmp_path / "cache", BASE)
    segments = [VoiceSegment("a", "one")]
    monkeypatch.setattr("pipeline.voice.cache.shutil.copyfile", crashing_copyfile)
    with pytest.raises(OSError):
        provider.synthesize(segments, tmp_path / "out1")
    assert list((tmp_path / "cache").iterdir()) == []

    monkeypatch.undo()
    provider.synthesize(segments, tmp_path / "out2")
    assert inner.received == [["a"], ["a"]]
