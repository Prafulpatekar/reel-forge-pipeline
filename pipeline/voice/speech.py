import re

_CVE = re.compile(r"\bCVE-(\d{4})-(\d{4,})\b")
_DOTTED_NUMBER = re.compile(r"\b\d+(?:\.\d+)+\b")
_CVSS = re.compile(r"\bCVSS\b")


def to_speech(text: str) -> str:
    """Rewrite exact facts so the voice reads them aloud naturally.

    Applied right before synthesis only; the narration stays exact for the fact check.
    """
    text = _CVE.sub(r"C V E \1, \2", text)
    text = _CVSS.sub("C V S S", text)
    return _DOTTED_NUMBER.sub(lambda match: match.group().replace(".", " point "), text)
