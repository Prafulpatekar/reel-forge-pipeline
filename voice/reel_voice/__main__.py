import argparse
import json
import sys
from pathlib import Path

from reel_voice import models
from reel_voice.synth import RequestError, load_request, synthesize


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="reel_voice")
    sub = parser.add_subparsers(dest="command", required=True)
    synth = sub.add_parser("synth", help="synthesize the segments in a request file")
    synth.add_argument("request", type=Path)
    sub.add_parser("download", help="download and verify the Kokoro model files")
    args = parser.parse_args(argv)

    try:
        if args.command == "download":
            models.download()
            print(json.dumps({"ok": True}))
            return 0
        request = load_request(args.request)
        synthesize(request, models.load_engine(request.g2p))
    except RequestError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except models.ModelError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({"ok": True}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
