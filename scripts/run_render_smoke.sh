#!/usr/bin/env bash
set -Eeuo pipefail

mkdir -p renders/smoke
export LIBGL_ALWAYS_SOFTWARE=1

for tool in blender ffmpeg ffprobe espeak-ng; do
  command -v "$tool" >/dev/null 2>&1 || {
    echo "MISSING_TOOL: $tool" >&2
    exit 1
  }
done

echo "SMOKE_STAGE: build procedural Tugu scene"
blender --background --python scripts/create_tugu_scene.py -- --output renders/smoke/tugu.blend

echo "SMOKE_STAGE: render one representative frame at reduced preview resolution"
blender --background --python scripts/blender_render.py -- \
  --input renders/smoke/tugu.blend \
  --output renders/smoke/frame.png \
  --frame 180 --samples 8 --resolution 50

test -s renders/smoke/frame.png

echo "SMOKE_STAGE: synthesize Indonesian audio and encode H.264/AAC preview"
espeak-ng -v id -s 160 -w renders/smoke/narration.wav \
  "SYNA Studio. Uji render berhasil. Sistem siap melanjutkan produksi."
ffmpeg -y -loop 1 -framerate 24 -i renders/smoke/frame.png \
  -i renders/smoke/narration.wav -t 3 \
  -vf "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2" \
  -map 0:v:0 -map 1:a:0 -c:v libx264 -preset ultrafast -crf 25 \
  -pix_fmt yuv420p -c:a aac -b:a 128k -shortest -movflags +faststart \
  renders/smoke/SYNA-render-smoke.mp4

ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height \
  -of json renders/smoke/SYNA-render-smoke.mp4 > renders/smoke/ffprobe.json

python3 - <<'PY'
import json
from pathlib import Path

root = Path("renders/smoke")
probe = json.loads((root / "ffprobe.json").read_text(encoding="utf-8"))
streams = probe.get("streams", [])
video = next((item for item in streams if item.get("codec_name") == "h264"), None)
audio = next((item for item in streams if item.get("codec_name") == "aac"), None)
duration = float(probe.get("format", {}).get("duration", 0))
size = (root / "SYNA-render-smoke.mp4").stat().st_size
checks = {
    "frame_png": (root / "frame.png").is_file(),
    "h264_video": video is not None,
    "aac_audio": audio is not None,
    "preview_720p": bool(video and video.get("width", 0) >= 1280 and video.get("height", 0) >= 720),
    "duration_3_seconds": 2.8 <= duration <= 3.2,
    "nontrivial_mp4": size > 20_000,
}
report = {
    "mode": "smoke",
    "status": "passed" if all(checks.values()) else "failed",
    "checks": checks,
    "duration_seconds": duration,
    "bytes": size,
    "note": "Environment and one-frame render check only. Not a full production export."
}
(root / "smoke_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
print(json.dumps(report, indent=2))
if not all(checks.values()):
    raise SystemExit("SMOKE_QC_FAILED")
PY

echo "SMOKE_QC_PASSED: Blender scene, frame render, Indonesian audio, H.264 and AAC."
