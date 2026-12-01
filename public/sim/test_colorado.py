import contextlib
import importlib.util
import io
import pathlib
import tempfile
import unittest

path = pathlib.Path(__file__).with_name('Colorado_Simulator.py')
spec = importlib.util.spec_from_file_location('colorado_test', path)
sim = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sim)


class ColoradoRules(unittest.TestCase):
    def setUp(self):
        sim.history = sim.default_history()
        sim.current_year = 2026
        sim.CANDIDATES_USED_THIS_YEAR = set()

    def test_uploaded_world_population_and_geography(self):
        self.assertEqual(sum(len(cities) for cities in sim.CITY_DATA.values()), 32)
        self.assertEqual(sum(data['population'] for cities in sim.CITY_DATA.values() for data in cities.values()), 16088)
        self.assertEqual(len(sim.CITY_DATA), 5)
        self.assertEqual(sim.CITY_DATA['Colorado Valley']['Denver']['population'], 481)
        self.assertEqual(sim.CITY_DATA['Colorado Valley']['Colorado Springs']['population'], 905)
        self.assertEqual((sim.SVG_VIEW_W, sim.SVG_VIEW_H), (80, 56))

    def test_registration_population_and_statewide_shares(self):
        totals = {key: 0 for key in ['registered_voters', 'registered_democrats', 'registered_republicans', 'independents']}
        for cities in sim.CITY_DATA.values():
            for data in cities.values():
                self.assertEqual(data['registered_voters'] + data['not_in_modeled_electorate'], data['population'])
                self.assertEqual(sum(data[key] for key in ['registered_democrats', 'registered_republicans', 'independents']), data['registered_voters'])
                for key in totals:
                    totals[key] += data[key]
        for key, share in [('registered_democrats', .27), ('registered_republicans', .25), ('independents', .48)]:
            self.assertAlmostEqual(totals[key] / totals['registered_voters'], share, delta=.003)
        self.assertFalse(sim.REGISTRATION_MODEL['official_party_registration'])

    def test_voting_preference_remains_separate_from_registration(self):
        for cities in sim.CITY_DATA.values():
            for city, data in cities.items():
                voters = sim.create_registered_voters(city)
                target = data['registered_voters'] * sim.CITY_PVI_REFERENCE[city] / 100
                self.assertLessEqual(abs(voters['registered_republicans'] + voters['independents'] / 2 - target), .5)

    def test_three_cycles_fill_every_office_on_shared_schedule(self):
        original_draw = sim.draw_map
        original_file = sim.HISTORY_FILE
        try:
            sim.draw_map = lambda *args: None
            with tempfile.TemporaryDirectory() as folder:
                sim.HISTORY_FILE = str(pathlib.Path(folder) / 'Colorado.json')
                with contextlib.redirect_stdout(io.StringIO()):
                    for _ in range(3):
                        sim.main('ideology-and-elections')
                self.assertEqual(sim.history['year'], 2032)
                self.assertEqual(len(sim.history['representatives']), 32)
                self.assertEqual(len(sim.history['governors']), 5)
                self.assertEqual(len(sim.history['senators']), 10)
                self.assertTrue(sim.history['president'])
        finally:
            sim.draw_map = original_draw
            sim.HISTORY_FILE = original_file


if __name__ == '__main__':
    unittest.main()
