"""Small, auditable SQLite state store for SYNA agent orchestration.

No network calls, model calls, credentials, or automatic publishing.
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

TASK_STATUSES = {"queued", "running", "blocked", "succeeded", "failed", "cancelled"}
TERMINAL = {"succeeded", "failed", "cancelled"}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class StateStore:
    def __init__(self, database: str | Path):
        self.path = Path(database)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(str(self.path))
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")
        self._initialize()

    def _initialize(self) -> None:
        self.connection.executescript("""
        CREATE TABLE IF NOT EXISTS projects (
            project_id TEXT PRIMARY KEY,
            brief TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'created',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS tasks (
            task_id TEXT PRIMARY KEY,
            project_id TEXT NOT NULL REFERENCES projects(project_id),
            agent_id TEXT NOT NULL,
            stage_id TEXT NOT NULL,
            status TEXT NOT NULL,
            input_json TEXT NOT NULL,
            output_json TEXT,
            error TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_tasks_project_status
            ON tasks(project_id, status);
        CREATE TABLE IF NOT EXISTS events (
            event_id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id TEXT NOT NULL REFERENCES projects(project_id),
            task_id TEXT,
            event_type TEXT NOT NULL,
            detail_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS artifacts (
            artifact_id TEXT PRIMARY KEY,
            project_id TEXT NOT NULL REFERENCES projects(project_id),
            task_id TEXT,
            kind TEXT NOT NULL,
            uri TEXT NOT NULL,
            metadata_json TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """)
        self.connection.commit()

    def create_project(self, project_id: str, brief: str) -> None:
        now = utc_now()
        with self.connection:
            self.connection.execute(
                """INSERT INTO projects(project_id, brief, created_at, updated_at)
                   VALUES (?, ?, ?, ?)""", (project_id, brief, now, now))
            self._event(project_id, None, "project.created", {"brief": brief})

    def create_task(self, task_id: str, project_id: str, agent_id: str,
                    stage_id: str, task_input: dict[str, Any]) -> None:
        now = utc_now()
        with self.connection:
            self.connection.execute(
                """INSERT INTO tasks(task_id, project_id, agent_id, stage_id,
                   status, input_json, created_at, updated_at)
                   VALUES (?, ?, ?, ?, 'queued', ?, ?, ?)""",
                (task_id, project_id, agent_id, stage_id,
                 json.dumps(task_input, ensure_ascii=False), now, now))
            self._event(project_id, task_id, "task.queued", {"agent_id": agent_id})

    def transition_task(self, task_id: str, status: str, *,
                        output: dict[str, Any] | None = None,
                        error: str | None = None) -> None:
        if status not in TASK_STATUSES:
            raise ValueError(f"Unsupported task status: {status}")
        row = self.connection.execute(
            "SELECT project_id, status FROM tasks WHERE task_id = ?", (task_id,)
        ).fetchone()
        if row is None:
            raise KeyError(task_id)
        old = row["status"]
        allowed = {
            "queued": {"running", "blocked", "cancelled"},
            "running": {"succeeded", "failed", "blocked", "cancelled"},
            "blocked": {"queued", "cancelled"},
            "succeeded": set(), "failed": {"queued"}, "cancelled": set(),
        }
        if status != old and status not in allowed.get(old, set()):
            raise ValueError(f"Invalid task transition: {old} -> {status}")
        now = utc_now()
        with self.connection:
            self.connection.execute(
                """UPDATE tasks SET status=?, output_json=?, error=?, updated_at=?
                   WHERE task_id=?""",
                (status, json.dumps(output, ensure_ascii=False) if output is not None else None,
                 error, now, task_id))
            self._event(row["project_id"], task_id, "task.status_changed",
                        {"from": old, "to": status, "error": error})

    def add_artifact(self, artifact_id: str, project_id: str, kind: str,
                     uri: str, metadata: dict[str, Any] | None = None,
                     task_id: str | None = None) -> None:
        with self.connection:
            self.connection.execute(
                """INSERT INTO artifacts(artifact_id, project_id, task_id, kind,
                   uri, metadata_json, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (artifact_id, project_id, task_id, kind, uri,
                 json.dumps(metadata or {}, ensure_ascii=False), utc_now()))
            self._event(project_id, task_id, "artifact.registered",
                        {"artifact_id": artifact_id, "kind": kind})

    def _event(self, project_id: str, task_id: str | None,
               event_type: str, detail: dict[str, Any]) -> None:
        self.connection.execute(
            """INSERT INTO events(project_id, task_id, event_type, detail_json, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (project_id, task_id, event_type,
             json.dumps(detail, ensure_ascii=False), utc_now()))

    def task(self, task_id: str) -> dict[str, Any] | None:
        row = self.connection.execute(
            "SELECT * FROM tasks WHERE task_id = ?", (task_id,)
        ).fetchone()
        return dict(row) if row else None

    def close(self) -> None:
        self.connection.close()
