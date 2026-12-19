"""Reel, source and scene models: the single source of truth for scene data.

The renderer's TypeScript types and validation are generated from these models
(see ``pipeline.scenes.schema``), so field names and limits here are a contract.
"""

import re
import unicodedata
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import (
    AfterValidator,
    Field,
    HttpUrl,
    ValidationError,
    field_validator,
    model_validator,
)

from pipeline.config.models import Identifier, Palette, StrictModel
from pipeline.scenes.story import SceneId, SpineEntry, Story, check_spine
from pipeline.validation import describe_errors

_EMOJI_RANGES = ((0x1F000, 0x1FAFF), (0x2600, 0x27BF))


class ReelError(Exception):
    """A reel file is missing, unreadable or invalid. The message names the field path."""


def _plain_text(value: str) -> str:
    """Reject control and format characters (including newlines) and emoji."""
    for char in value:
        code = ord(char)
        category = unicodedata.category(char)
        if (
            category.startswith("C")
            or category == "So"
            or any(low <= code <= high for low, high in _EMOJI_RANGES)
        ):
            raise ValueError(f"narration contains a disallowed character: U+{code:04X}")
    return value


Narration = Annotated[str, Field(min_length=1, max_length=400), AfterValidator(_plain_text)]


class Excerpt(StrictModel):
    id: Identifier
    text: Annotated[str, Field(min_length=1, max_length=600)]


class SourceRef(StrictModel):
    id: Identifier
    publisher: Annotated[str, Field(min_length=1, max_length=80)]
    title: Annotated[str, Field(min_length=1, max_length=200)]
    url: HttpUrl
    excerpts: Annotated[list[Excerpt], Field(min_length=1)]

    @field_validator("url")
    @classmethod
    def _https_only(cls, value: HttpUrl) -> HttpUrl:
        if value.scheme != "https":
            raise ValueError("url must use https")
        if value.username or value.password:
            raise ValueError("url must not contain credentials")
        return value


# A word that is wider than the 920 px content column at the 40 px minimum font size cannot be
# drawn without splitting or clipping. 0.7 em is the width of a capital in Inter ExtraBold, the
# widest case. Keep in step with WIDE_GLYPH_EM and MIN_FONT_SIZE in renderer/src/templates/fit.ts.
MAX_WORD_LENGTH = int(920 // (40 * 0.7))


def _check_words_fit(text: str) -> str:
    for word in text.split():
        if len(word) > MAX_WORD_LENGTH:
            raise ValueError(
                f"words must be at most {MAX_WORD_LENGTH} characters to fit the screen"
            )
    return text


class _SceneBase(StrictModel):
    id: SceneId
    narration: Narration
    source_ids: list[Identifier]


class HookScene(_SceneBase):
    template: Literal["hook"]
    kicker: Annotated[str, Field(min_length=1, max_length=28)]
    headline: Annotated[str, Field(min_length=1, max_length=60)]
    accent: Annotated[str, Field(min_length=1, max_length=20)] | None = None

    _headline_words_fit = field_validator("headline")(_check_words_fit)

    @model_validator(mode="after")
    def _accent_in_headline(self) -> Self:
        if self.accent is None:
            return self
        if self.accent not in self.headline:
            raise ValueError("accent must be a substring of headline")
        # The renderer splits the headline around the accent; a mid-word split shows a gap.
        if not re.search(rf"(?<!\S){re.escape(self.accent)}(?!\S)", self.headline):
            raise ValueError("accent must be a whole word or words of headline")
        return self


class HeadlineScene(_SceneBase):
    template: Literal["headline"]
    title: Annotated[str, Field(min_length=1, max_length=48)]
    summary: Annotated[str, Field(min_length=1, max_length=160)]


class StatScene(_SceneBase):
    template: Literal["stat"]
    value: Annotated[str, Field(min_length=1, max_length=12)]
    label: Annotated[str, Field(min_length=1, max_length=40)]
    context: Annotated[str, Field(min_length=1, max_length=100)]


IssueIcon = Literal[
    "alert", "bug", "clock", "door", "globe", "key", "lock", "memory", "server", "shield"
]


class IssueScene(_SceneBase):
    template: Literal["issue"]
    tag: Annotated[str, Field(min_length=1, max_length=32)]
    title: Annotated[str, Field(min_length=1, max_length=32)]
    points: Annotated[
        list[Annotated[str, Field(min_length=1, max_length=60)]], Field(min_length=1, max_length=3)
    ]
    icon: IssueIcon


class ListScene(_SceneBase):
    template: Literal["list"]
    title: Annotated[str, Field(min_length=1, max_length=40)]
    items: Annotated[
        list[Annotated[str, Field(min_length=1, max_length=40)]], Field(min_length=2, max_length=4)
    ]


class CompareSide(StrictModel):
    label: Annotated[str, Field(min_length=1, max_length=20)]
    text: Annotated[str, Field(min_length=1, max_length=80)]


class CompareScene(_SceneBase):
    template: Literal["compare"]
    title: Annotated[str, Field(min_length=1, max_length=40)]
    left: CompareSide
    right: CompareSide


CodeLanguage = Literal["bash", "php", "python", "javascript", "typescript", "json", "yaml", "text"]


class CodeScene(_SceneBase):
    template: Literal["code"]
    title: Annotated[str, Field(min_length=1, max_length=40)]
    language: CodeLanguage
    # 34 mono characters at the 40 px minimum fill one row of the renderer's code panel; code
    # never wraps.
    lines: Annotated[list[Annotated[str, Field(max_length=34)]], Field(min_length=1, max_length=8)]
    highlight: list[Annotated[int, Field(ge=1)]] = Field(default_factory=list)

    @model_validator(mode="after")
    def _highlight_exists(self) -> Self:
        bad = [n for n in self.highlight if n > len(self.lines)]
        if bad:
            raise ValueError(f"highlight lines {bad} do not exist (code has {len(self.lines)})")
        return self


class StepsScene(_SceneBase):
    template: Literal["steps"]
    title: Annotated[str, Field(min_length=1, max_length=40)]
    steps: Annotated[
        list[Annotated[str, Field(min_length=1, max_length=50)]], Field(min_length=2, max_length=4)
    ]


class OutroScene(_SceneBase):
    template: Literal["outro"]
    cta: Annotated[str, Field(min_length=1, max_length=40)]

    _cta_words_fit = field_validator("cta")(_check_words_fit)


Scene = Annotated[
    HookScene
    | HeadlineScene
    | StatScene
    | IssueScene
    | ListScene
    | CompareScene
    | CodeScene
    | StepsScene
    | OutroScene,
    Field(discriminator="template"),
]


class Reel(StrictModel):
    reel_id: Identifier
    title: Annotated[str, Field(min_length=1, max_length=100)]
    sources: Annotated[list[SourceRef], Field(min_length=1, max_length=10)]
    scenes: Annotated[list[Scene], Field(min_length=3, max_length=12)]
    story: Story
    spine: list[SpineEntry]

    @model_validator(mode="after")
    def _structure(self) -> Self:
        scene_ids = [scene.id for scene in self.scenes]
        duplicates = sorted({i for i in scene_ids if scene_ids.count(i) > 1})
        if duplicates:
            raise ValueError(f"duplicate scene id: {', '.join(duplicates)}")
        if self.scenes[0].template != "hook":
            raise ValueError("the first scene must be a hook")
        if self.scenes[-1].template != "outro":
            raise ValueError("the last scene must be an outro")
        if any(scene.template == "outro" for scene in self.scenes[:-1]):
            raise ValueError("outro must be the last scene only")
        source_ids = {source.id for source in self.sources}
        if len({source.id for source in self.sources}) != len(self.sources):
            raise ValueError("duplicate source id")
        for scene in self.scenes:
            unknown = [sid for sid in scene.source_ids if sid not in source_ids]
            if unknown:
                raise ValueError(f"scene {scene.id} uses unknown source_ids: {', '.join(unknown)}")
        check_spine(self)
        return self


class RenderScene(StrictModel):
    scene: Scene
    audio_src: Annotated[str, Field(pattern=r"^audio/s[0-9]{1,2}\.wav$")]
    duration_frames: Annotated[int, Field(ge=1)]
    source_label: Annotated[str, Field(max_length=80)]


class BrandProps(StrictModel):
    name: Annotated[str, Field(min_length=1, max_length=40)]
    handle: Annotated[str, Field(pattern=r"^@[A-Za-z0-9._]{1,30}$")]
    tagline: Annotated[str, Field(max_length=80)]
    watermark_text: Annotated[str, Field(min_length=1, max_length=40)]
    palette: Palette


class RenderProps(StrictModel):
    fps: Annotated[int, Field(ge=24, le=60)]
    width: Annotated[int, Field(ge=360, le=4096)]
    height: Annotated[int, Field(ge=360, le=4096)]
    brand: BrandProps
    scenes: Annotated[list[RenderScene], Field(min_length=1)]


def load_reel(path: Path) -> Reel:
    """Read and validate a reel JSON file. Raises ``ReelError`` naming the failing field."""
    try:
        raw = path.read_bytes()
    except OSError as error:
        raise ReelError(f"{path.name}: cannot read file: {error.strerror}") from None
    try:
        return Reel.model_validate_json(raw)
    except ValidationError as error:
        if all(item["type"] == "json_invalid" for item in error.errors()):
            raise ReelError(f"{path.name}: not valid JSON: {describe_errors(error)}") from None
        raise ReelError(f"{path.name}: {describe_errors(error)}") from None
