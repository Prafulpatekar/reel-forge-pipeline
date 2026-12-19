"""Story metadata and the spine rules that make a reel a story, not a list of facts.

The spine lives on ``Reel`` only; scene models and the render-props schema do not carry it.
Everything here is pure: it reads a validated reel and raises ``ValueError`` naming the rule.
"""

import re
from typing import TYPE_CHECKING, Annotated, Literal, Self, get_args

from pydantic import Field, model_validator

from pipeline.config.models import StrictModel

if TYPE_CHECKING:
    from pipeline.scenes.models import Reel

SceneId = Annotated[str, Field(pattern=r"^s[0-9]{1,2}$")]

StoryType = Literal["library_vuln", "product_vuln", "breach", "outage", "other"]
Beat = Literal["hook", "what_happened", "impact", "response", "action", "outro"]
Audience = Literal["developers", "it_admins", "everyday_users"]
StatusLabel = Literal[
    "fix_available",
    "no_fix_yet",
    "restored",
    "ongoing",
    "contained",
    "investigating",
    "resolved",
]

# (done, not-done) label per story type.
STATUS_LABELS: dict[StoryType, tuple[str, str]] = {
    "library_vuln": ("fix_available", "no_fix_yet"),
    "product_vuln": ("fix_available", "no_fix_yet"),
    "outage": ("restored", "ongoing"),
    "breach": ("contained", "investigating"),
    "other": ("resolved", "ongoing"),
}

BEAT_ORDER: tuple[Beat, ...] = get_args(Beat)
MAX_HOOK_WORDS = 10
MAX_SPOKEN_WORDS = 130
HEDGE_WORDS = ("could", "might", "can")
# "may" is a hedge only in lowercase; capitalised it is usually the month.
CASE_SENSITIVE_HEDGE_WORDS = ("may",)
NEGATED_HEDGES = ("can't", "can\u2019t", "cannot", "could not", "couldn't", "may not", "might not")
NOT_DONE_PHRASES = (
    "still working",
    "working on",
    "not yet fixed",
    "no fix yet",
    "investigating",
    "not yet restored",
    "still down",
    "still being",
)
# A response to a not-done story must not announce that the work is done.
DONE_PHRASES = (
    "fixed",
    "patched",
    "restored",
    "resolved",
    "released a fix",
    "shipped a fix",
)
# Words that negate a done phrase right after them ("has not yet fixed", "nobody has patched").
NEGATORS = (
    "not",
    "never",
    "nobody has",
    "no one has",
    "hasn['\u2019]t",
    "haven['\u2019]t",
    "has not",
    "have not",
)
# Audiences a story of this type must address (None: any one audience is enough).
REQUIRED_AUDIENCE: dict[StoryType, Audience | None] = {
    "library_vuln": "developers",
    "product_vuln": "it_admins",
    "breach": "everyday_users",
    "outage": "everyday_users",
    "other": None,
}


class Story(StrictModel):
    type: StoryType
    status: StatusLabel
    status_excerpt_ids: list[str]
    audiences: Annotated[list[Audience], Field(min_length=1, max_length=3)]

    @model_validator(mode="after")
    def _audiences_unique(self) -> Self:
        if len(set(self.audiences)) != len(self.audiences):
            raise ValueError("audiences must be unique")
        return self


class SpineEntry(StrictModel):
    scene_id: SceneId
    beat: Beat
    excerpt_ids: Annotated[list[str], Field(min_length=1)]
    claim_kind: Literal["reported", "possible"] | None = None
    audience: Audience | None = None


def spoken_word_count(reel: Reel) -> int:
    return sum(len(scene.narration.split()) for scene in reel.scenes)


def _contains_any(text: str, phrases: tuple[str, ...]) -> bool:
    return any(re.search(rf"\b{re.escape(phrase)}\b", text, re.IGNORECASE) for phrase in phrases)


def _has_hedge(text: str) -> bool:
    without_negations = re.sub(
        "|".join(rf"\b{re.escape(phrase)}(?!\w)" for phrase in NEGATED_HEDGES),
        " ",
        text,
        flags=re.IGNORECASE,
    )
    if _contains_any(without_negations, HEDGE_WORDS):
        return True
    return any(re.search(rf"\b{word}\b", without_negations) for word in CASE_SENSITIVE_HEDGE_WORDS)


def _without_negated_done_phrases(text: str) -> str:
    done = "|".join(re.escape(phrase) for phrase in DONE_PHRASES)
    negators = "|".join(NEGATORS)
    return re.sub(rf"\b(?:{negators})\s+(?:yet\s+)?(?:{done})\b", " ", text, flags=re.IGNORECASE)


def _check_order_and_coverage(reel: Reel) -> None:
    if [entry.scene_id for entry in reel.spine] != [scene.id for scene in reel.scenes]:
        raise ValueError("spine must have one entry per scene, in scene order")
    positions = [BEAT_ORDER.index(entry.beat) for entry in reel.spine]
    if positions != sorted(positions):
        raise ValueError(f"spine beats out of order; expected {', '.join(BEAT_ORDER)}")
    missing = [beat for beat in BEAT_ORDER if beat not in {entry.beat for entry in reel.spine}]
    if missing:
        raise ValueError(f"spine is missing beats: {', '.join(missing)}")


def _check_length(reel: Reel) -> None:
    hook_words = len(reel.scenes[0].narration.split())
    if hook_words > MAX_HOOK_WORDS:
        raise ValueError(f"hook narration has {hook_words} words; at most {MAX_HOOK_WORDS}")
    total = spoken_word_count(reel)
    if total > MAX_SPOKEN_WORDS:
        raise ValueError(f"total spoken words {total} exceeds {MAX_SPOKEN_WORDS}")


def _check_excerpts(reel: Reel) -> None:
    known = {f"{source.id}.{excerpt.id}" for source in reel.sources for excerpt in source.excerpts}

    def check_reference(reference: str) -> None:
        if reference.count(".") != 1:
            raise ValueError(f"excerpt id '{reference}' must be '<source_id>.<excerpt_id>'")
        if reference not in known:
            raise ValueError(f"excerpt id '{reference}' does not exist in sources")

    scenes = {scene.id: scene for scene in reel.scenes}
    for entry in reel.spine:
        for reference in entry.excerpt_ids:
            check_reference(reference)
            if reference.split(".")[0] not in scenes[entry.scene_id].source_ids:
                raise ValueError(
                    f"scene {entry.scene_id} cites {reference} but does not list its source"
                )
    for reference in reel.story.status_excerpt_ids:
        check_reference(reference)


def _check_beat_fields(reel: Reel) -> None:
    for entry in reel.spine:
        if (entry.beat == "impact") != (entry.claim_kind is not None):
            raise ValueError(f"scene {entry.scene_id}: claim_kind is required on impact only")
        if (entry.beat == "action") != (entry.audience is not None):
            raise ValueError(f"scene {entry.scene_id}: audience is required on action only")
    narrations = {scene.id: scene.narration for scene in reel.scenes}
    for entry in reel.spine:
        if entry.claim_kind == "possible" and not _has_hedge(narrations[entry.scene_id]):
            raise ValueError(
                f"scene {entry.scene_id}: a possible impact needs a hedge word "
                f"({', '.join((*HEDGE_WORDS, *CASE_SENSITIVE_HEDGE_WORDS))})"
            )


def _check_status(reel: Reel) -> None:
    story = reel.story
    done_label, not_done_label = STATUS_LABELS[story.type]
    if story.status not in (done_label, not_done_label):
        raise ValueError(
            f"status '{story.status}' is not valid for {story.type}; "
            f"use {done_label} or {not_done_label}"
        )
    if story.status == done_label:
        if not story.status_excerpt_ids:
            raise ValueError(f"status '{story.status}' needs at least one status excerpt")
        return
    narrations = {scene.id: scene.narration for scene in reel.scenes}
    response = " ".join(
        narrations[entry.scene_id] for entry in reel.spine if entry.beat == "response"
    )
    if not _contains_any(response, NOT_DONE_PHRASES):
        raise ValueError(
            f"status '{story.status}' means not done; the response must say so "
            f"(for example '{NOT_DONE_PHRASES[0]}')"
        )
    if _contains_any(_without_negated_done_phrases(response), DONE_PHRASES):
        raise ValueError(
            f"status '{story.status}' means not done; the response must not say it is done "
            f"(found a done phrase such as '{DONE_PHRASES[0]}')"
        )


def _check_audiences(reel: Reel) -> None:
    audiences = reel.story.audiences
    required = REQUIRED_AUDIENCE[reel.story.type]
    if required is not None and required not in audiences:
        raise ValueError(f"a {reel.story.type} story must address {required}")
    actions = [entry.audience for entry in reel.spine if entry.beat == "action"]
    if len(actions) > 2:
        raise ValueError("action takes at most 2 scenes")
    if sorted(a for a in actions if a) != sorted(audiences):
        raise ValueError("each story audience needs exactly one action scene")


def check_spine(reel: Reel) -> None:
    """Raise ``ValueError`` naming the first spine rule the reel breaks."""
    _check_order_and_coverage(reel)
    _check_length(reel)
    _check_excerpts(reel)
    _check_beat_fields(reel)
    _check_status(reel)
    _check_audiences(reel)
