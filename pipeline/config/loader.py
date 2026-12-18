"""Load and validate the YAML config directory into one immutable AppConfig."""

from collections.abc import Hashable
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ValidationError

from pipeline.config.models import (
    AppConfig,
    BrandConfig,
    PlatformsConfig,
    SourcesConfig,
    TopicsConfig,
)


class ConfigError(Exception):
    """A config file is missing, unreadable or invalid. The message names the file and field."""


_FILES: dict[str, tuple[str, type[BaseModel]]] = {
    "brand": ("brand.yaml", BrandConfig),
    "sources": ("sources.yaml", SourcesConfig),
    "topics": ("topics.yaml", TopicsConfig),
    "platforms": ("platforms.yaml", PlatformsConfig),
}


def _describe(error: ValidationError) -> str:
    parts = []
    for item in error.errors():
        location = ".".join(str(p) for p in item["loc"]) or "(root)"
        parts.append(f"{location}: {item['msg']}")
    return "; ".join(parts)


class _UniqueKeySafeLoader(yaml.SafeLoader):
    """SafeLoader that rejects duplicate mapping keys instead of letting the last one win."""

    def construct_mapping(self, node: yaml.MappingNode, deep: bool = False) -> dict[Any, Any]:
        seen: set[Any] = set()
        for key_node, _ in node.value:
            key = self.construct_object(key_node, deep=deep)
            if isinstance(key, Hashable):
                if key in seen:
                    raise yaml.constructor.ConstructorError(
                        None, None, f"duplicate key {key!r}", key_node.start_mark
                    )
                seen.add(key)
        return super().construct_mapping(node, deep=deep)


def _load_file(path: Path, model: type[BaseModel]) -> BaseModel:
    try:
        # Bytes, not text: PyYAML then detects UTF-8 (with or without BOM) and UTF-16,
        # which Windows PowerShell 5.1 writes by default.
        data: Any = yaml.load(path.read_bytes(), Loader=_UniqueKeySafeLoader)  # noqa: S506
    except FileNotFoundError:
        raise ConfigError(f"missing config file: {path.name}") from None
    except (yaml.YAMLError, UnicodeDecodeError) as error:
        raise ConfigError(f"{path.name}: not valid YAML: {error}") from None
    try:
        return model.model_validate(data)
    except ValidationError as error:
        raise ConfigError(f"{path.name}: {_describe(error)}") from None


def load_config(config_dir: Path) -> AppConfig:
    """Read every config file in ``config_dir``, validate it and return the combined config."""
    sections = {key: _load_file(config_dir / name, model) for key, (name, model) in _FILES.items()}
    config = AppConfig.model_validate(sections)
    unknown = config.unknown_source_topics()
    if unknown:
        details = ", ".join(
            f"source {source!r} uses unknown topic {topic!r}" for source, topic in unknown
        )
        raise ConfigError(f"sources.yaml: {details}")
    return config
