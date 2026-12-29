import importlib.util
import unittest
from pathlib import Path

MODULE = Path(__file__).resolve().parents[1] / "agents" / "runtime.py"
spec = importlib.util.spec_from_file_location("syna_runtime", MODULE)
runtime = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runtime)


class AgentRuntimeTests(unittest.TestCase):
    def test_registry_validates(self):
        ok, messages = runtime.validate()
        self.assertTrue(ok, messages)

    def test_plan_has_all_agents_once(self):
        plan = runtime.build_plan("Create a cinematic 15-second city film")
        task_ids = [task["agent_id"] for stage in plan["stages"] for task in stage["tasks"]]
        self.assertEqual(len(task_ids), len(set(task_ids)))
        self.assertEqual(len(task_ids), 35)
        self.assertEqual(plan["execution_status"], "plan_only")

    def test_dependencies_are_valid_and_audio_can_run_in_parallel(self):
        known = {stage["id"] for stage in runtime.PIPELINE}
        for stage in runtime.PIPELINE:
            self.assertTrue(set(stage["depends_on"]).issubset(known))
        by_id = {stage["id"]: stage for stage in runtime.PIPELINE}
        self.assertEqual(by_id["audio"]["depends_on"], ["planning"])
        self.assertEqual(by_id["quality"]["depends_on"], ["postproduction", "audio"])

    def test_pipeline_is_loaded_from_manifest_and_covers_registry(self):
        data = runtime.load_manifest()
        self.assertEqual(runtime.PIPELINE, data["pipeline_dag"])
        assigned = [agent for stage in runtime.PIPELINE for agent in stage["agents"]]
        registered = [agent["id"] for agent in data["agents"]]
        self.assertCountEqual(assigned, registered)
        self.assertEqual(data["orchestration"]["flow"], [stage["id"] for stage in runtime.PIPELINE])

    def test_cycle_is_rejected(self):
        data = runtime.load_manifest()
        data["pipeline_dag"][0]["depends_on"] = ["quality"]
        ok, errors = runtime.validate_data(data)
        self.assertFalse(ok)
        self.assertTrue(any("cycle" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
