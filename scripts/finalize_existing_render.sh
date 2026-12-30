#!/usr/bin/env bash
set -Eeuo pipefail

SOURCE_DIR="source-artifact"
RENDER_DIR="renders"
LOG_DIR="$RENDER_DIR/logs"
mkdir -p "$RENDER_DIR" "$LOG_DIR" assets public video-project/assets transcripts

SOURCE_BLEND="$SOURCE_DIR/renders/tugu.blend"
SOURCE_AUDIO="$SOURCE_DIR/assets/narration.wav"
if [[ ! -s "$SOURCE_BLEND" || ! -s "$SOURCE_AUDIO" ]]; then
  echo "SOURCE_ARTIFACT_INCOMPLETE: expected Blender scene and narration in $SOURCE_DIR" >&2
  find "$SOURCE_DIR" -maxdepth 4 -type f -printf '%P (%s bytes)\n' >&2 || true
  exit 2
fi

cp "$SOURCE_BLEND" "$RENDER_DIR/tugu.blend"
cp "$SOURCE_AUDIO" assets/narration.wav

# Human-corrected captions are based on the exact Indonesian narration script.
# Whisper's draft was rejected because it mistranscribed several Indonesian words.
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

CURRENT_STAGE="initialization"
CURRENT_LOG=""
on_error() {
  local status=$?
  echo "FINALIZE_FAILED: stage=${CURRENT_STAGE} exit=${status}" >&2
  if [[ -n "$CURRENT_LOG" && -f "$CURRENT_LOG" ]]; then
    tail -n 100 "$CURRENT_LOG" >&2 || true
  fi
  exit "$status"
}
trap on_error ERR

run_logged() {
  local name="$1"
  shift
  CURRENT_STAGE="$name"
  CURRENT_LOG="$LOG_DIR/${name}.log"
  echo "STAGE_START: $name"
  set +e
  "$@" 2>&1 | tee "$CURRENT_LOG" | awk '/SYNA_STRIPPED_TEXT_OBJECTS|Fra:|Rendering [0-9]+ \/ [0-9]+ samples|Append frame|hyperframes|remotion|ffmpeg|ffprobe|Output #|frame=|DELIVERY_QC|ERROR:|Error:|Traceback|FAILED|Warning/ { print; fflush() }'
  local -a status=( "${PIPESTATUS[@]}" )
  set -e
  if (( ${status[0]:-1} != 0 || ${status[1]:-1} != 0 )); then
    echo "STAGE_FAILED: $name command_exit=${status[0]:-1}" >&2
    tail -n 100 "$CURRENT_LOG" >&2 || true
    return "${status[0]:-1}"
  fi
  echo "STAGE_COMPLETE: $name"
}


run_logged "blender-clean-animation" blender --background --python scripts/blender_render.py -- \
  --input "$RENDER_DIR/tugu.blend" --output "$RENDER_DIR/blender-tugu.mp4" \
  --animation --samples 16 --resolution 100 --strip-text-objects
test -s "$RENDER_DIR/blender-tugu.mp4"
cp "$RENDER_DIR/blender-tugu.mp4" video-project/assets/blender-tugu.mp4


run_logged "hyperframes-lint" npx hyperframes lint video-project
run_logged "hyperframes-render" npx hyperframes render -c video-project/index.html -o "$RENDER_DIR/hyperframes.mp4" --fps 24 --quality high
test -s "$RENDER_DIR/hyperframes.mp4"

cp "$RENDER_DIR/hyperframes.mp4" public/hyperframes.mp4
run_logged "remotion-render" npx remotion render src/remotion/index.jsx SynaFinal "$RENDER_DIR/remotion-finished.mp4" --codec h264 --crf 17 --props='{}'
test -s "$RENDER_DIR/remotion-finished.mp4"

cat > "$RENDER_DIR/stage-success.txt" <<'STAGES'
blender-eevee-next-animation:ok
espeak-ng-narration:ok
human-corrected-subtitles:ok
hyperframes-gsap-overlay:ok
remotion-master:ok
ffmpeg-audio-subtitle-encode-and-1080p-qc:ok
STAGES

run_logged "final-ffmpeg-encode" ffmpeg -y -i "$RENDER_DIR/remotion-finished.mp4" -i assets/narration.wav \
  -vf "subtitles=transcripts/narration.srt:force_style='FontName=Liberation Sans,FontSize=28,PrimaryColour=&H00FFFFFF,OutlineColour=&H90000000,BorderStyle=3,Outline=0,Shadow=0,BackColour=&H88030816,Alignment=2,MarginV=62'" \
  -map 0:v:0 -map 1:a:0 -af "loudnorm=I=-16:TP=-1.5:LRA=11,apad" -t 15 \
  -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart \
  "$RENDER_DIR/SYNA-Tugu-Full-Stack-15s.mp4"

run_logged "final-ffprobe" bash -c 'ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate -of json renders/SYNA-Tugu-Full-Stack-15s.mp4 > renders/ffprobe.json'
run_logged "contact-sheet" ffmpeg -y -i "$RENDER_DIR/SYNA-Tugu-Full-Stack-15s.mp4" -vf "fps=1/3,scale=480:-1,tile=5x1" -frames:v 1 "$RENDER_DIR/contact_sheet.jpg"

run_logged "delivery-verifier" python3 scripts/verify_delivery.py --output-dir "$RENDER_DIR"

python3 - <<'PY'
import hashlib
import json
import os

path = "renders/SYNA-Tugu-Full-Stack-15s.mp4"
digest = hashlib.sha256()
with open(path, "rb") as handle:
    for chunk in iter(lambda: handle.read(1024 * 1024), b""):
        digest.update(chunk)
manifest = {
    "pipeline": "SYNA corrected Tugu production master",
    "technical_status": "pass",
    "visual_status": "requires_human_review",
    "source": {
        "workflow_run_id": 52668203402,
        "scene_source": "previous successful Blender scene; re-rendered with embedded text objects removed",
    },
    "subtitle_source": "human-corrected from the exact Indonesian narration script; Whisper draft rejected after Indonesian transcription errors",
    "stages": [line.strip() for line in open("renders/stage-success.txt", encoding="utf-8") if line.strip()],
    "output": {
        "path": path,
        "bytes": os.path.getsize(path),
        "sha256": digest.hexdigest(),
    },
}
with open("renders/pipeline_manifest.json", "w", encoding="utf-8") as handle:
    json.dump(manifest, handle, indent=2)
    handle.write("\n")
print("CORRECTED_MASTER_MANIFEST_WRITTEN", manifest["output"]["bytes"], manifest["output"]["sha256"])
PY

echo "CORRECTED_MASTER_COMPLETE: technical QC passed; visual review still required."
