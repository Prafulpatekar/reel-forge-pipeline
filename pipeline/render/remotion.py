import shutil
import subprocess
from pathlib import Path

_RENDER_TIMEOUT_SECONDS = 1800
_STDERR_TAIL_CHARS = 1000
_CLI_RELATIVE_PATH = Path("node_modules") / "@remotion" / "cli" / "remotion-cli.js"


class RenderError(Exception):
    """Rendering could not start or the renderer failed."""


def next_version_dir(reel_root: Path) -> Path:
    """Create and return the next unused ``v{n}`` directory; existing versions are never reused."""
    reel_root.mkdir(parents=True, exist_ok=True)
    numbers = [
        int(entry.name[1:])
        for entry in reel_root.iterdir()
        if entry.name.startswith("v") and entry.name[1:].isdecimal()
    ]
    number = max(numbers, default=0) + 1
    while True:
        candidate = reel_root / f"v{number}"
        try:
            candidate.mkdir()
        except FileExistsError:
            number += 1
            continue
        return candidate


def render_video(props_path: Path, public_dir: Path, out_path: Path, renderer_dir: Path) -> None:
    """Render the ``Reel`` composition to an MP4 with the locally installed Remotion CLI."""
    node = shutil.which("node")
    if node is None:
        raise RenderError("node executable not found: install Node.js 22.12+")
    cli = renderer_dir / _CLI_RELATIVE_PATH
    if not cli.is_file():
        raise RenderError("renderer not installed: run npm ci in renderer/")
    command = [
        node,
        str(cli),
        "render",
        "src/index.ts",
        "Reel",
        str(out_path.resolve()),
        "--props",
        str(props_path.resolve()),
        "--public-dir",
        str(public_dir.resolve()),
    ]
    try:
        completed = subprocess.run(  # noqa: S603 - fixed argument list, shell=False
            command,
            shell=False,
            cwd=renderer_dir,
            capture_output=True,
            text=True,
            timeout=_RENDER_TIMEOUT_SECONDS,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        raise RenderError(f"render timed out after {_RENDER_TIMEOUT_SECONDS}s") from error
    if completed.returncode != 0:
        tail = completed.stderr.strip()[-_STDERR_TAIL_CHARS:]
        raise RenderError(f"render failed (exit {completed.returncode}): {tail}")
