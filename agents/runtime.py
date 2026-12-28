#!/usr/bin/env python3
"""SYNA AI Studio: deterministic agent registry validator and production planner.

This module deliberately does not pretend that role definitions are live AI agents.
It validates the registry and emits auditable task packets. Model execution is a
separate adapter that must be configured and tested before any agent is enabled.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "agents" / "manifest.json"

PIPELINE = [
    {"id": "executive", "name": "Brief and creative lock", "agents": ["ai-executive-director", "creative-director", "technical-researcher"], "depends_on": []},
    {"id": "planning", "name": "Production plan and storyboard", "agents": ["production-planner", "cinematic-storytelling", "storyboard-artist"], "depends_on": ["executive"]},
    {"id": "engineering", "name": "Pipeline and asset preparation", "agents": ["senior-fullstack-engineer", "python-automation-engineer", "api-integration-specialist", "github-devops-engineer", "workflow-orchestrator", "database-architect"], "depends_on": ["planning"]},
    {"id": "visual", "name": "Visual production and CGI", "agents": ["cinematography-master", "lighting-director", "camera-motion-specialist", "photorealism-specialist", "environment-art-director", "character-animation-director", "blender-3d-specialist", "threejs-webgl-engineer", "procedural-world-builder", "vfx-simulation-engineer", "shader-material-specialist"], "depends_on": ["engineering"]},
    {"id": "postproduction", "name": "Edit, grade, and render", "agents": ["remotion-video-engineer", "ffmpeg-master", "cinematic-video-editor", "color-grading-specialist", "render-optimization-engineer"], "depends_on": ["visual"]},
    {"id": "audio", "name": "Voice and sound master", "agents": ["sound-design-engineer", "voiceover-specialist", "audio-mastering-engineer"], "depends_on": ["planning"]},
    {"id": "quality", "name": "Automated and cinematic QC", "agents": ["cinematic-quality-inspector", "automated-testing-engineer", "self-healing-debugger", "pipeline-performance-optimizer"], "depends_on": ["postproduction", "audio"]},
]

def load_manifest():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))

def validate():
    data = load_manifest()
    agents = data.get("agents", [])
    ids = [a.get("id") for a in agents]
    errors = []
    if len(ids) != 35:
        errors.append(f"Expected 35 agent profiles, found {len(ids)}")
    if len(ids) != len(set(ids)):
        errors.append("Duplicate agent IDs found")
    dept_ids = [agent_id for group in data.get("departments", {}).values() for agent_id in group]
    if set(ids) != set(dept_ids):
        errors.append("Department membership does not match agent registry")
    if any(a.get("enabled") is not False for a in agents):
        errors.append("Agents must remain disabled until runtime/provider/tool tests pass")
    known = set(ids)
    for stage in PIPELINE:
        missing = set(stage["agents"]) - known
        if missing:
            errors.append(f"Unknown agent IDs in stage {stage['id']}: {sorted(missing)}")
    if errors:
        return False, errors
    return True, [f"Validated {len(ids)} unique agent profiles across {len(data['departments'])} departments",
                  "All agents safely disabled pending runtime, model, and tool integration",
                  f"Pipeline DAG contains {len(PIPELINE)} stages"]

def build_plan(brief: str):
    data = load_manifest()
    return {
        "schema_version": "1.0.0",
        "project": data["project"],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "brief": brief,
        "execution_status": "plan_only",
        "notice": "No model calls or external rendering are performed by this planner.",
        "policy": data["policy"],
        "stages": [
            {
                **stage,
                "status": "blocked_pending_agent_runtime",
                "tasks": [
                    {"agent_id": agent_id, "status": "not_dispatched",
                     "input": {"brief": brief, "stage": stage["id"]},
                     "expected_output": "structured_json_with_evidence"}
                    for agent_id in stage["agents"]
                ]
            } for stage in PIPELINE
        ],
        "approval_gates": data["orchestration"]["approval_gates"],
        "final_delivery_contract": data["orchestration"]["final_delivery_contract"],
    }

def main():
    parser = argparse.ArgumentParser(description="SYNA AI Studio agent control plane")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate", help="Validate agent registry and pipeline DAG")
    plan = sub.add_parser("plan", help="Create an auditable plan without pretending agents ran")
    plan.add_argument("--brief", required=True)
    plan.add_argument("--output", default="agents/last-plan.json")
    args = parser.parse_args()

    if args.command == "validate":
        ok, messages = validate()
        for message in messages:
            print(("OK: " if ok else "ERROR: ") + message)
        return 0 if ok else 1

    result = build_plan(args.brief)
    output = (ROOT / args.output).resolve()
    if ROOT not in output.parents:
        print("ERROR: output must stay inside repository", file=sys.stderr)
        return 2
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"PLAN_CREATED: {output.relative_to(ROOT)}")
    print(f"Stages: {len(result['stages'])}; tasks: {sum(len(s['tasks']) for s in result['stages'])}")
    print("Execution: plan_only (no agent model has been invoked)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
