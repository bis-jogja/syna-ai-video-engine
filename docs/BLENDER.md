# Blender Cycles render worker

This repository includes a separate headless Blender container. It does not install Blender into the Node/HyperFrames container.

## Build

```bash
docker compose --profile render build blender-renderer
```

The image installs Blender and FFmpeg from Ubuntu 24.04 packages. The exact Blender version follows the Ubuntu package repository at build time; check it with:

```bash
docker compose --profile render run --rm blender-renderer --version
```

## Render an animation to MP4

Put a Blender project at `scenes/example.blend`, then run:

```bash
docker compose --profile render run --rm blender-renderer \
  --input /workspace/scenes/example.blend \
  --output /workspace/renders/example.mp4 \
  --animation --samples 64 --resolution 100
```

## Render one PNG frame

```bash
docker compose --profile render run --rm blender-renderer \
  --input /workspace/scenes/example.blend \
  --output /workspace/renders/frame.png \
  --frame 1 --samples 32 --resolution 50
```

The `scenes/` directory is mounted read-only and `renders/` is mounted for output. Create both folders before running if they do not exist.

## Performance and realism

- The worker defaults to CPU rendering. GPU acceleration is not configured and requires compatible host GPU drivers/runtime plus Blender device configuration.
- Start with 32-64 samples and denoising enabled in the .blend scene; increase samples after checking quality.
- Render resolution can be lowered with `--resolution` for tests.
- Photorealism depends on scene geometry, lighting, materials, textures, camera, and assets, not merely the renderer.
- CPU rendering can be slow. This container does not provide free cloud compute.

## Status

- Headless Cycles worker and render script: committed.
- Docker image build: not yet run.
- Test scene / PNG / MP4: not yet rendered.
- n8n job orchestration: not yet connected.
