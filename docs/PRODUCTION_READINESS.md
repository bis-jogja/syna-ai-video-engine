# SYNA production readiness

## Verified control plane

- Manifest-driven registry and DAG validation: CI passed.
- 35 specialist agent profiles: present, all disabled.
- Live AI execution: one bounded Executive Director pilot, using Gemini Helium, has passed a smoke request.
- Secret handling: Gemini API key is stored as a GitHub Actions secret and scoped to the model invocation step.
- Publishing: no social platform upload is wired into the pipeline; human approval remains required.

## Verified rendering environment

- Blender, FFmpeg/FFprobe and Indonesian eSpeak NG smoke dependencies installed on GitHub-hosted Ubuntu.
- Procedural Tugu scene built successfully.
- One representative Blender frame rendered successfully.
- A 3-second 1280x720 H.264/AAC smoke MP4 passed all six smoke checks.
- HyperFrames JavaScript dependencies, browser preparation and CPU-only Whisper installation have passed in the current production job.

## Current production run

- GitHub Actions run: [SYNA Cinematic Production Render #52668203402](https://github.com/bis-jogya/syna-ai-video-engine/actions/runs/52668203402).
- Smoke artifact: [SYNA-Render-Smoke](https://github.com/bis-jogya/syna-ai-video-engine/actions/runs/52668203402/artifacts/18204994532).
- Full 15-second 1080p production export: pending final run and QC confirmation.

## Not yet production-ready

- The current render is a fixed Tugu Yogyakarta demonstration, not a generic prompt-to-video engine.
- The avatar/FBX and OpenStreetMap helper modules exist but are not connected to the current Tugu composition.
- The repository has no active T2V/I2V/V2V model runtime or dedicated GPU worker.
- n8n is configured in Docker Compose but not deployed or connected to a workflow.
- The 35 specialist agents remain disabled.

See [README-PIPELINE.md](../README-PIPELINE.md) for the exact scope of the production workflow and the components that are still separate.
