from pathlib import Path

import pytest

BRAND = """\
name: Test Brand
handle: "@test.brand"
tagline: Short tagline
watermark:
  text: "@test.brand"
  image: null
palette:
  bg: "#0A0E17"
  panel: "#131A2A"
  line: "#24304A"
  text: "#F5F7FB"
  muted: "#8D97AD"
  accent: "#FFB020"
  alert: "#FF4757"
  secondary: "#8892D6"
"""

SOURCES = """\
sources:
  - id: example-feed
    name: Example Feed
    feed_url: https://feeds.example.com/rss.xml
    allowed_hosts: [feeds.example.com]
    topics: [security]
"""

TOPICS = """\
topics:
  - id: security
    label: Security
    keywords: [cve, vulnerability]
"""

PLATFORMS = """\
instagram:
  enabled: true
  ssm_prefix: /reel-forge/instagram
youtube:
  enabled: false
  ssm_prefix: /reel-forge/youtube
threads:
  enabled: false
  ssm_prefix: /reel-forge/threads
x:
  enabled: false
  ssm_prefix: /reel-forge/x
"""

PRODUCTION = """\
voice:
  provider: kokoro
  voice: af_heart
  speed: 1.0
render:
  fps: 30
  width: 1080
  height: 1920
  scene_padding_ms: 350
  min_scene_ms: 2000
  max_reel_ms: 60000
"""


def write(directory: Path, name: str, text: str) -> None:
    (directory / name).write_text(text, encoding="utf-8")


@pytest.fixture
def valid_config_dir(tmp_path: Path) -> Path:
    directory = tmp_path / "config"
    directory.mkdir()
    write(directory, "brand.yaml", BRAND)
    write(directory, "sources.yaml", SOURCES)
    write(directory, "topics.yaml", TOPICS)
    write(directory, "platforms.yaml", PLATFORMS)
    write(directory, "production.yaml", PRODUCTION)
    return directory
