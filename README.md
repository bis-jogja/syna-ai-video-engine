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

## Status

Repository scaffold committed. Dependency installation, browser preparation, and an end-to-end MP4 render have not yet been executed in a cloud runtime.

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
