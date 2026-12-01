"""Tests for the isolated sandbox wrapper around the unchanged election engine."""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import NorCal_Simulator_Full as sim
import sandbox


def person(name, party, quality, city="Klamath", state="North Redwood Coast"):
    return {
        "name": name,
        "party": party,
        "quality": quality,
        "home_city": city,
        "home_state": state,
        "terms": 2,
        "approval": 50,
    }


class SandboxTests(unittest.TestCase):
    def source(self):
        return {
            "year": 2226,
            "politicians": {},
            "election_history": {},
            "seat_history": {},
            "representatives": {"Klamath": person("Incumbent Democrat", "Democrat", 55)},
            "governors": {"North Redwood Coast": person("Incumbent Republican", "Republican", 73)},
            "senators": {},
            "president": None,
            "vice_president": None,
        }

    def test_environment_includes_positive_and_negative_thirty(self):
        self.assertEqual(sandbox._environment(-30), -30)
        self.assertEqual(sandbox._environment(30), 30)
        with self.assertRaises(ValueError):
            sandbox._environment(-30.5)
        with self.assertRaises(ValueError):
            sandbox._environment(30.5)

    def test_house_incumbent_keeps_name_party_and_quality(self):
        roster = sandbox.create_roster(sim, "norcal", self.source(), 7)
        race = next(row for row in roster if row["seatId"] == "Representative | Klamath")
        incumbent = race["candidates"][0]
        challenger = race["candidates"][1]
        self.assertEqual(incumbent["name"], "Incumbent Democrat")
        self.assertEqual(incumbent["quality"], 55)
        self.assertTrue(incumbent["isIncumbent"])
        self.assertEqual(race["incumbentIndex"], 0)
        self.assertEqual(challenger["party"], "Republican")
        self.assertNotEqual(challenger["name"], incumbent["name"])
        self.assertFalse(challenger["isIncumbent"])

    def test_republican_governor_is_the_republican_candidate(self):
        roster = sandbox.create_roster(sim, "norcal", self.source(), 7)
        race = next(row for row in roster if row["seatId"] == "Governor | North Redwood Coast")
        self.assertEqual(race["incumbentIndex"], 1)
        self.assertEqual(race["candidates"][1]["name"], "Incumbent Republican")
        self.assertEqual(race["candidates"][1]["quality"], 73)
        self.assertEqual(race["candidates"][0]["party"], "Democrat")

    def test_live_evaluation_uses_the_incumbent_and_edited_challenger_quality(self):
        source = self.source()
        roster = sandbox.create_roster(sim, "norcal", source, 7)
        race = next(row for row in roster if row["seatId"] == "Representative | Klamath")
        race["candidates"][1]["quality"] = 88
        original_history = sim.history
        result = sandbox.evaluate(sim, source, [race], -30, 7)[0]
        self.assertEqual(result["candidates"][0]["name"], "Incumbent Democrat")
        self.assertEqual(result["candidates"][0]["quality"], 55)
        self.assertEqual(result["candidates"][1]["quality"], 88)
        self.assertIn(result["incumbent_status"], {"Incumbent re-elected", "Incumbent defeated"})
        self.assertEqual(sim.history.get("representatives"), {})

    def test_isolation_restores_history_and_random_state(self):
        source = self.source()
        original_history = sim.history
        before = copy.deepcopy(sim.history)
        sandbox.create_roster(sim, "norcal", source, 7)
        self.assertIs(sim.history, original_history)
        self.assertEqual(sim.history, before)


if __name__ == "__main__":
    unittest.main()
