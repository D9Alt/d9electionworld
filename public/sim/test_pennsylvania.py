import importlib.util
import pathlib
import unittest
import tempfile

path = pathlib.Path(__file__).with_name('Pennsylvania_Simulator.py')
spec = importlib.util.spec_from_file_location('pa_test', path)
sim = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sim)

class PennsylvaniaRules(unittest.TestCase):
    def setUp(self):
        sim.history = sim.default_history()
        sim.current_year = 2026
        sim.CANDIDATES_USED_THIS_YEAR = set()

    def test_worldbox_population_and_city_count(self):
        self.assertEqual(sum(len(cs) for cs in sim.CITY_DATA.values()), 35)
        self.assertEqual(sum(c['population'] for cs in sim.CITY_DATA.values() for c in cs.values()), 12059)
        self.assertEqual(sim.CITY_DATA['Amish Autonomous Region']['Lancaster']['population'], 430)

    def test_amish_has_governor_and_house(self):
        sim.simulate_governor('Amish Autonomous Region', 0)
        sim.simulate_representative('Lancaster', 0)
        self.assertIn('Amish Autonomous Region', sim.history['governors'])
        self.assertIn('Lancaster', sim.history['representatives'])

    def test_amish_has_no_senate_in_any_class_or_direct_call(self):
        for seats in sim.SENATE_SCHEDULE.values():
            self.assertNotIn('Amish Autonomous Region', [s for s, seat in seats])
        with self.assertRaises(ValueError):
            sim.simulate_senator('Amish Autonomous Region', 1, 0)
        self.assertEqual(sim.history['senators'], {})

    def test_amish_candidates_use_dutch_names_for_both_parties(self):
        for party in ['Democrat','Republican']:
            for _ in range(30):
                person = sim.generate_candidate(party, home_state='Amish Autonomous Region')
                first, last = person['name'].split(' ')
                self.assertIn(first, sim.DUTCH_MALE_NAMES + sim.DUTCH_FEMALE_NAMES)
                self.assertIn(last, sim.DUTCH_LAST_NAMES)
                self.assertEqual(person['home_city'], 'Lancaster')

    def test_registration_conserves_saved_population(self):
        for cs in sim.CITY_DATA.values():
            for d in cs.values():
                total = d['registered_democrats']+d['registered_republicans']+d['independents']
                self.assertEqual(total, d['registered_voters'])
                self.assertEqual(total+d['not_in_modeled_electorate'], d['population'])

    def test_registration_reference_is_not_an_official_city_roll(self):
        sim.ensure_ideology_data(sim.history)
        self.assertFalse(sim.history['registration_model']['official_party_registration'])
        self.assertEqual(sim.REGISTRATION_MODEL['reference_party_shares'], {'Democrat': .436, 'Republican': .405, 'Other': .159})
        totals = {k: sum(d[k] for cs in sim.CITY_DATA.values() for d in cs.values()) for k in ['registered_voters','registered_democrats','registered_republicans','independents']}
        for key,share in [('registered_democrats',.436),('registered_republicans',.405),('independents',.159)]:
            self.assertAlmostEqual(totals[key]/totals['registered_voters'], share, delta=.003)

    def test_party_registration_and_voting_preference_are_separate(self):
        city = sim.CITY_DATA['Amish Autonomous Region']['Lancaster']
        self.assertEqual(city['registered_voters'], round(430*.78*.80))
        voters = sim.create_registered_voters('Lancaster')
        self.assertEqual(voters['registered_republicans'], city['election_republicans'])
        self.assertNotEqual(voters['registered_republicans'], city['registered_republicans'])
        self.assertLessEqual(abs((voters['registered_republicans']+voters['independents']/2)/city['registered_voters']-.65), .002)

    def test_three_cycles_never_create_amish_senators(self):
        import contextlib
        import io
        original_draw = sim.draw_map
        try:
            sim.draw_map = lambda *args: None
            with tempfile.TemporaryDirectory() as folder:
                sim.HISTORY_FILE = str(pathlib.Path(folder) / 'Pennsylvania.json')
                with contextlib.redirect_stdout(io.StringIO()):
                    for _ in range(3):
                        sim.main('ideology-and-elections')
                self.assertEqual(sim.history['year'], 2032)
                self.assertEqual(len(sim.history['senators']), 12)
                self.assertFalse(any('Amish' in seat for seat in sim.history['senators']))
                self.assertIn('Amish Autonomous Region', sim.history['governors'])
                self.assertIn('Lancaster', sim.history['representatives'])
        finally:
            sim.draw_map = original_draw

if __name__ == '__main__':
    unittest.main()