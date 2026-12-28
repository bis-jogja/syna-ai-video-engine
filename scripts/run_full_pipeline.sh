#!/usr/bin/env bash
set -Eeuo pipefail
export PYTHONPATH="/tmp/blender-python-modules:${PYTHONPATH:-}"
export LIBGL_ALWAYS_SOFTWARE=1
mkdir -p renders assets video-project/assets public transcripts
: > renders/stage-success.txt

# 1. Export a clearly-labelled procedural stand-in. It is not Microsoft Rocketbox.
blender --background --python scripts/create_avatar.py
cp assets/rocketbox-compatible-explorer.fbx video-project/assets/rocketbox-compatible-explorer.fbx
test -s video-project/assets/rocketbox-compatible-explorer.fbx
echo "blender-fbx-export:ok" >> renders/stage-success.txt

# 2. Build the scene, then render the complete animated camera move with Eevee Next.
blender --background --python scripts/create_tugu_scene.py -- --output renders/tugu.blend
blender --background --python scripts/blender_render.py -- --input renders/tugu.blend --output renders/blender-tugu.mp4 --animation --samples 64 --resolution 100
test -s renders/blender-tugu.mp4
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate -of json renders/blender-tugu.mp4 > renders/blender-scene-probe.json
echo "blender-eevee-next-animation:ok" >> renders/stage-success.txt

# 3. Generate concise Indonesian narration and obtain real Whisper timestamps.
espeak-ng -v id -s 165 -p 43 -w assets/narration.wav "Yogyakarta. Di tengah kota, Tugu berdiri sebagai penanda sejarah. Cahaya malam menyentuh batu-batunya, sementara jalanan terus bergerak. Kota ini menyimpan cerita dan terus melangkah ke masa depan."
.venv-whisper/bin/whisper assets/narration.wav --model base --language Indonesian --task transcribe --output_format srt --output_dir transcripts --fp16 False
test -s transcripts/narration.srt
echo "espeak-ng-and-whisper-srt:ok" >> renders/stage-success.txt

# 4. HyperFrames adds designed titles and controlled 3D overlays to the animated Blender plate.
cp renders/blender-tugu.mp4 video-project/assets/blender-tugu.mp4
npx hyperframes lint video-project
npx hyperframes render -c video-project/index.html -o renders/hyperframes.mp4 --fps 24 --quality high
test -s renders/hyperframes.mp4
echo "hyperframes-threejs-gsap:ok" >> renders/stage-success.txt

# 5. Remotion applies final branded finishing.
cp renders/hyperframes.mp4 public/hyperframes.mp4
npx remotion render src/remotion/index.jsx SynaFinal renders/remotion-finished.mp4 --codec h264 --crf 17 --props='{}'
test -s renders/remotion-finished.mp4
echo "remotion-master:ok" >> renders/stage-success.txt

# 6. Mux the actual Whisper SRT and narration. Preserve 1080p master dimensions.
ffmpeg -y -i renders/remotion-finished.mp4 -i assets/narration.wav \
  -vf "subtitles=transcripts/narration.srt:force_style='FontName=Liberation Sans,FontSize=22,Outline=2,Shadow=1,MarginV=48'" \
  -map 0:v:0 -map 1:a:0 -af "loudnorm=I=-16:TP=-1.5:LRA=11,apad" -t 15 \
  -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart \
  renders/SYNA-Tugu-Full-Stack-15s.mp4

ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate -of json renders/SYNA-Tugu-Full-Stack-15s.mp4 | tee renders/ffprobe.json
python3 - <<'PY'
import json,os
p="renders/SYNA-Tugu-Full-Stack-15s.mp4"
d=json.load(open("renders/ffprobe.json"))
streams=d["streams"]
v=next((s for s in streams if s.get("codec_name")=="h264"),None)
a=next((s for s in streams if s.get("codec_name")=="aac"),None)
assert os.path.getsize(p)>1_000_000, "Final MP4 too small for expected production master"
assert v and v.get("width",0)>=1920 and v.get("height",0)>=1080, "Final video must be at least 1080p"
assert a, "AAC audio missing"
duration=float(d["format"]["duration"])
assert 14.8 <= duration <= 15.2, f"Unexpected duration {duration}"
assert os.path.getsize("transcripts/narration.srt")>20, "Whisper SRT missing"
print("TECHNICAL_QC_PASS",d["format"],v)
PY
echo "ffmpeg-audio-subtitle-encode-and-1080p-qc:ok" >> renders/stage-success.txt

# Manifest only records executed stages; it does not claim aesthetic quality.
python3 - <<'PY'
import json,hashlib,os
p="renders/SYNA-Tugu-Full-Stack-15s.mp4"
h=hashlib.sha256(open(p,"rb").read()).hexdigest()
stages=[x.strip() for x in open("renders/stage-success.txt") if x.strip()]
json.dump({"pipeline":"SYNA production pipeline","technical_status":"pass","visual_status":"requires_human_review","stages":stages,"output":{"path":p,"bytes":os.path.getsize(p),"sha256":h}},open("renders/pipeline_manifest.json","w"),indent=2)
PY
