"""Command line entry point: ``reel render <reel.json>``."""

import argparse
import logging
import shutil
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

from pipeline.config import AppConfig, ConfigError, load_config
from pipeline.render.props import ReelTooLongError, build_render_props, check_duration
from pipeline.render.remotion import RenderError, next_version_dir, render_video
from pipeline.scenes.models import ReelError, load_reel
from pipeline.voice.base import VoiceError, VoiceProvider, VoiceResult, VoiceSegment
from pipeline.voice.cache import CachedVoiceProvider
from pipeline.voice.kokoro import KokoroVoiceProvider

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG_DIR = REPO_ROOT / "config"
DEFAULT_OUT_DIR = Path("out")
AUDIO_CACHE_DIR = REPO_ROOT / "out" / ".audio-cache"
VOICE_PROJECT_DIR = REPO_ROOT / "voice"
RENDERER_DIR = REPO_ROOT / "renderer"

log = logging.getLogger("pipeline")

VoiceFactory = Callable[[AppConfig], VoiceProvider]
Renderer = Callable[[Path, Path, Path, Path], None]


def kokoro_voice(config: AppConfig) -> VoiceProvider:
    return KokoroVoiceProvider(config.production.voice, VOICE_PROJECT_DIR)


class _RecordingProvider:
    """Remembers which segments reached the real provider, so the log can tell hits from misses."""

    def __init__(self, inner: VoiceProvider) -> None:
        self.name = inner.name
        self.synthesized: list[str] = []
        self._inner = inner

    def synthesize(self, segments: list[VoiceSegment], out_dir: Path) -> list[VoiceResult]:
        self.synthesized.extend(s.id for s in segments)
        return self._inner.synthesize(segments, out_dir)


def _render_command(
    args: argparse.Namespace,
    make_voice: VoiceFactory,
    render: Renderer,
    audio_cache_dir: Path,
) -> None:
    config = load_config(args.config)
    reel_path: Path = args.reel
    reel = load_reel(reel_path)
    version_dir = next_version_dir(args.out / reel.reel_id)
    log.info("rendering %s into %s", reel.reel_id, version_dir)

    recorder = _RecordingProvider(make_voice(config))
    voice = CachedVoiceProvider(recorder, audio_cache_dir, config.production.voice)
    segments = [VoiceSegment(scene.id, scene.narration) for scene in reel.scenes]
    results = voice.synthesize(segments, version_dir / "audio")
    hits = [s.id for s in segments if s.id not in recorder.synthesized]
    log.info("voice: cache hit: %s", ", ".join(hits) if hits else "none")
    if recorder.synthesized:
        log.info("voice: synthesized %s (voice process ran)", ", ".join(recorder.synthesized))
    else:
        log.info("voice: voice process did not run")

    props = build_render_props(reel, {r.id: r for r in results}, config)
    shutil.copyfile(reel_path, version_dir / "reel.json")
    props_path = version_dir / "props.json"
    props_path.write_text(props.model_dump_json(indent=2), encoding="utf-8")
    check_duration(props, config.production.render.max_reel_ms)
    out_path = version_dir / "reel.mp4"
    render(props_path, version_dir, out_path, RENDERER_DIR)
    log.info("wrote %s", out_path)


def main(
    argv: Sequence[str] | None = None,
    *,
    make_voice: VoiceFactory = kokoro_voice,
    render: Renderer = render_video,
    audio_cache_dir: Path = AUDIO_CACHE_DIR,
) -> int:
    parser = argparse.ArgumentParser(prog="reel")
    commands = parser.add_subparsers(dest="command", required=True)
    render_parser = commands.add_parser("render", help="render a reel JSON file to an MP4")
    render_parser.add_argument("reel", type=Path)
    render_parser.add_argument("--out", type=Path, default=DEFAULT_OUT_DIR)
    render_parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_DIR)
    args = parser.parse_args(argv)

    if not logging.getLogger().handlers:
        logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stderr)
    try:
        _render_command(args, make_voice, render, audio_cache_dir)
    except (ConfigError, ReelError, ReelTooLongError, VoiceError, RenderError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
