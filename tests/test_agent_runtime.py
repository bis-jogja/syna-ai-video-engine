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

    def test_dependencies_are_valid(self):
        known = {stage["id"] for stage in runtime.PIPELINE}
        for stage in runtime.PIPELINE:
            self.assertTrue(set(stage["depends_on"]).issubset(known))

if __name__ == "__main__":
    unittest.main()
