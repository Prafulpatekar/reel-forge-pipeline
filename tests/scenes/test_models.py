import copy
import json
from pathlib import Path
from typing import Any

import pytest

from pipeline.scenes import ReelError, load_reel

FIXTURE = Path(__file__).parent / "fixtures" / "minimal_reel.json"


def _data() -> dict[str, Any]:
    return copy.deepcopy(json.loads(FIXTURE.read_text(encoding="utf-8")))


def _load(tmp_path: Path, data: dict[str, Any]) -> Any:
    path = tmp_path / "reel.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return load_reel(path)


def test_minimal_reel_loads() -> None:
    reel = load_reel(FIXTURE)
    assert reel.reel_id == "php-eol"
    assert [s.template for s in reel.scenes] == [
        "hook",
        "headline",
        "list",
        "headline",
        "steps",
        "outro",
    ]


def test_unknown_template_rejected(tmp_path: Path) -> None:
    data = _data()
    data["scenes"][1]["template"] = "poem"
    with pytest.raises(ReelError, match=r"scenes\.1"):
        _load(tmp_path, data)


def test_text_over_limit_names_field(tmp_path: Path) -> None:
    data = _data()
    data["scenes"][0]["headline"] = "x" * 61
    data["scenes"][0]["accent"] = None
    with pytest.raises(ReelError, match=r"scenes\.0\.hook\.headline"):
        _load(tmp_path, data)


def test_duplicate_scene_ids_rejected(tmp_path: Path) -> None:
    data = _data()
    data["scenes"][1]["id"] = "s1"
    with pytest.raises(ReelError, match="duplicate"):
        _load(tmp_path, data)


def test_first_scene_must_be_hook(tmp_path: Path) -> None:
    data = _data()
    data["scenes"][0], data["scenes"][1] = data["scenes"][1], data["scenes"][0]
    with pytest.raises(ReelError, match="first scene"):
        _load(tmp_path, data)


def test_last_scene_must_be_outro(tmp_path: Path) -> None:
    data = _data()
    data["scenes"][4], data["scenes"][5] = data["scenes"][5], data["scenes"][4]
    with pytest.raises(ReelError, match="outro"):
        _load(tmp_path, data)


def test_unknown_source_id_rejected(tmp_path: Path) -> None:
    data = _data()
    data["scenes"][1]["source_ids"] = ["nope"]
    with pytest.raises(ReelError, match="nope"):
        _load(tmp_path, data)


def test_accent_must_be_in_headline(tmp_path: Path) -> None:
    data = _data()
    data["scenes"][0]["accent"] = "missing"
    with pytest.raises(ReelError, match="accent"):
        _load(tmp_path, data)


def test_accent_must_start_and_end_on_word_boundaries(tmp_path: Path) -> None:
    data = _data()
    data["scenes"][0].update(headline="Patch CVE-2024-1234 now", accent="CVE-2024")
    with pytest.raises(ReelError, match="whole word"):
        _load(tmp_path, data)
    data["scenes"][0]["accent"] = "CVE-2024-1234"
    assert _load(tmp_path, data).scenes[0].accent == "CVE-2024-1234"


def _code_scene(highlight: list[int]) -> dict[str, Any]:
    return {
        "id": "s2",
        "template": "code",
        "narration": "Run this.",
        "source_ids": ["php-net"],
        "title": "Upgrade",
        "language": "bash",
        "lines": ["a", "b"],
        "highlight": highlight,
    }


def test_code_highlight_out_of_range_rejected(tmp_path: Path) -> None:
    data = _data()
    data["scenes"][1] = _code_scene([3])
    with pytest.raises(ReelError, match="highlight"):
        _load(tmp_path, data)


def test_code_highlight_in_range_accepted(tmp_path: Path) -> None:
    data = _data()
    data["scenes"][1] = _code_scene([1, 2])
    assert _load(tmp_path, data).scenes[1].highlight == [1, 2]


# 34 mono characters at the 40 px minimum is all one row of the code panel holds (renderer
# Code template); longer lines would wrap.
CODE_LINE_MAX = 34


def test_code_line_over_max_rejected(tmp_path: Path) -> None:
    data = _data()
    scene = _code_scene([])
    scene["lines"] = ["x" * (CODE_LINE_MAX + 1)]
    data["scenes"][1] = scene
    with pytest.raises(ReelError, match="lines"):
        _load(tmp_path, data)


def test_code_line_at_max_accepted(tmp_path: Path) -> None:
    data = _data()
    scene = _code_scene([])
    scene["lines"] = ["x" * CODE_LINE_MAX]
    data["scenes"][1] = scene
    assert _load(tmp_path, data).scenes[1].lines == ["x" * CODE_LINE_MAX]


@pytest.mark.parametrize("narration", ["Patch now 🔥", "a\x00b", "two\nlines", "bell \u2602"])
def test_narration_rejects_emoji_and_control_chars(tmp_path: Path, narration: str) -> None:
    data = _data()
    data["scenes"][1]["narration"] = narration
    with pytest.raises(ReelError):
        _load(tmp_path, data)


def test_non_https_source_rejected(tmp_path: Path) -> None:
    data = _data()
    data["sources"][0]["url"] = "http://www.php.net/"
    with pytest.raises(ReelError, match="https"):
        _load(tmp_path, data)


def test_invalid_json_is_reel_error(tmp_path: Path) -> None:
    path = tmp_path / "reel.json"
    path.write_text("{", encoding="utf-8")
    with pytest.raises(ReelError, match="JSON"):
        load_reel(path)


def _scene(data: dict[str, Any], template: str) -> dict[str, Any]:
    return next(s for s in data["scenes"] if s["template"] == template)


def test_hook_headline_with_unfittable_word_rejected(tmp_path: Path) -> None:
    data = _data()
    _scene(data, "hook").update(headline="x" * 33, accent=None)
    with pytest.raises(ReelError, match="headline"):
        _load(tmp_path, data)


def test_outro_cta_with_unfittable_word_rejected(tmp_path: Path) -> None:
    data = _data()
    _scene(data, "outro")["cta"] = "y" * 33
    with pytest.raises(ReelError, match="cta"):
        _load(tmp_path, data)


def test_long_but_fittable_word_accepted(tmp_path: Path) -> None:
    data = _data()
    _scene(data, "hook").update(headline="Unauthenticated " + "x" * 32, accent=None)
    _load(tmp_path, data)


def test_php2shell_reference_reel_loads() -> None:
    reel = load_reel(Path(__file__).parents[2] / "examples" / "php2shell" / "reel.json")
    assert reel.scenes


def test_iis_reference_reel_loads() -> None:
    reel = load_reel(Path(__file__).parents[2] / "examples" / "iis-oob-2026" / "reel.json")
    assert reel.scenes
