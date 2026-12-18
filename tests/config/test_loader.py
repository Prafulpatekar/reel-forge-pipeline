from pathlib import Path

import pytest
from pydantic import ValidationError

from pipeline.config import ConfigError, load_config
from tests.config.conftest import BRAND, PRODUCTION, SOURCES, TOPICS, write


def test_valid_config_loads(valid_config_dir: Path) -> None:
    cfg = load_config(valid_config_dir)
    assert cfg.brand.handle == "@test.brand"
    assert cfg.platforms.instagram.enabled is True
    assert cfg.sources.sources[0].topics == ["security"]


def test_missing_file_names_it(valid_config_dir: Path) -> None:
    (valid_config_dir / "topics.yaml").unlink()
    with pytest.raises(ConfigError, match=r"topics\.yaml"):
        load_config(valid_config_dir)


def test_utf8_bom_is_accepted(valid_config_dir: Path) -> None:
    path = valid_config_dir / "brand.yaml"
    path.write_bytes(b"\xef\xbb\xbf" + path.read_bytes())
    assert load_config(valid_config_dir).brand.name == "Test Brand"


def test_unknown_key_names_file_and_key(valid_config_dir: Path) -> None:
    write(valid_config_dir, "brand.yaml", BRAND + "pallete: {}\n")
    with pytest.raises(ConfigError) as error:
        load_config(valid_config_dir)
    assert "brand.yaml" in str(error.value)
    assert "pallete" in str(error.value)


def test_bad_hex_colour_rejected(valid_config_dir: Path) -> None:
    write(valid_config_dir, "brand.yaml", BRAND.replace('"#FFB020"', '"FFB020"'))
    with pytest.raises(ConfigError, match="accent"):
        load_config(valid_config_dir)


def test_bad_handle_rejected(valid_config_dir: Path) -> None:
    write(
        valid_config_dir,
        "brand.yaml",
        BRAND.replace('handle: "@test.brand"', 'handle: "test brand"'),
    )
    with pytest.raises(ConfigError, match="handle"):
        load_config(valid_config_dir)


def test_http_feed_rejected(valid_config_dir: Path) -> None:
    write(valid_config_dir, "sources.yaml", SOURCES.replace("https://feeds", "http://feeds"))
    with pytest.raises(ConfigError, match="https"):
        load_config(valid_config_dir)


def test_feed_host_must_be_allowed(valid_config_dir: Path) -> None:
    write(
        valid_config_dir,
        "sources.yaml",
        SOURCES.replace("[feeds.example.com]", "[other.example.com]"),
    )
    with pytest.raises(ConfigError, match="allowed_hosts"):
        load_config(valid_config_dir)


def test_duplicate_source_ids_rejected(valid_config_dir: Path) -> None:
    entry = SOURCES.split("sources:\n", 1)[1]
    write(valid_config_dir, "sources.yaml", SOURCES + entry)
    with pytest.raises(ConfigError, match="duplicate"):
        load_config(valid_config_dir)


def test_duplicate_topic_ids_rejected(valid_config_dir: Path) -> None:
    entry = TOPICS.split("topics:\n", 1)[1]
    write(valid_config_dir, "topics.yaml", TOPICS + entry)
    with pytest.raises(ConfigError, match="duplicate"):
        load_config(valid_config_dir)


def test_source_unknown_topic_rejected(valid_config_dir: Path) -> None:
    write(
        valid_config_dir, "sources.yaml", SOURCES.replace("topics: [security]", "topics: [cooking]")
    )
    with pytest.raises(ConfigError) as error:
        load_config(valid_config_dir)
    assert "sources.yaml" in str(error.value)
    assert "cooking" in str(error.value)


def test_watermark_image_traversal_rejected(valid_config_dir: Path) -> None:
    write(valid_config_dir, "brand.yaml", BRAND.replace("image: null", 'image: "../secret.png"'))
    with pytest.raises(ConfigError, match="image"):
        load_config(valid_config_dir)


def test_watermark_image_absolute_rejected(valid_config_dir: Path) -> None:
    write(valid_config_dir, "brand.yaml", BRAND.replace("image: null", 'image: "/etc/passwd"'))
    with pytest.raises(ConfigError, match="image"):
        load_config(valid_config_dir)


def test_python_tag_is_not_executed(valid_config_dir: Path, tmp_path: Path) -> None:
    marker = tmp_path / "pwned"
    payload = f"!!python/object/apply:pathlib.Path.touch [{marker.as_posix()!r}]\n"
    write(valid_config_dir, "brand.yaml", payload)
    with pytest.raises(ConfigError, match=r"brand\.yaml"):
        load_config(valid_config_dir)
    assert not marker.exists()


def test_config_is_frozen(valid_config_dir: Path) -> None:
    cfg = load_config(valid_config_dir)
    with pytest.raises(ValidationError):
        cfg.brand.name = "Changed"  # type: ignore[misc]


def test_duplicate_top_level_key_rejected(valid_config_dir: Path) -> None:
    extra = "instagram:\n  enabled: false\n  ssm_prefix: /reel-forge/instagram\n"
    path = valid_config_dir / "platforms.yaml"
    write(valid_config_dir, "platforms.yaml", path.read_text(encoding="utf-8") + extra)
    with pytest.raises(ConfigError) as error:
        load_config(valid_config_dir)
    assert "platforms.yaml" in str(error.value)
    assert "duplicate key 'instagram'" in str(error.value)


def test_duplicate_nested_key_rejected(valid_config_dir: Path) -> None:
    write(valid_config_dir, "brand.yaml", BRAND + '  accent: "#000000"\n')
    with pytest.raises(ConfigError, match="duplicate key 'accent'"):
        load_config(valid_config_dir)


def test_utf16_file_is_accepted(valid_config_dir: Path) -> None:
    (valid_config_dir / "brand.yaml").write_bytes(BRAND.encode("utf-16"))
    assert load_config(valid_config_dir).brand.name == "Test Brand"


def test_feed_url_with_credentials_rejected(valid_config_dir: Path) -> None:
    write(valid_config_dir, "sources.yaml", SOURCES.replace("https://", "https://user:pw@"))
    with pytest.raises(ConfigError, match="credentials"):
        load_config(valid_config_dir)


def test_production_loads(valid_config_dir: Path) -> None:
    production = load_config(valid_config_dir).production
    assert production.voice.provider == "kokoro"
    assert production.voice.voice == "af_heart"
    assert production.voice.speed == 1.0
    assert production.render.fps == 30
    assert (production.render.width, production.render.height) == (1080, 1920)
    assert production.render.scene_padding_ms == 350
    assert production.render.min_scene_ms == 2000


def test_voice_speed_out_of_range_rejected(valid_config_dir: Path) -> None:
    write(valid_config_dir, "production.yaml", PRODUCTION.replace("speed: 1.0", "speed: 3.0"))
    with pytest.raises(ConfigError, match="speed"):
        load_config(valid_config_dir)


def test_unknown_voice_provider_rejected(valid_config_dir: Path) -> None:
    write(
        valid_config_dir,
        "production.yaml",
        PRODUCTION.replace("provider: kokoro", "provider: sarvam"),
    )
    with pytest.raises(ConfigError, match="provider"):
        load_config(valid_config_dir)
