from pathlib import Path

from pipeline.config import load_config

REPO_CONFIG = Path(__file__).resolve().parents[2] / "config"


def test_repo_config_is_valid() -> None:
    cfg = load_config(REPO_CONFIG)
    assert cfg.brand.name == "Bytes Explained"
    assert cfg.brand.handle == "@bytesexplained.ai"
    assert {t.id for t in cfg.topics.topics} == {
        "ai-ml",
        "backend",
        "security",
        "agentic",
        "rag",
        "system-design",
    }
    assert cfg.platforms.instagram.enabled
    assert not cfg.platforms.x.enabled
    assert cfg.production.voice.voice == "af_heart"
    assert cfg.production.render.fps == 30


def test_repo_config_has_60s_ceiling() -> None:
    assert load_config(REPO_CONFIG).production.render.max_reel_ms == 60000


def test_repo_config_palette_is_option_a() -> None:
    palette = load_config(REPO_CONFIG).brand.palette
    assert palette.model_dump() == {
        "bg": "#0B0B0F",
        "panel": "#18181B",
        "line": "#27272A",
        "text": "#F4F4F5",
        "muted": "#A1A1AA",
        "accent": "#FACC15",
        "alert": "#EF4444",
        "secondary": "#A1A1AA",
    }
