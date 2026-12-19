import json
from pathlib import Path

import jsonschema
import pytest

from pipeline.config import AppConfig, load_config
from pipeline.render.props import ReelTooLongError, build_render_props, check_duration
from pipeline.scenes.models import Reel, ReelError, RenderProps, load_reel
from pipeline.voice.base import VoiceResult

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "tests" / "scenes" / "fixtures" / "minimal_reel.json"
SCHEMA = ROOT / "renderer" / "src" / "schema" / "render-props.schema.json"


@pytest.fixture(scope="module")
def config() -> AppConfig:
    return load_config(ROOT / "config")


def audio_for(reel: Reel, duration_ms: int) -> dict[str, VoiceResult]:
    return {s.id: VoiceResult(s.id, Path(f"{s.id}.wav"), duration_ms) for s in reel.scenes}


def test_frames_follow_audio(config: AppConfig) -> None:
    reel = load_reel(FIXTURE)
    audio = audio_for(reel, 1000)
    audio["s2"] = VoiceResult("s2", Path("s2.wav"), 4000)
    props = build_render_props(reel, audio, config)
    # 1000 ms + 350 ms padding is below the 2000 ms floor; 4000 + 350 = 4350 ms = 130.5 -> 131.
    assert [s.duration_frames for s in props.scenes] == [60, 131, 60, 60, 60, 60]
    assert [s.audio_src for s in props.scenes] == [f"audio/s{n}.wav" for n in range(1, 7)]
    assert (props.fps, props.width, props.height) == (30, 1080, 1920)
    assert props.brand.watermark_text == config.brand.watermark.text
    assert props.brand.handle == config.brand.handle


def test_source_label_dedupes_publishers(config: AppConfig) -> None:
    raw = json.loads(FIXTURE.read_text(encoding="utf-8"))
    base = raw["sources"][0]
    raw["sources"] = [
        {**base, "id": "a", "publisher": "PHP.net"},
        {**base, "id": "b", "publisher": "PHP.net"},
        {**base, "id": "c", "publisher": "NVD"},
        {**base, "id": "d", "publisher": "CISA"},
    ]
    raw["scenes"][0]["source_ids"] = ["a", "b", "c", "d"]
    for scene in raw["scenes"][1:]:
        scene["source_ids"] = ["a"]
    for entry in raw["spine"]:
        entry["excerpt_ids"] = ["a.e1"]
    raw["story"]["status_excerpt_ids"] = ["a.e1"]
    reel = Reel.model_validate(raw)
    props = build_render_props(reel, audio_for(reel, 1000), config)
    assert [s.source_label for s in props.scenes] == ["PHP.net · NVD", *["PHP.net"] * 5]


def test_missing_audio_is_a_reel_error(config: AppConfig) -> None:
    reel = load_reel(FIXTURE)
    audio = audio_for(reel, 1000)
    del audio["s2"]
    with pytest.raises(ReelError, match="s2"):
        build_render_props(reel, audio, config)


def test_props_validate_against_exported_schema(config: AppConfig) -> None:
    reel = load_reel(FIXTURE)
    props = build_render_props(reel, audio_for(reel, 1000), config)
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    jsonschema.validate(props.model_dump(mode="json"), schema)


def test_build_is_deterministic(config: AppConfig) -> None:
    reel = load_reel(FIXTURE)
    first = build_render_props(reel, audio_for(reel, 1234), config).model_dump_json()
    second = build_render_props(reel, audio_for(reel, 1234), config).model_dump_json()
    assert first == second


def test_duration_ceiling_boundary(config: AppConfig) -> None:
    reel = load_reel(FIXTURE)
    props = build_render_props(reel, audio_for(reel, 1000), config)
    scenes = props.scenes

    def with_total_frames(total: int) -> RenderProps:
        first = scenes[0].model_copy(update={"duration_frames": total - 300 * 5})
        rest = [s.model_copy(update={"duration_frames": 300}) for s in scenes[1:]]
        return props.model_copy(update={"scenes": [first, *rest]})

    check_duration(with_total_frames(1800), 60000)
    with pytest.raises(
        ReelTooLongError,
        match=r"reel is 60\.03 s \(1801 frames\); the limit is 60 s \(1800 frames\)",
    ):
        check_duration(with_total_frames(1801), 60000)
