# SYNA production pipeline: verified scope

This file describes what the current production workflow actually executes. A component being installed or present in the repository is not the same as being part of a rendered video.

## Executed production path

The GitHub Actions workflow `.github/workflows/render-tugu.yml` runs a fixed 15-second Tugu Yogyakarta sample through this sequence:

1. **Blender** builds the procedural Tugu night scene and renders a 360-frame 1080p animation using Eevee Next.
2. **eSpeak NG** creates Indonesian narration and **Whisper** creates timed SRT subtitles.
3. **HyperFrames + GSAP** renders the HTML title/overlay composition over the Blender plate.
4. **Remotion** applies the final branded overlay and creates the 1080p composition.
5. **FFmpeg / FFprobe** mux narration and subtitles, encodes the H.264/AAC master, builds a contact sheet, and checks the delivery contract.

The workflow is smoke-gated and serialized. Pushes run only the smoke gate; a full render is started explicitly with the production workflow input. Stage logs are saved under `renders/logs/` and uploaded with the production artifact. It does not publish to any social platform. The human visual-review flag stays required.

## Components present but not yet connected to this production path

- `scripts/create_avatar.py` exports an original procedural FBX stand-in. It is not currently invoked by `scripts/run_full_pipeline.sh`.
- `src/avatars/rocketbox-loader.js` is a Three.js FBX loader for a separately supplied, properly licensed FBX. It is not currently used by the Tugu composition. The repo does not include the proprietary Microsoft Rocketbox library.
- `src/maps/osm.js` provides a Leaflet/OpenStreetMap map helper. It is not currently used in the Tugu render. Any future tile rendering must follow the OSM tile policy and attribution requirements.
- Three.js is installed and import-tested by `scripts/stack_smoke.mjs`, but the current Tugu HTML composition does not render a Three.js scene.
- n8n is defined in Docker Compose, but it has not been deployed and no n8n workflow is connected to the renderer. GitHub Actions is the active orchestration path.

## AI video generation status

Text-to-video, image-to-video, video-to-video and image-to-3D entries in `config/video-capabilities.json` are research candidates only. Model weights are not installed, no dedicated GPU worker is configured, and no generative video provider is called by the production workflow. The current output is a deterministic Blender/HTML/Remotion template render, not an automatic prompt-to-anime generation service.

## Agent status

The manifest contains 35 specialist profiles, but all remain disabled. The single live Executive Director pilot is a separate, bounded workflow. A successful Tugu render does not activate or validate all 35 agents.

## Cost and publishing guardrails

- No billing activation, paid API, paid credit or social publishing is part of this workflow.
- GitHub Actions standard runners for this public repository are used for deterministic CPU rendering.
- Keep concurrency at one until render time and artifacts are measured.
- The final visual review and explicit human approval remain mandatory before publishing.

## Readiness criteria

A production run is ready for use only after all five delivery files exist and the technical QC report passes:

- `SYNA-Tugu-Full-Stack-15s.mp4`
- `metadata.json`
- `render_log.txt`
- `qc_report.json`
- `contact_sheet.jpg`

Technical validation is not aesthetic approval. Inspect the contact sheet and the MP4 before treating a video as final.
