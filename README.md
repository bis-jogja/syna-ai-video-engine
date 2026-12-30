# SYNA AI Video Engine

Starter repository for a cloud-deployable video production engine using HyperFrames, Three.js, and FFmpeg.

## Goals

- HyperFrames for HTML-based video composition and rendering.
- Three.js for 2D/3D scenes and motion graphics.
- FFmpeg for encoding, muxing, and post-processing.
- Review-first workflow: no automatic publishing without explicit approval.
- Prefer free and open-source components. Cloud compute and third-party services may still incur costs.

## Requirements

- Node.js 22.19 or newer (Node.js 24 recommended).
- FFmpeg and FFprobe available on PATH.
- A Chromium-compatible browser/runtime. HyperFrames can prepare its supported headless browser.

## Local setup

```bash
npm install
npm run doctor
npm run browser:ensure
npm run init:video
```

The HyperFrames starter project is created in `video-project/`.

## Run

```bash
npm run preview
npm run render
```

## Docker

Build and run the environment check:

```bash
docker build -t syna-ai-video-engine .
docker run --rm syna-ai-video-engine
```

The Docker image provides Node.js 24, FFmpeg, FFprobe (provided by the FFmpeg package), and fonts. Browser preparation and rendering should be tested in the target cloud host because some hosts restrict browser downloads, shared memory, or long-running processes.

## Project layout

The HyperFrames composition is generated under `video-project/`. Keep reusable SYNA scenes, components, and templates there or in a separate source directory that is copied into the composition.

## GitHub Actions run modes

When render code is merged to `main`, GitHub Actions automatically runs the short **smoke gate only**. The full render is deliberately manual so normal code changes do not start a long CPU job. Open **Actions → SYNA Cinematic Production Render → Run workflow** when you are ready to render.

1. Choose **smoke** for a short environment check. It builds the Tugu scene, renders one reduced-resolution frame, creates a short Indonesian voice track, encodes an H.264/AAC MP4, and checks the output. This is a render-path proof, not a finished video.
2. Choose **production** to run the smoke gate first and then create the 15-second 1080p master, Whisper subtitles, HyperFrames + GSAP overlay, Remotion finishing, FFmpeg audio mux, contact sheet, stage logs, and technical QC report.
3. Download `SYNA-Tugu-Full-Stack-15s.mp4` and the supporting evidence from the production artifact on the completed Actions run.

The workflow is serialized and uses a CPU-only GitHub-hosted runner. Actual duration depends on scene complexity and GitHub Actions limits. It does not enable billing, use paid services, or publish to social platforms.

## Current verification status

Repository tests and the single-agent pilot have passed in earlier runs. The full render had not yet completed end-to-end; previous attempts were cancelled while Blender began rendering its first animation frame. The workflow now has a separate smoke mode, lower CPU render sampling for production, and diagnostic artifact upload even when a render step fails. A successful smoke run proves the renderer environment and one-frame path only. A successful production run plus a clean technical QC report is required before treating the final export as ready. Visual approval remains a human step.

## Publishing policy

This project does not publish to YouTube, Instagram, or Facebook automatically. Final video review and explicit approval remain required before any upload.


## n8n workflow automation

A separate n8n Community Edition service is defined in `docker-compose.yml`. It uses Docker and a persistent named volume for workflow data and credentials.

1. Copy `.env.example` to `.env`.
2. Generate a private encryption key, for example with `openssl rand -hex 32`, and put it in `N8N_ENCRYPTION_KEY` in `.env`.
3. Start n8n with `docker compose up -d n8n`.
4. Open `http://localhost:5678` on the Docker host and create the owner account.

See [docs/N8N.md](docs/N8N.md) before deploying to a public server. The default port binding is localhost-only; use HTTPS through a reverse proxy for remote access. Never commit `.env` or expose the n8n editor directly to the public internet.

This adds the n8n deployment configuration only. The service has not been started, and no n8n workflow has yet been connected to the video renderer.


## Blender Cycles render worker

A separate headless Blender container is available under the `render` Compose profile. See [docs/BLENDER.md](docs/BLENDER.md) for build and render commands. Put `.blend` scenes in `scenes/`; MP4/PNG outputs are written to `renders/`. The worker uses CPU rendering by default and has not yet been built or tested on a live host.


## Stable Video Diffusion XT (SVD-XT)

SYNA includes an optional image-to-video runner for `stabilityai/stable-video-diffusion-img2vid-xt`. See [docs/SVD-XT.md](docs/SVD-XT.md). The inference workflow is manual and requires a self-hosted CUDA GPU runner; it never falls back to paid compute or CPU inference. The code and safety tests are integrated, but generation remains unverified until a GPU run produces an MP4 artifact.
