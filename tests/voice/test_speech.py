import json
from pathlib import Path

from pipeline.config.models import VoiceConfig
from pipeline.voice.base import VoiceSegment
from pipeline.voice.cache import CachedVoiceProvider, cache_key
from pipeline.voice.kokoro import KokoroVoiceProvider
from pipeline.voice.speech import to_speech
from tests.voice.test_timing import write_wav

CONFIG = VoiceConfig(provider="kokoro", voice="af_heart", speed=1.0)
NARRATION = "CVE-2026-109618 hits 8.4.27 with CVSS 9.2"


def test_cve_id_is_spoken() -> None:
    assert to_speech("CVE-2026-109618") == "C V E 2026, 109618"


def test_version_is_spoken() -> None:
    assert to_speech("8.4.27") == "8 point 4 point 27"


def test_cvss_score_is_spoken() -> None:
    assert to_speech("CVSS 9.2") == "C V S S 9 point 2"


def test_plain_text_unchanged() -> None:
    assert to_speech("Patch your servers today.") == "Patch your servers today."


def test_provider_sends_spoken_text(tmp_path: Path) -> None:
    requests: list[dict[str, object]] = []

    def runner(command: list[str], timeout: int) -> tuple[int, str]:
        request_path = Path(command[-1])
        request = json.loads(request_path.read_text(encoding="utf-8"))
        requests.append(request)
        for segment in request["segments"]:
            write_wav(request_path.parent / segment["out_path"], 0.5)
        return 0, ""

    inner = KokoroVoiceProvider(CONFIG, tmp_path / "voice", runner=runner)
    cached = CachedVoiceProvider(inner, tmp_path / "cache", CONFIG)
    cached.synthesize([VoiceSegment("s1", NARRATION)], tmp_path / "out")

    spoken = to_speech(NARRATION)
    assert requests[0]["segments"][0]["text"] == spoken  # type: ignore[index]
    assert (tmp_path / "cache" / f"{cache_key(spoken, CONFIG)}.wav").exists()
    assert not (tmp_path / "cache" / f"{cache_key(NARRATION, CONFIG)}.wav").exists()
