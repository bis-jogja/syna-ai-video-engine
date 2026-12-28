import tempfile
import unittest
from pathlib import Path

from agents.state import StateStore


class StateStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = StateStore(Path(self.temp.name) / "state.sqlite3")
        self.store.create_project("p1", "Test project")

    def tearDown(self):
        self.store.close()
        self.temp.cleanup()

    def test_task_lifecycle_is_audited(self):
        self.store.create_task("t1", "p1", "creative-director", "executive",
                               {"brief": "test"})
        self.assertEqual(self.store.task("t1")["status"], "queued")
        self.store.transition_task("t1", "running")
        self.store.transition_task("t1", "succeeded",
                                   output={"decision": "approved"})
        row = self.store.task("t1")
        self.assertEqual(row["status"], "succeeded")
        self.assertIn("approved", row["output_json"])

    def test_invalid_transition_is_rejected(self):
        self.store.create_task("t2", "p1", "ffmpeg-master", "postproduction", {})
        with self.assertRaises(ValueError):
            self.store.transition_task("t2", "succeeded")

    def test_unknown_task_is_rejected(self):
        with self.assertRaises(KeyError):
            self.store.transition_task("missing", "running")


if __name__ == "__main__":
    unittest.main()
