# OpenAI Whisper

SYNA uses the open-source OpenAI Whisper speech-recognition model for transcription and subtitle generation.

## Container installation

The Dockerfile installs Python 3, creates an isolated virtual environment at `/opt/whisper-venv`, and installs the `openai-whisper` package. FFmpeg is installed as a system package and is used by Whisper to decode media.

## Transcribe audio or video

After building/running the container with the project mounted or copied in:

```bash
scripts/transcribe.sh public/audio/sample.mp3
```

Optional output directory:

```bash
scripts/transcribe.sh public/video/sample.mp4 ./transcripts
```

Choose a model with the environment variable:

```bash
WHISPER_MODEL=base scripts/transcribe.sh input.mp3
```

Models include `tiny`, `base`, `small`, `medium`, and `large`. Larger models need substantially more memory and processing time. The default is `base`, a multilingual model suitable for Indonesian transcription. The model weights download on first use and are cached by the runtime.

## Cost and resource notes

- Whisper software is open source and has no per-minute API fee.
- CPU inference can be slow. Model downloads and compute still consume bandwidth, storage, and runner time.
- A free CI runner may have limited memory/time; use `tiny` or `base` for initial tests.
- This repository change configures the Docker image; it does not prove the image has been built or Whisper has run successfully yet.

## Upstream

- https://github.com/openai/whisper
- https://github.com/openai/whisper/blob/main/README.md
