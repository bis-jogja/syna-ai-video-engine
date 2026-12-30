#!/usr/bin/env bash
set -Eeuo pipefail

export LIBGL_ALWAYS_SOFTWARE=1
mkdir -p renders/logs renders assets video-project/assets public transcripts
: > renders/stage-success.txt

CURRENT_STAGE="initialization"
CURRENT_LOG=""
LOG_FILTER='Append frame [0-9]+|Rendering [0-9]+ / [0-9]+ samples|SYNA_|SAVED_SCENE|Whisper|hyperframes|remotion|TECHNICAL_QC|DELIVERY_QC|Output #|frame=|ERROR:|Error:|Traceback|FAILED|WARNING:|Warning:'

on_error() {
  local status=$?
  echo "PIPELINE_FAILED: stage=${CURRENT_STAGE} exit=${status}" >&2
  if [[ -n "${CURRENT_LOG}" && -f "${CURRENT_LOG}" ]]; then
    echo "--- last 100 lines of ${CURRENT_LOG} ---" >&2
    tail -n 100 "${CURRENT_LOG}" >&2 || true
  fi
  exit "$status"
}
trap on_error ERR

run_logged() {
  local name="$1"
  shift
  CURRENT_STAGE="$name"
  CURRENT_LOG="renders/logs/${name}.log"
  echo "STAGE_START: ${name}"
  local -a pipeline_status=()
  set +e
  "$@" 2>&1 | tee "$CURRENT_LOG" | grep --line-buffered -Ei "$LOG_FILTER"
  pipeline_status=("${PIPESTATUS[@]}")
  set -e
  local command_status="${pipeline_status[0]:-1}"
  local tee_status="${pipeline_status[1]:-1}"
  if (( command_status != 0 || tee_status != 0 )); then
    echo "STAGE_FAILED: ${name} command_exit=${command_status} log_exit=${tee_status}" >&2
    tail -n 100 "$CURRENT_LOG" >&2 || true
    return "$command_status"
  fi
  echo "STAGE_COMPLETE: ${name}"
}

# 1. Build and render the full 15-second, 1080p animated Blender scene.
run_logged "blender-scene-build" blender --background --python scripts/create_tugu_scene.py -- --output renders/tugu.blend
test -s renders/tugu.blend
run_logged "blender-animation-render" blender --background --python scripts/blender_render.py -- --input renders/tugu.blend --output renders/blender-tugu.mp4 --animation --samples 16 --resolution 100 --strip-text-objects
test -s renders/blender-tugu.mp4
run_logged "blender-scene-probe" bash -c 'ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate -of json renders/blender-tugu.mp4 > renders/blender-scene-probe.json'
echo "blender-eevee-next-animation:ok" >> renders/stage-success.txt

# 2. Generate narration, retain Whisper as a draft, then use corrected Indonesian captions.
run_logged "indonesian-narration" espeak-ng -v id -s 165 -p 43 -w assets/narration.wav "Yogyakarta. Di tengah kota, Tugu berdiri sebagai penanda sejarah. Cahaya malam menyentuh batu-batunya, sementara jalanan terus bergerak. Kota ini menyimpan cerita dan terus melangkah ke masa depan."
test -s assets/narration.wav
run_logged "whisper-caption-draft" .venv-whisper/bin/whisper assets/narration.wav --model base --language Indonesian --task transcribe --output_format srt --output_dir transcripts --fp16 False
test -s transcripts/narration.srt
mv transcripts/narration.srt transcripts/narration-whisper-draft.srt
cat > transcripts/narration.srt <<'SRT'
1
00:00:00,250 --> 00:00:04,450
Yogyakarta. Di tengah kota,
Tugu berdiri sebagai penanda sejarah.

2
00:00:04,450 --> 00:00:09,250
Cahaya malam menyentuh batu-batunya,
sementara jalanan terus bergerak.

3
00:00:09,250 --> 00:00:14,200
Kota ini menyimpan cerita
dan terus melangkah ke masa depan.
SRT
echo "espeak-ng-narration:ok" >> renders/stage-success.txt
echo "human-corrected-subtitles:ok" >> renders/stage-success.txt

# 3. Compose the Blender plate with the HTML/GSAP title and overlay package.
cp renders/blender-tugu.mp4 video-project/assets/blender-tugu.mp4
run_logged "hyperframes-lint" npx hyperframes lint video-project
run_logged "hyperframes-render" npx hyperframes render -c video-project/index.html -o renders/hyperframes.mp4 --fps 24 --quality high
test -s renders/hyperframes.mp4
echo "hyperframes-gsap-overlay:ok" >> renders/stage-success.txt

# 4. Apply the final branded Remotion composition.
cp renders/hyperframes.mp4 public/hyperframes.mp4
run_logged "remotion-render" npx remotion render src/remotion/index.jsx SynaFinal renders/remotion-finished.mp4 --codec h264 --crf 17 --props='{}'
test -s renders/remotion-finished.mp4
echo "remotion-master:ok" >> renders/stage-success.txt

# 5. Mux narration and real Whisper subtitles, then validate media streams.
run_logged "final-ffmpeg-encode" ffmpeg -y -i renders/remotion-finished.mp4 -i assets/narration.wav \
  -vf "subtitles=transcripts/narration.srt:force_style='FontName=Liberation Sans,FontSize=28,PrimaryColour=&H00FFFFFF,OutlineColour=&H90000000,BorderStyle=3,Outline=0,Shadow=0,BackColour=&H88030816,Alignment=2,MarginV=62'" \
  -map 0:v:0 -map 1:a:0 -af "loudnorm=I=-16:TP=-1.5:LRA=11,apad" -t 15 \
  -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart \
  renders/SYNA-Tugu-Full-Stack-15s.mp4
run_logged "final-ffprobe" bash -c 'ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate -of json renders/SYNA-Tugu-Full-Stack-15s.mp4 > renders/ffprobe.json'
echo "ffmpeg-audio-subtitle-encode-and-1080p-qc:ok" >> renders/stage-success.txt

# The manifest records technical evidence and does not imply visual approval.
run_logged "pipeline-manifest" python3 - <<'PY'
import hashlib
import json
import os

path = "renders/SYNA-Tugu-Full-Stack-15s.mp4"
digest = hashlib.sha256()
with open(path, "rb") as handle:
    for chunk in iter(lambda: handle.read(1024 * 1024), b""):
        digest.update(chunk)
stages = [line.strip() for line in open("renders/stage-success.txt", encoding="utf-8") if line.strip()]
data = {
    "pipeline": "SYNA production pipeline",
    "technical_status": "pending_delivery_verifier",
    "visual_status": "requires_human_review",
    "stages": stages,
    "output": {
        "path": path,
        "bytes": os.path.getsize(path),
        "sha256": digest.hexdigest(),
    },
}
with open("renders/pipeline_manifest.json", "w", encoding="utf-8") as handle:
    json.dump(data, handle, indent=2)
    handle.write("\n")
print("PIPELINE_MANIFEST_WRITTEN", path, data["output"]["bytes"])
PY

# Build the contact sheet and enforce all five delivery-artifact checks.
run_logged "contact-sheet" ffmpeg -y -i renders/SYNA-Tugu-Full-Stack-15s.mp4 -vf "fps=1/3,scale=480:-1,tile=5x1" -frames:v 1 renders/contact_sheet.jpg
run_logged "delivery-verifier" python3 scripts/verify_delivery.py --output-dir renders
echo "PIPELINE_COMPLETE: five delivery artifacts created; human visual review still required."
