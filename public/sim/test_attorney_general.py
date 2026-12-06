import importlib
import os
import random
import tempfile
import unittest

import election_controls as controls


def cycles(module, world_id, count, seed=7):
    sim = importlib.import_module(module)
    folder = tempfile.mkdtemp()
    sim.HISTORY_FILE = os.path.join(folder, 'world.json')
    random.seed(seed)
    previous = os.getcwd()
    os.chdir(folder)
    try:
        for _ in range(count):
            controls.run(sim, lambda: sim.main('ideology-and-elections'), world_id=world_id)
    finally:
        os.chdir(previous)
    return sim


class AttorneyGeneralTests(unittest.TestCase):
    def check(self, module, world_id):
        sim = cycles(module, world_id, 4)
        history = sim.history
        presidential = [k for k in history['election_history'] if k.startswith('President | ')][0]
        seat = presidential.replace('President', 'Attorney General', 1)
        races = history['election_history'][seat]
        # Elected nationwide on the President's schedule, never in other years.
        self.assertEqual([r['year'] for r in races], [r['year'] for r in history['election_history'][presidential]])
        self.assertEqual(history['attorney_general']['name'], races[-1]['winner'])
        self.assertEqual(history['attorney_general']['office'], 'Attorney General')
        tenures = history['seat_history'][seat]
        self.assertEqual(sum(t.get('end_year') is None for t in tenures), 1)
        self.assertEqual(sim.find_current_office(history['attorney_general']['name'])[0], None)
        return sim

    def test_generated_world_elects_attorney_general_with_president(self):
        self.check('Vermont_Simulator', 'vermont')

    def test_new_worlds_elect_attorney_general(self):
        for module, world in (('Michigan_Simulator', 'michigan'), ('Georgia_Simulator', 'georgia'), ('SouthernCalifornia_Simulator', 'southern-california')):
            with self.subTest(world):
                self.check(module, world)

    def test_attorney_general_leaves_original_schedule_unchanged(self):
        with_office = cycles('Vermont_Simulator', 'vermont', 4)
        schedule = {k: [r['year'] for r in v] for k, v in with_office.history['election_history'].items() if not k.startswith('Attorney General')}
        for seat, years in schedule.items():
            office = seat.split(' | ')[0]
            gap = {'Representative': 2, 'Governor': 4, 'President': 4, 'Senator': 6}[office]
            self.assertTrue(all(b - a in (gap, 2, 4, 6) for a, b in zip(years, years[1:])), seat)
        self.assertNotIn('Attorney General', {k.split(' | ')[0] for k in schedule})


if __name__ == '__main__':
    unittest.main()
