import json
from pathlib import Path

from pipeline.scenes.schema import SCHEMA_PATH, export_render_props_schema, render_schema_text


def _contains_key(node: object, key: str) -> bool:
    if isinstance(node, dict):
        return key in node or any(_contains_key(v, key) for v in node.values())
    if isinstance(node, list):
        return any(_contains_key(v, key) for v in node)
    return False


def test_committed_schema_is_current() -> None:
    committed = json.loads(Path(SCHEMA_PATH).read_text(encoding="utf-8"))
    assert export_render_props_schema() == committed


def test_schema_has_no_discriminator_keyword() -> None:
    assert not _contains_key(export_render_props_schema(), "discriminator")


def test_committed_schema_bytes_match_exporter_output() -> None:
    # Byte-exact, so a formatter run over the file is caught before CI's format check.
    assert Path(SCHEMA_PATH).read_bytes() == render_schema_text().encode("utf-8")
