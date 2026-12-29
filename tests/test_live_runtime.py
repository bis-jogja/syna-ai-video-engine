import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agents import live_runtime


class FakeProvider:
    def __init__(self, config):
        self.config = config

    def chat(self, **kwargs):
        return json.dumps({
            "project_understanding": "Test project",
            "priorities": ["Validate pilot"],
            "recommended_next_steps": ["Review result"],
            "risks": [],
            "approval_required": True,
        })


class LiveRuntimeTests(unittest.TestCase):
    def test_only_director_is_allowlisted(self):
        self.assertEqual(live_runtime.load_agent("ai-executive-director")["id"], "ai-executive-director")
        with self.assertRaises(ValueError):
            live_runtime.load_agent("creative-director")

    def test_run_one_calls_provider_and_writes_report(self):
        env = {
            "SYNA_LLM_BASE_URL": "https://generativelanguage.googleapis.com/v1beta/openai",
            "SYNA_LLM_MODEL": "gemini-helium",
            "SYNA_LLM_API_KEY": "test-key-not-real",
        }
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "report.json"
            with patch.dict("os.environ", env, clear=True), \
                 patch.object(live_runtime, "DATABASE", Path(tmp) / "state.sqlite3"), \
                 patch.object(live_runtime, "OpenAICompatibleProvider", FakeProvider):
                result = live_runtime.run_one("ai-executive-director", "Create a short test plan.", output)
            self.assertEqual(result["status"], "succeeded")
            self.assertTrue(output.exists())
            saved = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(saved["model"], "gemini-helium")
            self.assertEqual(saved["agent_id"], "ai-executive-director")

    def test_rejects_wrong_model(self):
        env = {
            "SYNA_LLM_BASE_URL": "https://generativelanguage.googleapis.com/v1beta/openai",
            "SYNA_LLM_MODEL": "some-other-model",
            "SYNA_LLM_API_KEY": "test-key-not-real",
        }
        with tempfile.TemporaryDirectory() as tmp:
            with patch.dict("os.environ", env, clear=True), \
                 patch.object(live_runtime, "DATABASE", Path(tmp) / "state.sqlite3"):
                with self.assertRaises(Exception):
                    live_runtime.run_one(
                        "ai-executive-director", "Test", Path(tmp) / "report.json"
                    )


if __name__ == "__main__":
    unittest.main()
