# SYNA full-stack render pipeline

One GitHub Actions job runs Blender, the FBXLoader-based Three.js avatar stage, Leaflet/OpenStreetMap, GSAP, HyperFrames, Remotion, Indonesian eSpeak NG narration, OpenAI Whisper transcription, and FFmpeg/FFprobe validation in sequence. The final artifact is uploaded only after all stages and media checks pass.

**Rocketbox asset note:** this repository does not contain Microsoft's proprietary Rocketbox character library. The workflow exports an original FBX stand-in with Blender and exercises the existing Rocketbox-compatible FBX loader against it. It is not represented as an official Microsoft Rocketbox model. A properly licensed Rocketbox FBX can replace the stand-in.

The OSM map uses the standard OpenStreetMap tile service for a single rendered map view and includes attribution. No bulk tile downloading or caching is used.
