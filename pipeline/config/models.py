"""Typed, validated configuration. Every model is strict (unknown keys fail) and immutable."""

from pathlib import PurePosixPath, PureWindowsPath
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator, model_validator

HexColor = Annotated[str, Field(pattern=r"^#[0-9A-Fa-f]{6}$")]
Identifier = Annotated[str, Field(pattern=r"^[a-z0-9-]{1,64}$")]
NonEmptyText = Annotated[str, Field(min_length=1, max_length=200)]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


def _reject_duplicates(ids: list[str], what: str) -> None:
    seen: set[str] = set()
    for item in ids:
        if item in seen:
            raise ValueError(f"duplicate {what} id: {item}")
        seen.add(item)


class Palette(_Strict):
    bg: HexColor
    panel: HexColor
    line: HexColor
    text: HexColor
    muted: HexColor
    accent: HexColor
    alert: HexColor
    secondary: HexColor


class Watermark(_Strict):
    text: Annotated[str, Field(min_length=1, max_length=40)]
    image: str | None = None

    @field_validator("image")
    @classmethod
    def _relative_path_only(cls, value: str | None) -> str | None:
        if value is None:
            return value
        posix, windows = PurePosixPath(value), PureWindowsPath(value)
        if posix.is_absolute() or windows.is_absolute() or windows.drive or value.startswith("\\"):
            raise ValueError("image must be a relative path")
        if ".." in posix.parts or ".." in windows.parts:
            raise ValueError("image must not contain '..'")
        return value


class BrandConfig(_Strict):
    name: Annotated[str, Field(min_length=1, max_length=40)]
    handle: Annotated[str, Field(pattern=r"^@[A-Za-z0-9._]{1,30}$")]
    tagline: Annotated[str, Field(max_length=80)]
    watermark: Watermark
    palette: Palette


class Source(_Strict):
    id: Identifier
    name: NonEmptyText
    feed_url: HttpUrl
    allowed_hosts: Annotated[list[str], Field(min_length=1)]
    topics: Annotated[list[Identifier], Field(min_length=1)]

    @field_validator("feed_url")
    @classmethod
    def _https_only(cls, value: HttpUrl) -> HttpUrl:
        if value.scheme != "https":
            raise ValueError("feed_url must use https")
        if value.username or value.password:
            raise ValueError("feed_url must not contain credentials")
        return value

    @model_validator(mode="after")
    def _host_is_allowed(self) -> Self:
        if self.feed_url.host not in self.allowed_hosts:
            raise ValueError(f"feed_url host {self.feed_url.host!r} is not in allowed_hosts")
        return self


class SourcesConfig(_Strict):
    sources: Annotated[list[Source], Field(min_length=1)]

    @model_validator(mode="after")
    def _unique_ids(self) -> Self:
        _reject_duplicates([s.id for s in self.sources], "source")
        return self


class Topic(_Strict):
    id: Identifier
    label: NonEmptyText
    keywords: Annotated[list[NonEmptyText], Field(min_length=1)]


class TopicsConfig(_Strict):
    topics: Annotated[list[Topic], Field(min_length=1)]

    @model_validator(mode="after")
    def _unique_ids(self) -> Self:
        _reject_duplicates([t.id for t in self.topics], "topic")
        return self


class PlatformConfig(_Strict):
    enabled: bool
    ssm_prefix: Annotated[str, Field(pattern=r"^/[a-z0-9/_-]+$")]


class PlatformsConfig(_Strict):
    instagram: PlatformConfig
    youtube: PlatformConfig
    threads: PlatformConfig
    x: PlatformConfig


class AppConfig(_Strict):
    brand: BrandConfig
    sources: SourcesConfig
    topics: TopicsConfig
    platforms: PlatformsConfig

    def unknown_source_topics(self) -> list[tuple[str, str]]:
        """(source id, topic id) pairs where a source names a topic that does not exist."""
        known = {t.id for t in self.topics.topics}
        return [(s.id, t) for s in self.sources.sources for t in s.topics if t not in known]
