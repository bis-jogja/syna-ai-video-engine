#!/usr/bin/env bash
set -Eeuo pipefail
mkdir -p renders/guardian assets
npm install --no-audit --no-fund
node scripts/stack_smoke.mjs
npx remotion render src/remotion/guardian-pilot.jsx GuardianGatePilot renders/guardian/SYNA-Guardian-Gate-Pilot-20s-silent.mp4 --codec h264 --crf 18 --pixel-format yuv420p
espeak-ng -v id -s 148 -p 42 -a 175 -w renders/guardian/narration.wav "Jangan sentuh gerbang itu! Kenapa? Cuma pintu, kan? Tapi simbol kuno itu mulai menyala. Dari balik gerbang, sesuatu membuka satu mata. Oke... ternyata pintunya punya penghuni. Ikuti SYNA untuk bagian berikutnya."
ffmpeg -y -f lavfi -i "sine=frequency=55:duration=20:sample_rate=48000" -f lavfi -i "sine=frequency=82:duration=20:sample_rate=48000" -i renders/guardian/narration.wav -filter_complex "[0:a]volume=0.08,lowpass=f=120[a0];[1:a]volume=0.025,lowpass=f=180[a1];[a0][a1]amix=inputs=2:duration=longest,afade=t=in:st=0:d=2,afade=t=out:st=17:d=3[amb];[2:a]adelay=450|450,highpass=f=100,lowpass=f=6500,acompressor=threshold=0.08:ratio=3:attack=15:release=180[voice];[amb][voice]amix=inputs=2:duration=longest,loudnorm=I=-16:TP=-1.5:LRA=11[a]" -map 2:v? -map "[a]" -t 20 -c:a aac -b:a 192k renders/guardian/audio-mix.m4a 2>/dev/null || ffmpeg -y -f lavfi -i "sine=frequency=55:duration=20:sample_rate=48000" -i renders/guardian/narration.wav -filter_complex "[0:a]volume=0.06,lowpass=f=120[amb];[1:a]adelay=450|450,acompressor=threshold=0.08:ratio=3[voice];[amb][voice]amix=inputs=2:duration=longest,loudnorm=I=-16:TP=-1.5:LRA=11[a]" -map "[a]" -t 20 -c:a aac -b:a 192k renders/guardian/audio-mix.m4a
ffmpeg -y -i renders/guardian/SYNA-Guardian-Gate-Pilot-20s-silent.mp4 -i renders/guardian/audio-mix.m4a -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart renders/guardian/SYNA-Guardian-Gate-Pilot-20s.mp4
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate -of json renders/guardian/SYNA-Guardian-Gate-Pilot-20s.mp4 > renders/guardian/qc.json
test -s renders/guardian/SYNA-Guardian-Gate-Pilot-20s.mp4
cat renders/guardian/qc.json
