import json
import re
import shutil
import subprocess
from collections.abc import Callable
from pathlib import Path

from pipeline.config.models import VoiceConfig
from pipeline.voice.base import VoiceError, VoiceResult, VoiceSegment
from pipeline.voice.speech import to_speech
from pipeline.voice.timing import wav_duration_ms

Runner = Callable[[list[str], int], tuple[int, str]]

_SEGMENT_ID = re.compile(r"^[a-z0-9-]{1,64}$")
_TIMEOUT_SECONDS = 600
_STDERR_TAIL_CHARS = 500


def _run(command: list[str], timeout: int) -> tuple[int, str]:
    try:
        completed = subprocess.run(  # noqa: S603 - fixed argument list, shell=False
            command, shell=False, capture_output=True, text=True, timeout=timeout, check=False
        )
    except subprocess.TimeoutExpired as error:
        raise VoiceError(f"voice tool timed out after {timeout}s") from error
    return completed.returncode, completed.stderr


class KokoroVoiceProvider:
    name = "kokoro"

    def __init__(
        self, config: VoiceConfig, voice_project: Path, runner: Runner = _run
    ) -> None:
        self._config = config
        self._voice_project = voice_project
        self._runner = runner

    def synthesize(self, segments: list[VoiceSegment], out_dir: Path) -> list[VoiceResult]:
        for segment in segments:
            if not _SEGMENT_ID.fullmatch(segment.id):
                raise VoiceError(f"invalid segment id: {segment.id[:70]!r}")
        uv = shutil.which("uv")
        if uv is None:
            raise VoiceError("uv executable not found")
        out_dir.mkdir(parents=True, exist_ok=True)
        request_path = out_dir / "request.json"
        request = {
            "voice": self._config.voice,
            "speed": self._config.speed,
            "segments": [
                {"id": s.id, "text": to_speech(s.text), "out_path": f"{s.id}.wav"}
                for s in segments
            ],
        }
        request_path.write_text(json.dumps(request), encoding="utf-8")
        command = [
            uv, "run", "--project", str(self._voice_project),
            "python", "-m", "reel_voice", "synth", str(request_path),
        ]  # fmt: skip
        code, stderr = self._runner(command, _TIMEOUT_SECONDS)
        if code != 0:
            tail = stderr.strip()[-_STDERR_TAIL_CHARS:]
            raise VoiceError(f"voice tool failed (exit {code}): {tail}")
        results = []
        for segment in segments:
            path = out_dir / f"{segment.id}.wav"
            if not path.is_file():
                raise VoiceError(f"voice tool produced no audio for segment {segment.id}")
            results.append(VoiceResult(segment.id, path, wav_duration_ms(path)))
        return results
