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
