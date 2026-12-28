# SYNA AI Video Capability Stack

Status: architecture and integration plan (2026-12-28)
Repository: `bis-jogja/syna-ai-video-engine`

This document separates ChatGPT-connected generation tools, open-source model repositories, and deterministic post-production tools. A repository being listed here does **not** mean its weights, runtime, or API have been installed or executed.

## 1. Capability map

| Capability | Primary route | Open-source/local route | SYNA responsibility |
|---|---|---|---|
| Text-to-video (T2V) | ChatGPT-connected model provider, only after cost/availability check | Wan family; LTX-2.5; HunyuanVideo family | Generate shot clips from shot prompts |
| Image-to-video (I2V) | ChatGPT-connected model provider, only after cost/availability check | Wan I2V; LTX-2.5; HunyuanVideo I2V | Animate approved keyframes and maintain subject continuity |
| Video-to-video (V2V) | Connected editor with source-video support | VACE; Wan VACE; LTX editing workflows | Restyle, replace/move objects, controlled edits |
| Image-to-3D | Connected 3D model tool, when available | Hunyuan3D-2.1; TRELLIS.2; TripoSR | Reconstruct mesh/materials, validate topology, export GLB/FBX |
| 3D realism / rendering | Blender + Three.js | Blender physically based materials, HDRI, Cycles/Eevee, ACES/OCIO | Lighting, camera, geometry cleanup, compositing |
| Editing / assembly | Remotion + FFmpeg | MoviePy (optional utility) | Cut, transition, titles, sound mix, encode |
| Shot analysis / QC | Whisper + FFprobe | PySceneDetect + OpenCV | Scene boundaries, audio/text sync, black-frame and technical checks |
| Orchestration | n8n | GitHub Actions | Queue one render at a time, collect artifacts and evidence |

## 2. ChatGPT-connected skills and tools already discoverable

The ChatGPT environment has installed Picsart and Runway skill instructions available. These are integration instructions, not a guarantee that every model is enabled or free.

### Picsart
- Installed skill: `generate-media`.
- The live catalog currently exposes video generation routes including T2V, I2V, and V2V model entries.
- The catalog includes model families such as Seedance, Kling, Wan, LTX, PixVerse, Hailuo, Veo, and others.
- The catalog is not a free-tier guarantee. The Picsart skill explicitly states that generation and edits charge credits and requires a quote plus explicit user approval before spending.
- Route examples from the current catalog:
  - T2V: Seedance 2.5/2.6, Kling V4/V4.5, Wan 2.7/3.0, LTX 2.5, Veo 3.1, Hailuo, PixVerse.
  - I2V: Wan 2.7 I2V, Happy Horse Ref-to-Video, Hailuo I2V, PixVerse image/fusion.
  - V2V: Seedance Video Edit, Wan 2.7 Video Edit, Luma Ray Edit, Runway Aleph 2, LTX Retake/Outpaint.
- These model IDs are catalog observations, not API keys or proof of account access. Query the catalog and preflight again immediately before a real job.

### Runway
- Installed skill: `runway`.
- Its workflow supports text-to-video, image-to-video, reference-video restyling, footage editing, talking characters, audio, and 3D mesh generation where the connected workspace exposes the relevant operation.
- The last account check recorded in the project notes showed no available video-generation models in the connected workspace. Re-check `whoami` before any future attempt. Do not infer access from a generic tool listing.
- A prior account check showed video generation gated by an upgrade. Do not route SYNA jobs to Runway unless a fresh workspace check shows the exact requested operation is available without paid-plan requirements.

## 3. Curated open-source repositories

These are candidates selected by task fit, project activity/official ownership where verifiable, integration value, and license visibility. This is not an exhaustive list of every repository on the internet.

### A. Text-to-video and image-to-video
1. **Wan2.2** — https://github.com/Wan-Video/Wan2.2
   - Official text-to-video and image-to-video model family.
   - Includes T2V-A14B, I2V-A14B and TI2V-5B variants.
   - Official setup requires PyTorch and model-weight downloads; the 5B variant is the more plausible candidate for a dedicated GPU worker, not a phone CPU.
   - Keep weights outside Git; fetch them into a cache/volume on a GPU worker after checking the model's current license and VRAM requirements.
2. **LTX-2.5** — https://github.com/Lightricks/LTX-2
   - Current Lightricks route for LTX-2.5; supports synchronized audio/video and multi-shot workflows.
   - The older LTX-Video repository is legacy and points new projects to LTX-2.5.
   - Code and model-weight licensing are separate; review the LTX-2.x Community License before commercial use.
3. **HunyuanVideo** — https://github.com/Tencent-Hunyuan/HunyuanVideo
   - Official large-scale video-generation framework with T2V and I2V variants.
   - Large model footprint makes it a dedicated GPU-worker candidate, not a Redmi/Termux runtime.

### B. Video-to-video and controlled video editing
4. **VACE** — https://github.com/ali-vilab/VACE
   - Official all-in-one video creation/editing implementation.
   - Supports reference-to-video, video-to-video and masked video-to-video; includes move/swap/reference/expand/animate workflows.
   - Repository declares Apache-2.0 for specified Wan VACE model variants, while other variants inherit their original model license. Check the exact checkpoint before use.
5. **ComfyUI** — https://github.com/Comfy-Org/ComfyUI
   - Modular inference graph/UI and API backend for image, video and 3D model workflows.
   - Best treated as a model execution service on a GPU worker, not as an extra renderer competing with Remotion.
   - Add only the required video/3D node packs, pinned to tested commits. Avoid installing every custom node.
6. **Wan2.2 VACE workflows** — use the official VACE repository plus maintained ComfyUI workflow definitions; do not vendor random workflow JSON without pinning model and node versions.

### C. Image-to-3D and photoreal 3D assets
7. **Hunyuan3D-2.1** — https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1
   - Image-to-3D with shape generation and PBR texture/material generation.
   - Strong candidate for production assets, but requires a compatible GPU runtime and a separate license review for code and weights.
8. **TRELLIS.2** — https://github.com/microsoft/TRELLIS.2
   - 4B-parameter image-to-3D model with textured mesh/PBR output.
   - Its published performance examples are measured on NVIDIA H100; do not extrapolate those timings to CPU or mobile hardware.
9. **TripoSR** — https://github.com/VAST-AI-Research/TripoSR
   - Single-image 3D reconstruction, MIT code license.
   - Useful as a lighter/fast prototype candidate; inspect geometry and texture quality before production.

### D. Editing, timing and quality control
10. **MoviePy** — https://github.com/Zulko/moviepy
    - MIT-licensed Python editing utilities; optional helper for utility edits, not a replacement for the existing Remotion/FFmpeg master path.
11. **PySceneDetect** — https://github.com/Breakthrough/PySceneDetect
    - BSD-3-Clause scene-cut detection; useful for reference-video analysis and shot-boundary QC.
12. **FFmpeg** — https://ffmpeg.org/
    - Keep as the final media assembly, audio mux, subtitle burn-in, codec and stream validation engine.
13. **Remotion** — https://www.remotion.dev/
    - Keep as the deterministic title/motion-graphics and finishing layer.

## 4. Recommended SYNA architecture

```text
User brief
  -> Creative Director (script, shot list, visual references, continuity bible)
  -> Preflight (aspect ratio, duration, source assets, model access, cost, GPU capacity)
  -> Shot router
       T2V -> Wan / LTX / provider adapter
       I2V -> Wan I2V / LTX / provider adapter
       V2V -> VACE / provider video editor
       Image-to-3D -> Hunyuan3D / TRELLIS.2 / TripoSR
  -> Asset validation (mesh, UV, texture, frame continuity)
  -> Blender (PBR materials, real lights, camera, render passes)
  -> Three.js + GSAP (interactive/real-time scenes only where useful)
  -> Remotion (titles, typography, transitions, layout)
  -> FFmpeg (audio, captions, final encode)
  -> FFprobe + PySceneDetect + Whisper + visual QC
  -> One approved MP4 artifact
  -> n8n reports status and artifact URL
```

Important design rule: generative video models create the source shots. Blender creates and renders controllable 3D scenes/assets. Remotion and FFmpeg finish the edit. Do not force Three.js, Blender, ComfyUI, and a generative video model to all render the same shot; that creates redundant work and more failure points.

## 5. Deployment policy for the current SYNA setup

- Keep the Redmi Note 13 Pro 5G as the control/approval device. Do not download multi-gigabyte diffusion weights to the phone.
- Keep GitHub Actions for deterministic CPU-friendly finishing and tests. Do not run 5B-14B diffusion models on a standard CPU runner and expect practical render times.
- Add a separate GPU worker only when there is a genuinely free GPU quota or a user-approved paid budget. No paid cloud GPU is assumed.
- Never store model weights, API tokens, user footage, or generated MP4 binaries in Git history. Use release artifacts/object storage and short-lived URLs.
- Use one queue with concurrency = 1 until memory and artifact handling are measured.
- Pin all dependencies, custom nodes, and model versions. Record exact commit/checkpoint, license, VRAM, input dimensions, seed, settings, runtime, and output checksum in each render manifest.
- Fail closed: if model access, cost, source file, or license is unknown, do not start generation.
- Separate technical success from visual acceptance. A green GitHub Actions run is not proof of cinematic quality.

## 6. Quality gates before a video is accepted

1. **Story:** every shot has a purpose; hook appears immediately; no repeated filler shots.
2. **Image:** no blank map panels, broken assets, placeholder geometry, missing textures, or accidental UI mockups.
3. **3D:** correct scale, clean silhouette, plausible materials, shadows, reflections, contact points and camera perspective.
4. **Motion:** no sudden subject identity changes, warping, jitter, or camera jumps between connected shots.
5. **Typography:** safe margins, legible hierarchy, no overlap, correct Indonesian spelling, subtitle timing checked against Whisper.
6. **Audio:** narration intelligible, no clipping, consistent loudness, music below speech, no accidental silence.
7. **Technical:** expected duration, frame size/rate, H.264/H.265 and AAC as requested, no black/frozen frames, valid audio stream.
8. **Human review:** do not publish or call a render final until the user approves it.

## 7. Integration order

### Phase 0 — documentation and capability routing
- Add this stack map and a capability manifest to the repository.
- Build a preflight endpoint that reports available providers, model IDs, price/credits, and required inputs without generating anything.

### Phase 1 — reference analysis and QC
- Add PySceneDetect to the CPU finishing image.
- Produce shot-boundary JSON, contact sheets, black-frame checks, audio peak/loudness report and subtitle-overlap report.
- Keep this phase CPU-friendly and test it in GitHub Actions.

### Phase 2 — GPU worker interface
- Define a provider-neutral job schema: `task_type`, `model_id`, `input_assets`, `prompt`, `duration`, `aspect_ratio`, `resolution`, `seed`, `cost_quote`, `license_id`, `status`.
- Add adapters for Wan, LTX and VACE without bundling their weights in the repository.
- Add model-specific requirements and queue limits; no model runs until the worker reports compatible GPU/VRAM.

### Phase 3 — image-to-3D
- Start with TripoSR for a baseline and compare Hunyuan3D-2.1/TRELLIS.2 on a GPU worker.
- Normalize output to GLB/FBX, validate mesh topology, UVs, texture maps, scale and orientation.
- Blender performs material cleanup and final photoreal rendering.

### Phase 4 — editorial finish
- Remotion owns typography, titles, transitions and compositing.
- FFmpeg owns muxing, encoding, subtitles and delivery validation.
- n8n orchestrates, retries only idempotent failed stages, and never launches duplicate render jobs.

## 8. Current implementation status

| Component | Status |
|---|---|
| Blender / Three.js / GSAP / Leaflet-OSM | Existing repository pipeline; prior output requires visual fixes |
| Remotion / FFmpeg / FFprobe | Existing finishing path |
| eSpeak NG / Whisper | Existing narration and transcription path |
| n8n / GitHub Actions | Existing orchestration and cloud finishing |
| Picsart skill | Installed in ChatGPT; model catalog visible; charges must be quoted and approved |
| Runway skill | Installed in ChatGPT; last recorded workspace check did not expose video generation |
| Wan2.2 / LTX-2.5 / HunyuanVideo | Research candidates only; not installed or run |
| VACE / ComfyUI | Research candidates only; not installed or run |
| Hunyuan3D / TRELLIS.2 / TripoSR | Research candidates only; not installed or run |
| PySceneDetect / MoviePy | Research candidates only; not installed or run |

## 9. Upstream references

- Wan2.2: https://github.com/Wan-Video/Wan2.2
- LTX-2.5: https://github.com/Lightricks/LTX-2
- LTX-Video legacy notice: https://github.com/Lightricks/LTX-Video
- HunyuanVideo: https://github.com/Tencent-Hunyuan/HunyuanVideo
- VACE: https://github.com/ali-vilab/VACE
- ComfyUI: https://github.com/Comfy-Org/ComfyUI
- Hunyuan3D-2.1: https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1
- TRELLIS.2: https://github.com/microsoft/TRELLIS.2
- TripoSR: https://github.com/VAST-AI-Research/TripoSR
- MoviePy: https://github.com/Zulko/moviepy
- PySceneDetect: https://github.com/Breakthrough/PySceneDetect
- FFmpeg: https://ffmpeg.org/
- Remotion: https://www.remotion.dev/
