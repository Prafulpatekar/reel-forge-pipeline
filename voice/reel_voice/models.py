"""Kokoro model files: location, verified download, and engine construction."""

import hashlib
import os
import tempfile
import urllib.request
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from reel_voice.synth import Engine, RequestError

RELEASE_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1"
MODEL_NAME = "kokoro-v1.0.onnx"
VOICES_NAME = "voices-v1.0.bin"
# Trust on first use: recorded from the first successful download, verified on every later one.
MODEL_SHA256 = "beb0d1848dee9a49da392cc3df26958d46cfa35d321edf434f52949153f0df3a"
VOICES_SHA256 = "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d"
DOWNLOAD_TIMEOUT_S = 60
DOWNLOAD_ATTEMPTS = 3
_CHUNK = 1024 * 1024


class ModelError(RuntimeError):
    """Model files are missing or failed verification."""


def cache_dir() -> Path:
    override = os.environ.get("REEL_FORGE_KOKORO_DIR")
    return Path(override) if override else Path.home() / ".cache" / "reel-forge" / "kokoro"


def model_files_present() -> bool:
    return (cache_dir() / MODEL_NAME).is_file() and (cache_dir() / VOICES_NAME).is_file()


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(_CHUNK):
            digest.update(chunk)
    return digest.hexdigest()


def _fetch(name: str, expected: str, target_dir: Path) -> None:
    target = target_dir / name
    url = f"{RELEASE_URL}/{name}"  # https constant; no user input
    fd, tmp_name = tempfile.mkstemp(dir=target_dir, suffix=".part")
    tmp = Path(tmp_name)
    try:
        with (
            os.fdopen(fd, "wb") as out,
            urllib.request.urlopen(url, timeout=DOWNLOAD_TIMEOUT_S) as response,  # noqa: S310
        ):
            declared = int(response.headers.get("Content-Length", "-1"))
            while chunk := response.read(_CHUNK):
                out.write(chunk)
            written = out.tell()
        if 0 <= declared != written:
            raise OSError(f"truncated download: {written} of {declared} bytes")
        actual = _sha256(tmp)
        if expected and actual != expected:
            raise ModelError(f"SHA-256 mismatch for {name}: got {actual}")
        tmp.replace(target)
        if not expected:
            print(f"{name} sha256 (record in models.py): {actual}")
    finally:
        tmp.unlink(missing_ok=True)


def download() -> None:
    target_dir = cache_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    for name, expected in ((MODEL_NAME, MODEL_SHA256), (VOICES_NAME, VOICES_SHA256)):
        existing = target_dir / name
        if existing.is_file() and (not expected or _sha256(existing) == expected):
            continue
        for attempt in range(1, DOWNLOAD_ATTEMPTS + 1):
            try:
                _fetch(name, expected, target_dir)
                break
            except OSError as exc:  # timeouts and connection errors; a hash mismatch is final
                if attempt == DOWNLOAD_ATTEMPTS:
                    raise ModelError(f"download of {name} failed: {exc}") from exc


class _KokoroEngine:
    def __init__(self, g2p: str) -> None:
        if not model_files_present():
            raise ModelError("model files missing; run: python -m reel_voice download")
        from kokoro_onnx import Kokoro

        self._kokoro = Kokoro(str(cache_dir() / MODEL_NAME), str(cache_dir() / VOICES_NAME))
        self._g2p = None
        if g2p == "misaki":
            try:
                from misaki import en, espeak
            except ImportError as exc:
                raise RequestError(
                    "install the misaki group (uv sync --extra misaki) to use g2p 'misaki'"
                ) from exc
            self._g2p = en.G2P(
                trf=False, british=False, fallback=espeak.EspeakFallback(british=False)
            )

    def create(
        self, text: str, voice: str, speed: float, lang: str
    ) -> tuple[NDArray[np.float32], int]:
        if self._g2p is not None:
            phonemes, _ = self._g2p(text)
            samples, rate = self._kokoro.create(
                phonemes, voice=voice, speed=speed, is_phonemes=True
            )
        else:
            samples, rate = self._kokoro.create(text, voice=voice, speed=speed, lang=lang)
        return np.asarray(samples, dtype=np.float32), int(rate)


def load_engine(g2p: str) -> Engine:
    return _KokoroEngine(g2p)
