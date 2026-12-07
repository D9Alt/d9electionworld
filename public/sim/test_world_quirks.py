import importlib
import os
import random
import tempfile
import unittest

import election_controls as controls
import world_quirks


def load(module, world_id):
    sim = importlib.reload(importlib.import_module(module))
    sim._quirks_installed = False
    world_quirks.install(sim, world_id)
    return sim


def run_cycles(sim, world_id, count):
    folder = tempfile.mkdtemp()
    sim.HISTORY_FILE = os.path.join(folder, 'world.json')
    random.seed(11)
    previous = os.getcwd()
    os.chdir(folder)
    try:
        for _ in range(count):
            controls.run(sim, lambda: sim.main('ideology-and-elections'), world_id=world_id)
    finally:
        os.chdir(previous)
    return sim.history


def governor_years(history):
    return sorted({r['year'] for seat, races in history['election_history'].items() if seat.startswith('Governor | ') for r in races})


class WorldQuirkTests(unittest.TestCase):
    def test_norcal_has_no_quirks(self):
        self.assertNotIn('norcal', world_quirks.QUIRKS)
        source = open(os.path.join(os.path.dirname(__file__), 'NorCal_Simulator_Full.py')).read()
        self.assertNotIn('governor_election_year', source)

    def test_one_term_governor_state(self):
        sim = load('Georgia_Simulator', 'georgia')
        self.assertTrue(sim.term_limit_reached({'terms': 1, 'home_state': 'Blue Ridge'}, 'Governor'))
        self.assertFalse(sim.term_limit_reached({'terms': 1, 'home_state': 'Fulton'}, 'Governor'))
        self.assertTrue(sim.term_limit_reached({'terms': 2, 'home_state': 'Fulton'}, 'Governor'))

    def test_state_without_governor_term_limit(self):
        sim = load('Wyoming_Simulator', 'wyoming')
        self.assertFalse(sim.term_limit_reached({'terms': 9, 'home_state': 'Yellowstone'}, 'Governor'))
        self.assertTrue(sim.term_limit_reached({'terms': 2, 'home_state': 'Teton'}, 'Governor'))
        self.assertTrue(sim.term_limit_reached({'terms': 2}, 'President'))

    def test_congressional_term_limits(self):
        sim = load('Michigan_Simulator', 'michigan')
        self.assertFalse(sim.term_limit_reached({'terms': 5}, 'Representative'))
        self.assertTrue(sim.term_limit_reached({'terms': 6}, 'Representative'))
        self.assertTrue(sim.term_limit_reached({'terms': 2}, 'Senator'))
        unlimited = load('Georgia_Simulator', 'georgia')
        self.assertFalse(unlimited.term_limit_reached({'terms': 30}, 'Representative'))

    def test_governor_elections_in_presidential_years(self):
        history = run_cycles(load('WestVirginia_Simulator', 'west-virginia'), 'west-virginia', 5)
        # 2026 seats the first governors; afterwards only presidential years.
        self.assertEqual(governor_years(history), [2026, 2028, 2032])
        self.assertTrue(all(g['next_election'] == 2036 for g in history['governors'].values()))

    def test_two_year_governor_terms(self):
        history = run_cycles(load('Vermont_Simulator', 'vermont'), 'vermont', 4)
        self.assertEqual(governor_years(history), [2026, 2028, 2030, 2032])

    def test_worlds_without_schedule_quirk_keep_midterm_governors(self):
        history = run_cycles(load('Georgia_Simulator', 'georgia'), 'georgia', 4)
        self.assertEqual(governor_years(history), [2026, 2030])


if __name__ == '__main__':
    unittest.main()
