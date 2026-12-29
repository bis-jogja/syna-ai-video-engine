"""Build a bounded, read-only repository context for the SYNA Executive Director."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

EXCLUDED_PARTS = {
    ".git", ".tmp", ".venv", "venv", "node_modules", "__pycache__",
    "renders", "dist", "build", ".next",
}
SAFE_SOURCE_FILES = (
    "README.md",
    "package.json",
    "docker-compose.yml",
    "agents/runtime.py",
    "agents/contracts/agent-task.schema.json",
    ".github/workflows/agent-runtime.yml",
    ".github/workflows/live-agent-pilot.yml",
)


def build_repository_context(root: Path, max_chars: int = 22000) -> dict:
    """Read only explicitly safe project files; never read env files or credentials."""
    root = root.resolve()
    manifest_path = root / "agents" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    agents = [
        {
            "id": item.get("id"),
            "department": item.get("department"),
            "mission": item.get("mission"),
            "enabled": item.get("enabled"),
        }
        for item in manifest.get("agents", [])
    ]

    try:
        from agents.runtime import PIPELINE
        pipeline = PIPELINE
    except Exception:
        pipeline = []

    files = {}
    for relative in SAFE_SOURCE_FILES:
        path = root / relative
        if path.is_file():
            try:
                files[relative] = path.read_text(encoding="utf-8")[:5000]
            except (OSError, UnicodeError):
                files[relative] = "[unreadable]"

    inventory = []
    for base_name in ("agents", "tests", "video-project", "scenes", "src"):
        base = root / base_name
        if not base.exists():
            continue
        for path in sorted(base.rglob("*")):
            if any(part in EXCLUDED_PARTS or part.startswith(".env") for part in path.parts):
                continue
            if path.is_file():
                inventory.append(str(path.relative_to(root)))
                if len(inventory) >= 250:
                    break

    snapshot = {
        "project": manifest.get("project"),
        "manifest_status": manifest.get("status"),
        "policy": manifest.get("policy", {}),
        "orchestration": manifest.get("orchestration", {}),
        "department_counts": {name: len(items) for name, items in manifest.get("departments", {}).items()},
        "agents": agents,
        "pipeline_dag": pipeline,
        "safe_file_contents": files,
        "file_inventory_sample": inventory,
        "inventory_truncated": len(inventory) >= 250,
        "security_note": (
            "This snapshot intentionally excludes API keys, secrets, .env files, "
            "GitHub secret values, runtime databases, generated renders, and user assets."
        ),
    }
    encoded = json.dumps(snapshot, ensure_ascii=False, separators=(",", ":"))
    if len(encoded) > max_chars:
        # Keep the structured registry and trim prose-heavy source excerpts first.
        for key in list(files):
            if len(encoded) <= max_chars:
                break
            files[key] = files[key][: max(500, len(files[key]) // 2)]
            snapshot["safe_file_contents"] = files
            encoded = json.dumps(snapshot, ensure_ascii=False, separators=(",", ":"))
    if len(encoded) > max_chars:
        raise ValueError("Repository context exceeds the configured safe size limit.")
    return {
        "snapshot": snapshot,
        "character_count": len(encoded),
        "sha256": hashlib.sha256(encoded.encode("utf-8")).hexdigest(),
        "source_files": list(files),
    }
