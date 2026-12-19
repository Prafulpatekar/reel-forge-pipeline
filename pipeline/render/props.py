from pipeline.config import AppConfig
from pipeline.scenes.models import BrandProps, Reel, ReelError, RenderProps, RenderScene
from pipeline.voice.base import VoiceResult
from pipeline.voice.timing import scene_frames


class ReelTooLongError(Exception):
    """The rendered reel, padding included, is over the configured ceiling."""


_MAX_SOURCE_LABELS = 2
_LABEL_SEPARATOR = " · "
_LABEL_MAX_CHARS = 80  # RenderScene.source_label limit


def _source_label(reel: Reel, source_ids: list[str]) -> str:
    publishers = {source.id: source.publisher for source in reel.sources}
    unique = list(dict.fromkeys(publishers[source_id] for source_id in source_ids))
    return _LABEL_SEPARATOR.join(unique[:_MAX_SOURCE_LABELS])[:_LABEL_MAX_CHARS]


def build_render_props(reel: Reel, audio: dict[str, VoiceResult], config: AppConfig) -> RenderProps:
    """Combine a validated reel with measured audio into the props the renderer consumes."""
    render = config.production.render
    brand = config.brand
    scenes = []
    for scene in reel.scenes:
        result = audio.get(scene.id)
        if result is None:
            raise ReelError(f"no audio for scene {scene.id}")
        scenes.append(
            RenderScene(
                scene=scene,
                audio_src=f"audio/{scene.id}.wav",
                duration_frames=scene_frames(result.duration_ms, render),
                source_label=_source_label(reel, scene.source_ids),
            )
        )
    return RenderProps(
        fps=render.fps,
        width=render.width,
        height=render.height,
        brand=BrandProps(
            name=brand.name,
            handle=brand.handle,
            tagline=brand.tagline,
            watermark_text=brand.watermark.text,
            palette=brand.palette,
        ),
        scenes=scenes,
    )


def check_duration(props: RenderProps, max_reel_ms: int) -> None:
    """Refuse a reel whose rendered length exceeds the ceiling. One frame over fails."""
    total_frames = sum(scene.duration_frames for scene in props.scenes)
    if total_frames * 1000 > max_reel_ms * props.fps:
        raise ReelTooLongError(
            f"reel is {total_frames / props.fps:.2f} s ({total_frames} frames); "
            f"the limit is {max_reel_ms / 1000:.0f} s ({max_reel_ms * props.fps // 1000} frames)"
        )
