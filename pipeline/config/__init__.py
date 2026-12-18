"""Validated project configuration (brand, sources, topics, platforms)."""

from pipeline.config.loader import ConfigError, load_config
from pipeline.config.models import (
    AppConfig,
    BrandConfig,
    Palette,
    PlatformConfig,
    PlatformsConfig,
    Source,
    SourcesConfig,
    Topic,
    TopicsConfig,
    Watermark,
)

__all__ = [
    "AppConfig",
    "BrandConfig",
    "ConfigError",
    "Palette",
    "PlatformConfig",
    "PlatformsConfig",
    "Source",
    "SourcesConfig",
    "Topic",
    "TopicsConfig",
    "Watermark",
    "load_config",
]
