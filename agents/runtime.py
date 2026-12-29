#!/usr/bin/env python3
"""SYNA deterministic registry validator and production planner.

The manifest is the single source of truth for agent roles and pipeline DAG.
This module never dispatches agents or performs model/render calls.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "agents" / "manifest.json"


def load_manifest():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def load_pipeline():
    data = load_manifest()
    pipeline = data.get("pipeline_dag")
    if not isinstance(pipeline, list):
        raise ValueError("Manifest must define pipeline_dag as a list.")
    return pipeline


PIPELINE = load_pipeline()


def validate_data(data):
    errors = []
    agents = data.get("agents", [])
    ids = [a.get("id") for a in agents]
    if len(ids) != 35:
        errors.append(f"Expected 35 agent profiles, found {len(ids)}")
    if len(ids) != len(set(ids)):
        errors.append("Duplicate agent IDs found")
    dept_ids = [agent_id for group in data.get("departments", {}).values() for agent_id in group]
    if set(ids) != set(dept_ids):
        errors.append("Department membership does not match agent registry")
    if any(a.get("enabled") is not False for a in agents):
        errors.append("Agents must remain disabled until runtime/provider/tool tests pass")

    stages = data.get("pipeline_dag", [])
    stage_ids = [stage.get("id") for stage in stages]
    if not stages or len(stage_ids) != len(set(stage_ids)):
        errors.append("Pipeline must contain uniquely named stages")
    known_stages = set(stage_ids)
    assigned_agents = []
    for stage in stages:
        missing = set(stage.get("agents", [])) - set(ids)
        if missing:
            errors.append(f"Unknown agent IDs in stage {stage.get('id')}: {sorted(missing)}")
        assigned_agents.extend(stage.get("agents", []))
        unknown_dependencies = set(stage.get("depends_on", [])) - known_stages
        if unknown_dependencies:
            errors.append(f"Unknown dependencies in stage {stage.get('id')}: {sorted(unknown_dependencies)}")
        if stage.get("id") in stage.get("depends_on", []):
            errors.append(f"Stage {stage.get('id')} cannot depend on itself")
    if len(assigned_agents) != len(set(assigned_agents)):
        errors.append("An agent is assigned to more than one pipeline stage")
    if set(assigned_agents) != set(ids):
        errors.append("Pipeline stage membership must cover every registered agent exactly once")

    flow = data.get("orchestration", {}).get("flow", [])
    if flow != stage_ids:
        errors.append("orchestration.flow must match pipeline_dag stage order")

    # Kahn topological check detects dependency cycles without imposing serial execution.
    remaining = {stage["id"]: set(stage.get("depends_on", [])) for stage in stages}
    completed = set()
    while remaining:
        ready = {name for name, deps in remaining.items() if deps <= completed}
        if not ready:
            errors.append("Pipeline dependency graph contains a cycle")
            break
        completed.update(ready)
        for name in ready:
            remaining.pop(name)

    if errors:
        return False, errors
    return True, [
        f"Validated {len(ids)} unique agent profiles across {len(data['departments'])} departments",
        "All agents safely disabled pending runtime, model, and tool integration",
        f"Manifest defines {len(stages)} valid DAG stages covering all agents exactly once",
    ]


def validate():
    return validate_data(load_manifest())


def build_plan(brief: str):
    data = load_manifest()
    pipeline = data["pipeline_dag"]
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
                ],
            }
            for stage in pipeline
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
