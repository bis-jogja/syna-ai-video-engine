"""Execute one explicitly allowlisted SYNA pilot agent with one model call."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from agents.providers.openai_compatible import (  # noqa: E402
    OpenAICompatibleProvider,
    ProviderConfig,
    ProviderNotConfigured,
    ProviderRequestError,
)
from agents.state import StateStore  # noqa: E402

PILOT_ALLOWLIST = {"ai-executive-director"}
DATABASE = ROOT / ".tmp" / "syna-agent-runtime.sqlite3"


def load_agent(agent_id: str) -> dict:
    manifest = json.loads((ROOT / "agents" / "manifest.json").read_text(encoding="utf-8"))
    matches = [agent for agent in manifest.get("agents", []) if agent.get("id") == agent_id]
    if not matches:
        raise ValueError(f"Unknown agent ID: {agent_id}")
    if agent_id not in PILOT_ALLOWLIST:
        raise ValueError("Agent is not in the single-agent pilot allowlist.")
    return matches[0]


def run_one(agent_id: str, brief: str, output_path: Path) -> dict:
    if not brief.strip():
        raise ValueError("Brief must not be empty.")
    if len(brief) > 8000:
        raise ValueError("Brief exceeds the 8000-character pilot limit.")

    agent = load_agent(agent_id)
    config = ProviderConfig.from_env()
    if config.model != "gemini-helium":
        raise ProviderNotConfigured("Pilot is locked to the Gemini Helium model.")
    if "generativelanguage.googleapis.com" not in config.base_url:
        raise ProviderNotConfigured("Pilot is locked to the official Google Gemini API endpoint.")

    task_id = str(uuid.uuid4())
    project_id = "pilot-" + task_id
    store = StateStore(DATABASE)
    try:
        store.create_project(project_id, brief)
        store.create_task(
            task_id, project_id, agent_id, "executive",
            {"brief": brief, "pilot": True, "model": "gemini-helium"},
        )
        store.transition_task(task_id, "running")

        system = (
            "You are the SYNA AI Studio pilot agent: AI Executive Director. "
            f"Mission: {agent['mission']} "
            "Analyze the user's brief and produce a practical, concise project direction. "
            "Return valid JSON only with keys: project_understanding, priorities, "
            "recommended_next_steps, risks, approval_required. "
            "Do not claim tools were run, files were created, or external actions were taken. "
            "Respect a zero-IDR budget. Never request or reveal secrets. "
            "Do not publish or upload anything externally."
        )
        response = OpenAICompatibleProvider(config).chat(
            system=system,
            user=brief,
            temperature=0.2,
        )

        try:
            parsed = json.loads(response)
            if not isinstance(parsed, dict):
                raise ValueError("Model JSON response must be an object.")
            result_payload = parsed
        except json.JSONDecodeError:
            result_payload = {
                "project_understanding": response,
                "priorities": [],
                "recommended_next_steps": [],
                "risks": ["Model response was not valid JSON; human review required."],
                "approval_required": True,
            }

        report = {
            "schema_version": "1.0.0",
            "agent_id": agent_id,
            "agent_name": "AI Executive Director",
            "model": "gemini-helium",
            "project_id": project_id,
            "task_id": task_id,
            "status": "succeeded",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "brief": brief,
            "result": result_payload,
            "notice": "One live model call only. No other agents or external tools were executed.",
        }
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        store.transition_task(task_id, "succeeded", output=report)
        try:
            artifact_uri = str(output_path.resolve().relative_to(ROOT))
        except ValueError:
            # Unit tests may write reports to an isolated temporary directory.
            artifact_uri = str(output_path.resolve())
        store.add_artifact(
            "report-" + task_id, project_id, "agent_report",
            artifact_uri,
            {"model": "gemini-helium", "agent_id": agent_id}, task_id,
        )
        return report
    except Exception as exc:
        try:
            current = store.task(task_id)
            if current and current["status"] in {"queued", "running"}:
                store.transition_task(task_id, "failed", error=type(exc).__name__)
        except Exception:
            pass
        raise
    finally:
        store.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Run one SYNA pilot agent")
    parser.add_argument("--agent-id", default="ai-executive-director", choices=sorted(PILOT_ALLOWLIST))
    parser.add_argument("--brief", required=True)
    parser.add_argument("--output", default=".tmp/pilot-agent-report.json")
    args = parser.parse_args()

    try:
        report = run_one(args.agent_id, args.brief, ROOT / args.output)
    except (ValueError, ProviderNotConfigured, ProviderRequestError) as exc:
        print(f"PILOT_FAILED: {exc}", file=sys.stderr)
        return 1

    print("PILOT_AGENT_SUCCEEDED: one Gemini Helium request completed.")
    print(f"Agent: {report['agent_id']}")
    print(f"Task: {report['task_id']}")
    print(f"Report: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
