import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agents import live_runtime


VALID_OUTPUT = {
    "project_understanding": {"summary": "Test project"},
    "repository_facts": {"verified_facts": [], "inferences": [], "unknowns": []},
    "agent_registry_assessment": {},
    "pipeline_assessment": {},
    "technical_priorities": [],
    "phased_roadmap": [],
    "risks_and_unknowns": [],
    "evidence": [{"file_path": "agents/manifest.json", "finding": "35 agents are registered."}],
    "approval_required": {"mandatory_human_approval": True},
}


class FakeProvider:
    last_user = ""

    def __init__(self, config):
        self.config = config

    def chat(self, **kwargs):
        FakeProvider.last_user = kwargs.get("user", "")
        return json.dumps(VALID_OUTPUT)


class InvalidProvider(FakeProvider):
    def chat(self, **kwargs):
        return "not valid JSON"


class LiveRuntimeTests(unittest.TestCase):
    def test_only_director_is_allowlisted(self):
        self.assertEqual(live_runtime.load_agent("ai-executive-director")["id"], "ai-executive-director")
        with self.assertRaises(ValueError):
            live_runtime.load_agent("creative-director")

    def test_run_one_calls_provider_and_writes_schema_valid_report(self):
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
            self.assertEqual(saved["repository_context"]["agent_profiles_included"], 35)
            self.assertEqual(saved["repository_context"]["pipeline_stages_included"], 7)
            self.assertIn("READ-ONLY REPOSITORY SNAPSHOT", FakeProvider.last_user)
            self.assertIn("ai-executive-director", FakeProvider.last_user)
            self.assertEqual(saved["result"], VALID_OUTPUT)

    def test_invalid_model_output_is_rejected_and_not_reported_as_success(self):
        env = {
            "SYNA_LLM_BASE_URL": "https://generativelanguage.googleapis.com/v1beta/openai",
            "SYNA_LLM_MODEL": "gemini-helium",
            "SYNA_LLM_API_KEY": "test-key-not-real",
        }
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "report.json"
            with patch.dict("os.environ", env, clear=True), \
                 patch.object(live_runtime, "DATABASE", Path(tmp) / "state.sqlite3"), \
                 patch.object(live_runtime, "OpenAICompatibleProvider", InvalidProvider):
                with self.assertRaisesRegex(ValueError, "invalid JSON"):
                    live_runtime.run_one("ai-executive-director", "Test", output)
            self.assertFalse(output.exists())

    def test_rejects_missing_required_fields(self):
        with self.assertRaisesRegex(ValueError, "missing required fields"):
            live_runtime.validate_director_output({"project_understanding": {}})

    def test_rejects_evidence_without_file_and_finding(self):
        invalid = dict(VALID_OUTPUT)
        invalid["evidence"] = [{"file_path": "README.md"}]
        with self.assertRaisesRegex(ValueError, "file_path and finding"):
            live_runtime.validate_director_output(invalid)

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
                    live_runtime.run_one("ai-executive-director", "Test", Path(tmp) / "report.json")


if __name__ == "__main__":
    unittest.main()
