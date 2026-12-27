#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "Usage: scripts/transcribe.sh <audio-or-video-file> [output-directory]"
  exit 2
fi

INPUT="$1"
OUT_DIR="${2:-./transcripts}"
MODEL="${WHISPER_MODEL:-base}"

if [[ ! -f "$INPUT" ]]; then
  echo "Input file not found: $INPUT" >&2
  exit 1
fi

mkdir -p "$OUT_DIR"
echo "Running OpenAI Whisper model: $MODEL"
whisper "$INPUT" \
  --model "$MODEL" \
  --task transcribe \
  --output_dir "$OUT_DIR" \
  --output_format all

echo "Transcription files saved in: $OUT_DIR"
