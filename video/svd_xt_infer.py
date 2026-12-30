#!/usr/bin/env python3
"""Run Stability AI SVD-XT image-to-video inference on a CUDA GPU.

This script never downloads model weights unless explicitly run on a GPU worker.
It refuses CPU execution because CPU inference is impractical for this model.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen


MODEL_ID = "stabilityai/stable-video-diffusion-img2vid-xt"
ALLOWED_IMAGE_HOSTS = {"huggingface.co", "cdn-lfs.huggingface.co", "cas-bridge.xethub.hf.co", "images.unsplash.com"}


def download_image(url: str, destination: Path) -> Path:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("Image URL must use HTTPS.")
    if parsed.hostname not in ALLOWED_IMAGE_HOSTS:
        raise ValueError("Image host is not allowlisted. Use a Hugging Face or Unsplash image URL.")
    request = Request(url, headers={"User-Agent": "SYNA-SVD-XT/1.0"})
    with urlopen(request, timeout=30) as response:
        final_url = urlparse(response.geturl())
        if final_url.scheme != "https" or final_url.hostname not in ALLOWED_IMAGE_HOSTS:
            raise ValueError("Image redirect target is not allowlisted.")
        content_type = response.headers.get("Content-Type", "")
        if not content_type.startswith("image/"):
            raise ValueError("The supplied URL did not return an image.")
        data = response.read(20 * 1024 * 1024 + 1)
    if len(data) > 20 * 1024 * 1024:
        raise ValueError("Input image exceeds the 20 MiB safety limit.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(data)
    return destination


def run_inference(image_path: Path, output_path: Path, seed: int = 42,
                  num_frames: int = 25, decode_chunk_size: int = 4) -> Path:
    try:
        import torch
    except ImportError as exc:
        raise RuntimeError(
            "Missing SVD dependencies. Install requirements-svd.txt in a CUDA-enabled environment."
        ) from exc

    if not torch.cuda.is_available():
        raise RuntimeError(
            "SVD-XT inference requires a CUDA GPU. GitHub-hosted standard runners and Android-only "
            "devices are not supported. No CPU fallback or paid service will be used."
        )

    try:
        from PIL import Image
        from diffusers import StableVideoDiffusionPipeline
        from diffusers.utils import export_to_video
    except ImportError as exc:
        raise RuntimeError(
            "Missing SVD dependencies. Install requirements-svd.txt in a CUDA-enabled environment."
        ) from exc
    if not image_path.is_file():
        raise FileNotFoundError(f"Input image not found: {image_path}")

    image = Image.open(image_path).convert("RGB")
    # The model's released XT checkpoint is trained for 576x1024 frames (width x height).
    image = image.resize((1024, 576), Image.Resampling.LANCZOS)

    pipe = StableVideoDiffusionPipeline.from_pretrained(
        MODEL_ID,
        torch_dtype=torch.float16,
        variant="fp16",
        use_safetensors=True,
    )
    pipe.enable_model_cpu_offload()
    pipe.enable_vae_slicing()
    pipe.enable_attention_slicing()

    generator = torch.Generator(device="cuda").manual_seed(seed)
    frames = pipe(
        image,
        num_frames=num_frames,
        decode_chunk_size=decode_chunk_size,
        generator=generator,
        motion_bucket_id=127,
        noise_aug_strength=0.02,
    ).frames[0]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    export_to_video(frames, str(output_path), fps=7)
    if not output_path.is_file() or output_path.stat().st_size == 0:
        raise RuntimeError("SVD-XT completed without producing a non-empty MP4.")
    return output_path


def main() -> int:
    parser = argparse.ArgumentParser(description="SYNA Stable Video Diffusion XT image-to-video runner")
    parser.add_argument("--image", help="Local input image path")
    parser.add_argument("--image-url", help="HTTPS URL from an allowlisted image host")
    parser.add_argument("--output", default="artifacts/svd-xt-output.mp4")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--frames", type=int, default=25, choices=range(14, 26))
    parser.add_argument("--decode-chunk-size", type=int, default=4, choices=range(1, 9))
    args = parser.parse_args()

    if bool(args.image) == bool(args.image_url):
        parser.error("Provide exactly one of --image or --image-url.")
    image_path = Path(args.image) if args.image else Path(".tmp/svd-input-image")
    try:
        if args.image_url:
            download_image(args.image_url, image_path)
        result = run_inference(
            image_path, Path(args.output), args.seed, args.frames, args.decode_chunk_size
        )
    except Exception as exc:
        print(f"SVD_XT_FAILED: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(f"SVD_XT_SUCCEEDED: {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
