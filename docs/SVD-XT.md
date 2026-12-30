# Stable Video Diffusion XT (SVD-XT)

SYNA's selected image-to-video checkpoint is
[`stabilityai/stable-video-diffusion-img2vid-xt`](https://huggingface.co/stabilityai/stable-video-diffusion-img2vid-xt).

## What is integrated

- A guarded Python inference entry point: `video/svd_xt_infer.py`.
- Optional dependencies in `requirements-svd.txt`.
- A manually dispatched GPU workflow: `.github/workflows/svd-xt-inference.yml`.
- The model is loaded from Hugging Face at runtime; model weights are not copied into Git.
- The runner refuses CPU inference and does not fall back to paid APIs.

## Hardware and execution

SVD-XT is a roughly 2B-parameter diffusion model. It requires a CUDA-capable GPU and substantial VRAM. The default GitHub-hosted runners are CPU-only, so the workflow deliberately targets a user-managed self-hosted runner labelled `[self-hosted, linux, x64, gpu]`. If no matching runner is online, the job remains queued; it does not switch to a paid runner.

The workflow is manual and requires an HTTPS input image URL. The downloader allowlists Hugging Face and Unsplash image hosts, rejects non-image responses, and caps downloads at 20 MiB. The inference runner writes an MP4 artifact. Use only images you have rights to use.

## Local GPU setup

1. Create a Python 3.10 or 3.11 environment on a CUDA-enabled Linux machine.
2. Install the matching CUDA-enabled PyTorch build from the official PyTorch selector.
3. Install `pip install -r requirements-svd.txt`.
4. Run:

```bash
python video/svd_xt_infer.py --image ./input.png --output ./artifacts/svd-xt.mp4
```

## Known model limits and licensing

SVD-XT is image-conditioned, not a text-to-video model. The released XT checkpoint targets 25 frames at 576x1024 and short clips of up to about four seconds. Text prompts do not control the generation; faces, people, legible text, and motion consistency can be unreliable. The model card directs commercial users to Stability AI's license terms. SYNA must verify those terms for its intended commercial use before monetized deployment.

## Status

Code integration is committed separately from runtime validation. No video generation is considered successful until a GPU workflow run produces a non-empty MP4 and the artifact is reviewed. No paid compute, billing, or automatic publishing is enabled.
