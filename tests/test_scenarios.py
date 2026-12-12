import json
import pathlib
import tempfile
import unittest

from build_game import ROOT, build, verify


class ScenarioTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "scenarios.json").read_text(encoding="utf-8"))

    def test_first_eligible_is_not_always_oldest_overall(self):
        self.assertEqual(verify(self.data).callback_ids, (2, 6, 4))

    def test_known_zero_and_unknown_hold_but_can_be_recalled(self):
        result = verify(self.data)
        self.assertEqual(result.hold_ids, (2, 4, 6, 7, 8, 9, 11))
        self.assertEqual(result.final_queue, (7, 8, 9, 11))
        self.assertEqual(result.score, 1500)

    def test_missing_status_must_not_be_coerced_to_full(self):
        self.data["rounds"][0][0][1][0] = None
        with self.assertRaises(ValueError):
            verify(self.data)

    def test_no_eligible_callback_keeps_everyone_waiting(self):
        self.data["callback_capacity"][0] = [0, -1, 0]
        result = verify(self.data)
        self.assertEqual(result.callback_ids[0], 0)
        self.assertEqual(result.callback_ids[1], 2)

    def test_build_emits_real_graph_of_rounds(self):
        with tempfile.TemporaryDirectory() as folder:
            output = pathlib.Path(folder) / "index.html"
            build(self.data, output)
            artifact = output.read_text(encoding="utf-8")
            self.assertIn("const rounds = ", artifact)
            self.assertIn("const recallStates = ", artifact)
            self.assertNotIn("FIXTURE_START", artifact)
