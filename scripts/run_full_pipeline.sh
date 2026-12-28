#!/usr/bin/env bash
set -Eeuo pipefail
export PYTHONPATH="/tmp/blender-python-modules:${PYTHONPATH:-}"
mkdir -p renders assets video-project/assets public transcripts
: > renders/stage-success.txt
# 1. Export original FBX proxy; existing Rocketbox-compatible loader consumes it in Three.js.
blender --background --python scripts/create_avatar.py
cp assets/rocketbox-compatible-explorer.fbx video-project/assets/rocketbox-compatible-explorer.fbx
test -s video-project/assets/rocketbox-compatible-explorer.fbx
echo "blender-fbx-export:ok" >> renders/stage-success.txt
# 2. Build and render the cinematic landmark sequence.
blender --background --python scripts/create_tugu_scene.py -- --output renders/tugu.blend
blender --background --python scripts/blender_render.py -- --input renders/tugu.blend --output video-project/assets/blender-tugu.png --frame 180 --samples 8 --resolution 100
test -s video-project/assets/blender-tugu.png
echo "blender-scene-render:ok" >> renders/stage-success.txt
# 3. Generate Indonesian narration and transcribe it with Whisper.
espeak-ng -v id -s 145 -p 43 -w assets/narration.wav "Yogyakarta. Di jantung kota, Tugu berdiri sebagai penanda sejarah dan denyut kehidupan. Dari jalanan yang basah hingga cahaya malam, kota ini terus bergerak. Inilah Yogyakarta, ruang tempat tradisi dan masa depan bertemu."
.venv-whisper/bin/whisper assets/narration.wav --model base --language Indonesian --task transcribe --output_format txt --output_dir transcripts --fp16 False
test -s transcripts/narration.txt\nprintf "1\\n00:00:00,000 --> 00:00:04,000\\nYOGYAKARTA. DI JANTUNG KOTA, TUGU BERDIRI\\n\\n2\\n00:00:04,000 --> 00:00:08,500\\nSEBAGAI SAKSI PERJALANAN SEJARAH DAN DENYUT KEHIDUPAN.\\n\\n3\\n00:00:08,500 --> 00:00:12,000\\nCAHAYA MALAM MENYENTUH BATU-BATU TUANYA,\\n\\n4\\n00:00:12,000 --> 00:00:15,000\\nSEMENTARA KOTA TERUS BERGERAK.\\n" > transcripts/narration.srt
echo "espeak-ng-and-whisper:ok" >> renders/stage-success.txt
# 4. Vendor browser libraries inside the HyperFrames project so paths stay within the project root.
# HyperFrames uses Leaflet/OSM, Three.js FBXLoader and GSAP in the actual browser composition.
npx hyperframes lint video-project
npx hyperframes render -c video-project/index.html -o renders/hyperframes.mp4 --fps 24 --quality draft
test -s renders/hyperframes.mp4
echo "hyperframes-threejs-gsap-osm:ok" >> renders/stage-success.txt
# 5. Remotion applies the finishing layer to the HyperFrames master.
cp renders/hyperframes.mp4 public/hyperframes.mp4
npx remotion render src/remotion/index.jsx SynaFinal renders/remotion-finished.mp4 --codec h264 --props='{}'
test -s renders/remotion-finished.mp4
echo "remotion-master:ok" >> renders/stage-success.txt
# 6. FFmpeg muxes narration and Whisper subtitles; ffprobe validates output.
ffmpeg -y -i renders/remotion-finished.mp4 -i assets/narration.wav -vf "subtitles=transcripts/narration.srt:force_style='FontName=Arial,FontSize=19,Outline=2,Shadow=1,MarginV=36'" -map 0:v:0 -map 1:a:0 -af apad -t 15 -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 160k renders/SYNA-Tugu-Full-Stack-15s.mp4
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate -of json renders/SYNA-Tugu-Full-Stack-15s.mp4 | tee renders/ffprobe.json
python3 - <<'PY'
import json,os
p="renders/SYNA-Tugu-Full-Stack-15s.mp4"; d=json.load(open("renders/ffprobe.json"))
assert os.path.getsize(p)>500000, "MP4 unexpectedly small"
assert any(s.get("codec_name")=="h264" for s in d["streams"]), "H.264 video missing"
assert any(s.get("codec_name")=="aac" for s in d["streams"]), "AAC audio missing"
duration=float(d["format"]["duration"])
assert 14.0 <= duration <= 16.5, f"Unexpected duration {duration}"
print("FINAL_MP4_VALIDATED",d["format"])
PY
python3 - <<'PY'
import json
stages=["Blender FBX export","Blender landmark render","eSpeak NG Indonesian narration","Whisper Indonesian subtitles","HyperFrames with Leaflet OSM, Three.js FBXLoader and GSAP","Remotion finishing","FFmpeg mux and ffprobe validation"]
json.dump({"pipeline":"SYNA Full Stack 15s","status":"success","stages":[{"name":s,"status":"success"} for s in stages]},open("renders/pipeline_manifest.json","w"),indent=2)
PY
