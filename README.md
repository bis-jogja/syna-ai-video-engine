# SYNA AI Video Engine

Cloud-deployable video production engine scaffold using HyperFrames, Three.js, and FFmpeg.

## Goals
- HyperFrames for HTML-based video composition and rendering.
- Three.js for 2D/3D scenes and motion graphics.
- FFmpeg for encoding, muxing, and post-processing.
- Review-first workflow: no automatic publishing without explicit approval.
- Prefer free and open-source components. Cloud compute and third-party services may still incur costs.

## Requirements
- Node.js 22.19 or newer (Node.js 24 recommended).
- FFmpeg available on PATH.
- Browser/runtime dependencies required by the installed HyperFrames version.

## Setup
```bash
npm install
npm run doctor
```

## Commands
```bash
npm run doctor
npm run preview
npm run render
```

For current CLI options:
```bash
npx hyperframes --help
```

## Project layout
```text
src/
  scenes/
  components/
  templates/
public/
  images/
  audio/
  fonts/
scripts/
```

## Status
Initial scaffold. Dependency installation and an end-to-end render must be verified in the target cloud environment.

## Publishing policy
No automatic uploads to YouTube, Instagram, or Facebook. Human review and explicit approval are required before publishing.
