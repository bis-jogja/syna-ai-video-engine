import tempfile
import unittest
from pathlib import Path

from agents.repo_context import build_repository_context


class RepositoryContextTests(unittest.TestCase):
    def test_snapshot_contains_registry_pipeline_and_safe_sources(self):
        root = Path(__file__).resolve().parents[1]
        result = build_repository_context(root)
        snapshot = result["snapshot"]
        self.assertEqual(len(snapshot["agents"]), 35)
        self.assertEqual(len(snapshot["pipeline_dag"]), 7)
        self.assertIn("README.md", snapshot["safe_file_contents"])
        self.assertIn("agents/runtime.py", snapshot["safe_file_contents"])
        self.assertEqual(result["character_count"] <= 22000, True)
        self.assertNotIn(".env", result["source_files"])

    def test_never_reads_env_or_secret_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "agents").mkdir()
            (root / "agents" / "manifest.json").write_text(
                '{"project":"test","agents":[],"departments":{},"policy":{},"orchestration":{}}',
                encoding="utf-8",
            )
            (root / ".env").write_text("API_KEY=must-not-be-read", encoding="utf-8")
            result = build_repository_context(root)
            self.assertNotIn("must-not-be-read", str(result))
            self.assertIn("excludes API keys", result["snapshot"]["security_note"])


if __name__ == "__main__":
    unittest.main()
