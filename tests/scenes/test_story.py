import copy
import json
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from pipeline.scenes import Reel, spoken_word_count

FIXTURE = Path(__file__).parent / "fixtures" / "minimal_reel.json"


def valid_reel() -> dict[str, Any]:
    """A valid product_vuln reel with all six beats and one it_admins action scene."""
    return copy.deepcopy(json.loads(FIXTURE.read_text(encoding="utf-8")))


def assert_rejected(data: dict[str, Any], match: str) -> None:
    with pytest.raises(ValidationError, match=match):
        Reel.model_validate(data)


def narrate(data: dict[str, Any], scene_id: str, text: str) -> None:
    next(s for s in data["scenes"] if s["id"] == scene_id)["narration"] = text


def test_valid_reel_passes() -> None:
    reel = Reel.model_validate(valid_reel())
    assert spoken_word_count(reel) <= 130


def test_spine_must_cover_every_scene_in_order() -> None:
    missing = valid_reel()
    del missing["spine"][2]
    assert_rejected(missing, "one entry per scene")
    swapped = valid_reel()
    swapped["spine"][1]["scene_id"], swapped["spine"][2]["scene_id"] = "s3", "s2"
    assert_rejected(swapped, "one entry per scene")


def test_beats_out_of_order_rejected() -> None:
    data = valid_reel()
    data["spine"][1]["beat"], data["spine"][2]["beat"] = "impact", "what_happened"
    data["spine"][1]["claim_kind"], data["spine"][2]["claim_kind"] = "reported", None
    assert_rejected(data, "out of order")


def test_missing_beat_rejected() -> None:
    data = valid_reel()
    data["spine"][3]["beat"] = "impact"
    data["spine"][3]["claim_kind"] = "reported"
    assert_rejected(data, "missing beats: response")


def test_hook_over_10_words_rejected() -> None:
    data = valid_reel()
    narrate(data, "s1", "one two three four five six seven eight nine ten eleven")
    assert_rejected(data, "hook narration has 11 words")


def test_hook_of_10_words_passes() -> None:
    data = valid_reel()
    narrate(data, "s1", "one two three four five six seven eight nine ten")
    Reel.model_validate(data)


def test_total_spoken_words_over_130_rejected() -> None:
    data = valid_reel()
    narrate(data, "s2", " ".join(["word"] * 60))
    narrate(data, "s4", " ".join(["word"] * 60))
    assert_rejected(data, "exceeds 130")


def test_claim_kind_required_on_impact_only() -> None:
    no_claim = valid_reel()
    no_claim["spine"][2]["claim_kind"] = None
    assert_rejected(no_claim, "claim_kind is required on impact only")
    stray = valid_reel()
    stray["spine"][1]["claim_kind"] = "reported"
    assert_rejected(stray, "claim_kind is required on impact only")


def test_audience_required_on_action_only() -> None:
    no_audience = valid_reel()
    no_audience["spine"][4]["audience"] = None
    assert_rejected(no_audience, "audience is required on action only")
    stray = valid_reel()
    stray["spine"][1]["audience"] = "it_admins"
    assert_rejected(stray, "audience is required on action only")


def test_possible_impact_without_hedge_rejected() -> None:
    data = valid_reel()
    data["spine"][2]["claim_kind"] = "possible"
    assert_rejected(data, "hedge word")


def test_possible_impact_with_could_passes() -> None:
    data = valid_reel()
    data["spine"][2]["claim_kind"] = "possible"
    narrate(data, "s3", "Sites still running it Could miss safety updates.")
    Reel.model_validate(data)


def test_status_label_must_match_type() -> None:
    data = valid_reel()
    data["story"]["status"] = "restored"
    assert_rejected(data, "not valid for product_vuln")


def test_done_status_needs_evidence() -> None:
    data = valid_reel()
    data["story"]["status_excerpt_ids"] = []
    assert_rejected(data, "needs at least one status excerpt")


def test_not_done_status_requires_not_done_phrase() -> None:
    data = valid_reel()
    data["story"]["status"] = "no_fix_yet"
    narrate(data, "s4", "Microsoft fixed it.")
    assert_rejected(data, "means not done")
    narrate(data, "s4", "Engineers are still working on a fix.")
    Reel.model_validate(data)


@pytest.mark.parametrize(
    "text",
    [
        "Microsoft fixed it after working on it for weeks.",
        "Microsoft patched it; police are investigating the attackers.",
    ],
)
def test_not_done_status_rejects_done_phrase(text: str) -> None:
    data = valid_reel()
    data["story"]["status"] = "no_fix_yet"
    narrate(data, "s4", text)
    assert_rejected(data, "must not say it is done")


@pytest.mark.parametrize(
    "text",
    [
        "Engineers have not yet fixed it.",
        "Service is not yet restored.",
        "Nobody has patched it yet; engineers are still working on it.",
    ],
)
def test_not_done_status_accepts_negated_done_phrase(text: str) -> None:
    data = valid_reel()
    data["story"]["status"] = "no_fix_yet"
    narrate(data, "s4", text)
    Reel.model_validate(data)


@pytest.mark.parametrize(
    "text",
    [
        "Attackers can't be stopped and will steal everything.",
        "In May attackers stole every password.",
        "Attackers cannot be stopped and will steal everything.",
    ],
)
def test_possible_impact_negation_or_month_is_not_a_hedge(text: str) -> None:
    data = valid_reel()
    data["spine"][2]["claim_kind"] = "possible"
    narrate(data, "s3", text)
    assert_rejected(data, "hedge word")


def test_audience_rules_by_type() -> None:
    breach = valid_reel()
    breach["story"].update(type="breach", status="contained")
    assert_rejected(breach, "must address everyday_users")
    library = valid_reel()
    library["story"]["type"] = "library_vuln"
    assert_rejected(library, "must address developers")


def test_action_scenes_one_per_audience() -> None:
    twice = valid_reel()
    twice["scenes"].insert(5, {**twice["scenes"][4], "id": "s7"})
    twice["spine"].insert(5, {**twice["spine"][4], "scene_id": "s7"})
    assert_rejected(twice, "exactly one action scene")
    three = valid_reel()
    three["story"]["audiences"] = ["it_admins", "developers", "everyday_users"]
    for index, audience in ((5, "developers"), (6, "everyday_users")):
        three["scenes"].insert(index, {**three["scenes"][4], "id": f"s{index + 2}"})
        three["spine"].insert(
            index, {**three["spine"][4], "scene_id": f"s{index + 2}", "audience": audience}
        )
    assert_rejected(three, "at most 2")


def test_unqualified_excerpt_id_rejected() -> None:
    data = valid_reel()
    data["spine"][1]["excerpt_ids"] = ["e1"]
    assert_rejected(data, "must be '<source_id>.<excerpt_id>'")


def test_unknown_excerpt_rejected() -> None:
    data = valid_reel()
    data["spine"][1]["excerpt_ids"] = ["msrc.e9"]
    assert_rejected(data, "msrc.e9")


def test_excerpt_outside_scene_sources_rejected() -> None:
    data = valid_reel()
    data["scenes"][1]["source_ids"] = []
    assert_rejected(data, "does not list its source")


def test_status_excerpts_must_exist() -> None:
    data = valid_reel()
    data["story"]["status_excerpt_ids"] = ["php-net.e9"]
    assert_rejected(data, "php-net.e9")
