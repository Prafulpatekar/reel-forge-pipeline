"""Shared formatting of Pydantic validation errors."""

from pydantic import ValidationError


def describe_errors(error: ValidationError) -> str:
    """One line per error as ``<dotted loc>: <msg>``, joined by ``; ``."""
    parts = []
    for item in error.errors():
        location = ".".join(str(p) for p in item["loc"]) or "(root)"
        parts.append(f"{location}: {item['msg']}")
    return "; ".join(parts)
