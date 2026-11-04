import contextlib
import importlib.util
import io
import pathlib
import tempfile
import unittest

path=pathlib.Path(__file__).with_name('Alaska_Simulator.py')
spec=importlib.util.spec_from_file_location('ak_test',path)
sim=importlib.util.module_from_spec(spec)
spec.loader.exec_module(sim)


class AlaskaRules(unittest.TestCase):
    def setUp(self):
        sim.history=sim.default_history()
        sim.current_year=2026
        sim.CANDIDATES_USED_THIS_YEAR=set()

    def test_worldbox_population_and_geography(self):
        self.assertEqual(sum(len(cs) for cs in sim.CITY_DATA.values()),33)
        self.assertEqual(sum(d['population'] for cs in sim.CITY_DATA.values() for d in cs.values()),16456)
        self.assertEqual(len(sim.CITY_DATA),5)
        self.assertEqual(sim.CITY_DATA['Klondike']['Fairbanks']['population'],1721)
        self.assertEqual(sim.CITY_DATA['Tongass']['Juneau']['population'],44)
        self.assertEqual((sim.SVG_VIEW_W,sim.SVG_VIEW_H),(112,108))

    def test_registration_reference_and_population_conservation(self):
        totals={k:0 for k in ['registered_voters','registered_democrats','registered_republicans','independents']}
        for cs in sim.CITY_DATA.values():
            for d in cs.values():
                self.assertEqual(d['registered_voters']+d['not_in_modeled_electorate'],d['population'])
                self.assertEqual(sum(d[k] for k in ['registered_democrats','registered_republicans','independents']),d['registered_voters'])
                for k in totals: totals[k]+=d[k]
        for key,share in [('registered_democrats',.1231),('registered_republicans',.2396),('independents',.6373)]:
            self.assertAlmostEqual(totals[key]/totals['registered_voters'],share,delta=.003)
        self.assertFalse(sim.REGISTRATION_MODEL['official_party_registration'])
        self.assertGreater(totals['independents'],totals['registered_democrats']+totals['registered_republicans'])

    def test_registration_does_not_replace_voting_lean(self):
        for cs in sim.CITY_DATA.values():
            for city,d in cs.items():
                voters=sim.create_registered_voters(city)
                target=d['registered_voters']*sim.CITY_PVI_REFERENCE[city]/100
                self.assertLessEqual(abs(voters['registered_republicans']+voters['independents']/2-target),.5)

    def test_three_cycles_create_all_offices(self):
        original_draw=sim.draw_map
        original_file=sim.HISTORY_FILE
        try:
            sim.draw_map=lambda *args:None
            with tempfile.TemporaryDirectory() as folder:
                sim.HISTORY_FILE=str(pathlib.Path(folder)/'Alaska.json')
                with contextlib.redirect_stdout(io.StringIO()):
                    for _ in range(3):sim.main('ideology-and-elections')
                self.assertEqual(sim.history['year'],2032)
                self.assertEqual(len(sim.history['representatives']),33)
                self.assertEqual(len(sim.history['governors']),5)
                self.assertEqual(len(sim.history['senators']),10)
                self.assertTrue(sim.history['president'])
                self.assertEqual(len({(state,seat) for seats in sim.SENATE_SCHEDULE.values() for state,seat in seats}),10)
        finally:
            sim.draw_map=original_draw
            sim.HISTORY_FILE=original_file

if __name__=='__main__':unittest.main()