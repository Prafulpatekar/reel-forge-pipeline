# reel-voice

Local text-to-speech tool for reel-forge-pipeline. Turns text segments into 24 kHz mono 16-bit WAV
files with [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx). It is a separate project on
Python 3.12 (kokoro-onnx does not support 3.14) and runs locally only, not in Lambda. The main
pipeline calls it as a subprocess.

## Setup

```sh
uv sync --project voice
uv run --project voice python -m reel_voice download
```

`download` fetches the model files (about 350 MB) once into `~/.cache/reel-forge/kokoro/`, outside
the repo. Set `REEL_FORGE_KOKORO_DIR` to use another directory. Files are downloaded to a temporary
file, checked against the SHA-256 constants in `reel_voice/models.py`, then renamed. A mismatch
deletes the file and exits non-zero. The constants were recorded from the first successful download
(trust on first use), so they prove the files have not changed since, not that the first copy was
authentic.

Model licence: Kokoro-82M and the kokoro-onnx model files are Apache-2.0.

## Usage

```sh
uv run --project voice python -m reel_voice synth request.json
```

```json
{
  "voice": "af_heart",
  "speed": 1.0,
  "g2p": "espeak",
  "segments": [{"id": "hook", "text": "Hello.", "out_path": "hook.wav"}]
}
```

- `g2p` is optional: `espeak` (default) or `misaki`.
- Relative `out_path` values resolve against the request file's directory, and every resolved path
  must stay inside it.
- Success prints `{"ok": true}` and exits 0. A bad request exits 2 with one line on stderr. Missing
  or corrupt model files exit 1.

## Pronunciation engine

Pronunciation engine: espeak is final (the owner accepted the voice on 19 Dec 2026). `misaki` was not evaluated and stays optional.

`misaki` is an optional extra that pulls in PyTorch (large): `uv sync --project voice --extra misaki`.
If it is not installed, a request with `g2p: misaki` exits 2 with "install the misaki group".

## Checks

```sh
uv run --project voice ruff check voice
(cd voice && uv run mypy reel_voice tests)
uv run --project voice pytest voice/tests -m "not model"   # add no marker to run the real-model test
```
