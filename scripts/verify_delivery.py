"""Validate and describe the five-file SYNA final delivery contract.

This is technical QC only. It deliberately never claims visual/aesthetic approval.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

VIDEO_NAME = "SYNA-Tugu-Full-Stack-15s.mp4"
REQUIRED_STAGES = {
    "blender-eevee-next-animation:ok",
    "espeak-ng-narration:ok",
    "human-corrected-subtitles:ok",
    "hyperframes-gsap-overlay:ok",
    "remotion-master:ok",
    "ffmpeg-audio-subtitle-encode-and-1080p-qc:ok",
}

def verify_delivery(output_dir: Path) -> dict:
    output_dir = Path(output_dir)
    video = output_dir / VIDEO_NAME
    contact_sheet = output_dir / "contact_sheet.jpg"
    ffprobe_path = output_dir / "ffprobe.json"
    stage_path = output_dir / "stage-success.txt"

    checks = []
    errors = []

    def check(name: str, passed: bool, detail: str):
        checks.append({"name": name, "passed": bool(passed), "detail": detail})
        if not passed:
            errors.append(name)

    check("final_mp4_exists", video.is_file() and video.stat().st_size > 0,
          "Final MP4 exists and is non-empty.")
    check("contact_sheet_exists", contact_sheet.is_file() and contact_sheet.stat().st_size > 100,
          "Contact sheet exists and is non-empty.")
    jpeg_ok = False
    if contact_sheet.is_file():
        try:
            jpeg_ok = contact_sheet.read_bytes()[:3] == b"\xff\xd8\xff"
        except OSError:
            jpeg_ok = False
    check("contact_sheet_is_jpeg", jpeg_ok, "Contact sheet has JPEG file signature.")

    probe = {}
    try:
        probe = json.loads(ffprobe_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        errors.append("ffprobe_json_valid")
        checks.append({"name": "ffprobe_json_valid", "passed": False,
                       "detail": "ffprobe.json is missing or invalid JSON."})
    else:
        checks.append({"name": "ffprobe_json_valid", "passed": True,
                       "detail": "ffprobe.json parsed successfully."})

    streams = probe.get("streams", []) if isinstance(probe, dict) else []
    fmt = probe.get("format", {}) if isinstance(probe, dict) else {}
    video_stream = next((s for s in streams if s.get("codec_name") == "h264"), None)
    audio_stream = next((s for s in streams if s.get("codec_name") == "aac"), None)
    check("h264_video_stream", bool(video_stream), "H.264 video stream present.")
    check("aac_audio_stream", bool(audio_stream), "AAC audio stream present.")
    width = int(video_stream.get("width", 0)) if video_stream else 0
    height = int(video_stream.get("height", 0)) if video_stream else 0
    check("full_hd_resolution", width >= 1920 and height >= 1080,
          f"Detected {width}x{height}; minimum is 1920x1080.")
    try:
        duration = float(fmt.get("duration", 0))
    except (TypeError, ValueError):
        duration = 0
    check("duration_15_seconds", 14.8 <= duration <= 15.2,
          f"Detected duration {duration:.3f}s; expected 14.8-15.2s.")
    size_bytes = video.stat().st_size if video.is_file() else 0
    check("minimum_mp4_size", size_bytes > 1_000_000,
          f"Detected {size_bytes} bytes; minimum is 1,000,001.")

    try:
        stages = {line.strip() for line in stage_path.read_text(encoding="utf-8").splitlines() if line.strip()}
    except OSError:
        stages = set()
    missing_stages = sorted(REQUIRED_STAGES - stages)
    check("pipeline_stages_complete", not missing_stages,
          "All five production stages recorded." if not missing_stages else
          "Missing stages: " + ", ".join(missing_stages))

    def file_sha256(path: Path) -> str:
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()

    sha256 = file_sha256(video) if video.is_file() else None
    metadata = {
        "schema_version": "1.0.0",
        "file": VIDEO_NAME,
        "bytes": size_bytes,
        "sha256": sha256,
        "duration_seconds": duration,
        "video": {"codec": video_stream.get("codec_name"), "width": width, "height": height} if video_stream else None,
        "audio": {"codec": audio_stream.get("codec_name")} if audio_stream else None,
        "ffprobe": probe,
    }
    qc = {
        "schema_version": "1.0.0",
        "technical_status": "failed" if errors else "passed",
        "visual_status": "requires_human_review",
        "human_visual_approval": False,
        "checks": checks,
        "failed_checks": errors,
    }
    (output_dir / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    (output_dir / "qc_report.json").write_text(json.dumps(qc, indent=2) + "\n", encoding="utf-8")
    log_lines = [
        "SYNA technical render log",
        f"Video: {VIDEO_NAME}",
        f"Bytes: {size_bytes}",
        f"SHA-256: {sha256}",
        f"Duration: {duration:.3f}s",
        f"Technical QC: {qc['technical_status']}",
        "Visual QC: requires human review",
        "Executed stages:",
        *sorted(stages),
        "Failed checks:",
        *(errors or ["none"]),
    ]
    (output_dir / "render_log.txt").write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    if errors:
        raise ValueError("Delivery verification failed: " + ", ".join(errors))
    return qc


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify SYNA five-artifact video delivery.")
    parser.add_argument("--output-dir", default="renders")
    args = parser.parse_args()
    try:
        qc = verify_delivery(Path(args.output_dir))
    except ValueError as exc:
        print(f"DELIVERY_QC_FAILED: {exc}")
        return 1
    print("DELIVERY_QC_PASSED: technical checks only; human visual review remains required.")
    print(f"Checks: {len(qc['checks'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
