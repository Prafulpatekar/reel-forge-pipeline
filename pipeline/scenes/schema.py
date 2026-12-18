"""Export the render-props JSON Schema consumed by the renderer (types and Ajv validation)."""

import json
from pathlib import Path
from typing import Any

from pipeline.scenes.models import RenderProps

SCHEMA_PATH = (
    Path(__file__).resolve().parents[2] / "renderer" / "src" / "schema" / "render-props.schema.json"
)


def _strip_discriminator(node: Any) -> None:
    """Drop ``discriminator``: Ajv rejects its ``mapping``; oneOf plus const suffices."""
    if isinstance(node, dict):
        node.pop("discriminator", None)
        for value in node.values():
            _strip_discriminator(value)
    elif isinstance(node, list):
        for value in node:
            _strip_discriminator(value)


def export_render_props_schema() -> dict[str, Any]:
    schema: dict[str, Any] = RenderProps.model_json_schema(mode="validation")
    _strip_discriminator(schema)
    return schema


def render_schema_text() -> str:
    return json.dumps(export_render_props_schema(), indent=2, sort_keys=True) + "\n"


def main() -> None:
    SCHEMA_PATH.parent.mkdir(parents=True, exist_ok=True)
    with SCHEMA_PATH.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(render_schema_text())


if __name__ == "__main__":
    main()
