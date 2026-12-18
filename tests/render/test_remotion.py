import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest

from pipeline.render import remotion
from pipeline.render.remotion import RenderError, next_version_dir, render_video


def make_renderer(tmp_path: Path) -> Path:
    cli = tmp_path / "renderer" / "node_modules" / "@remotion" / "cli" / "remotion-cli.js"
    cli.parent.mkdir(parents=True)
    cli.write_text("", encoding="utf-8")
    return tmp_path / "renderer"


def test_next_version_dir_never_overwrites(tmp_path: Path) -> None:
    root = tmp_path / "reel"
    first = next_version_dir(root)
    assert first == root / "v1"
    assert first.is_dir()
    (root / "v3").mkdir()
    assert next_version_dir(root) == root / "v4"


def test_missing_executable_raises_render_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(shutil, "which", lambda _name: None)
    with pytest.raises(RenderError, match=r"install Node\.js 22\.12\+"):
        render_video(tmp_path / "p.json", tmp_path, tmp_path / "o.mp4", make_renderer(tmp_path))


def test_missing_renderer_install_raises_render_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(shutil, "which", lambda _name: "node")
    with pytest.raises(RenderError, match="run npm ci in renderer/"):
        render_video(tmp_path / "p.json", tmp_path, tmp_path / "o.mp4", tmp_path / "empty")


def test_render_uses_argument_list_without_shell(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[tuple[list[str], dict[str, Any]]] = []

    def fake_run(command: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        calls.append((command, kwargs))
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(shutil, "which", lambda _name: "node")
    monkeypatch.setattr(remotion.subprocess, "run", fake_run)
    renderer = make_renderer(tmp_path)
    render_video(tmp_path / "p.json", tmp_path / "pub", tmp_path / "o.mp4", renderer)
    command, kwargs = calls[0]
    assert command[0] == "node"
    assert command[2:5] == ["render", "src/index.ts", "Reel"]
    assert "--props" in command
    assert "--public-dir" in command
    assert kwargs["shell"] is False
    assert kwargs["cwd"] == renderer
    assert kwargs["timeout"] == 1800


def test_failed_render_includes_stderr_tail(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    stderr = "HEAD-MARKER" + "x" * 5000 + "TAIL-MARKER"

    def fake_run(command: list[str], **_kwargs: Any) -> subprocess.CompletedProcess[str]:
        return subprocess.CompletedProcess(command, 1, "", stderr)

    monkeypatch.setattr(shutil, "which", lambda _name: "node")
    monkeypatch.setattr(remotion.subprocess, "run", fake_run)
    with pytest.raises(RenderError) as raised:
        render_video(tmp_path / "p.json", tmp_path, tmp_path / "o.mp4", make_renderer(tmp_path))
    message = str(raised.value)
    assert "TAIL-MARKER" in message
    assert "HEAD-MARKER" not in message
    assert len(message) < 1200


def test_render_timeout_raises_render_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fake_run(command: list[str], **_kwargs: Any) -> subprocess.CompletedProcess[str]:
        raise subprocess.TimeoutExpired(command, 1800)

    monkeypatch.setattr(shutil, "which", lambda _name: "node")
    monkeypatch.setattr(remotion.subprocess, "run", fake_run)
    with pytest.raises(RenderError, match="timed out"):
        render_video(tmp_path / "p.json", tmp_path, tmp_path / "o.mp4", make_renderer(tmp_path))
