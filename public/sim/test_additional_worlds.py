import contextlib
import copy
import importlib
import io
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).parent))
import cultural_names
import election_controls
import registration

WORLDS = [('tennessee', 'Tennessee_Simulator', 41, 9901, 6),
          ('west-virginia', 'WestVirginia_Simulator', 25, 6840, 5),
          ('wyoming', 'Wyoming_Simulator', 31, 19884, 6),
          ('maine', 'Maine_Simulator', 30, 5747, 5),
          ('new-jersey', 'NewJersey_Simulator', 32, 10783, 5)]


class AdditionalWorldTests(unittest.TestCase):
    def test_each_world_uses_its_uploaded_population_and_geography(self):
        for world_id, module, city_count, population, states in WORLDS:
            with self.subTest(world=world_id):
                sim = importlib.import_module(module)
                self.assertEqual(sum(len(cities) for cities in sim.CITY_DATA.values()), city_count)
                self.assertEqual(sum(row['population'] for cities in sim.CITY_DATA.values() for row in cities.values()), population)
                self.assertEqual(len(sim.CITY_DATA), states)

    def test_new_worlds_keep_executive_term_limits(self):
        for world_id, module, *_ in WORLDS:
            with self.subTest(world=world_id):
                sim = importlib.import_module(module)
                self.assertTrue(sim.term_limit_reached({'terms': 2}, 'President'))
                self.assertTrue(sim.term_limit_reached({'terms': 2}, 'Governor'))
                self.assertFalse(sim.term_limit_reached({'terms': 1}, 'President'))

    def test_aroostook_candidates_receive_acadian_names(self):
        sim = importlib.import_module('Maine_Simulator')
        sim.history = sim.default_history()
        sim.current_year = 2026
        sim.CANDIDATES_USED_THIS_YEAR = set()
        sim._culture_installed = False
        cultural_names.install(sim, 'maine')
        for city in sim.CITY_DATA['Aroostook']:
            self.assertEqual(cultural_names.infer_culture(sim, 'maine', city), 'Acadian')
            candidate = sim.generate_candidate('Democrat', 'Representative', 'Aroostook', city)
            self.assertEqual(candidate['culture'], 'Acadian')
            self.assertIn(candidate['name'].split(' ', 1)[0], cultural_names.POOLS['Acadian'][0] + cultural_names.POOLS['Acadian'][1])
            self.assertIn(candidate['name'].split(' ', 1)[1], cultural_names.POOLS['Acadian'][2])
        self.assertEqual(cultural_names.infer_culture(sim, 'maine', 'Bangor'), 'Standard')

    def test_three_cycles_follow_original_schedule_and_record_votes(self):
        for world_id, module, city_count, _, states in WORLDS:
            with self.subTest(world=world_id):
                sim = importlib.reload(importlib.import_module(module))
                sim._culture_installed = False
                cultural_names.install(sim, world_id)
                registration.install(sim, world_id)
                schedule = copy.deepcopy(sim.SENATE_SCHEDULE)
                sim.draw_map = lambda *args: None
                sim.PROPERTY_OPTIONS['skip'] = True
                with tempfile.TemporaryDirectory() as folder:
                    sim.HISTORY_FILE = str(Path(folder)/'World.json')
                    with contextlib.redirect_stdout(io.StringIO()):
                        for _ in range(3):
                            election_controls.run(sim, lambda: sim.main('ideology-and-elections'), 0, 'Neutral', world_id)
                    self.assertEqual(sim.history['year'], 2032)
                    self.assertEqual(len(sim.history['representatives']), city_count)
                    self.assertEqual(len(sim.history['governors']), states)
                    self.assertEqual(len(sim.history['senators']), states*2)
                    self.assertEqual(sim.SENATE_SCHEDULE, schedule)
                    self.assertEqual([row['senate_class'] for row in sim.history['past_elections']], [0, 1, 2])
                    self.assertEqual([row['presidential_election_held'] for row in sim.history['past_elections']], [False, True, False])
                    for races in sim.history['election_history'].values():
                        for race in races:
                            self.assertGreater(race['total_votes'], 0)
                            self.assertEqual(race['total_votes'], race['democratic_votes']+race['republican_votes'])


if __name__ == '__main__':
    unittest.main()