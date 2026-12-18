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
