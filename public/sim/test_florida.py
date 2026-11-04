import contextlib
import importlib.util
import io
import pathlib
import tempfile
import unittest

path=pathlib.Path(__file__).with_name('Florida_Simulator.py')
spec=importlib.util.spec_from_file_location('fl_test',path)
sim=importlib.util.module_from_spec(spec)
spec.loader.exec_module(sim)


class FloridaRules(unittest.TestCase):
    def setUp(self):
        sim.history=sim.default_history()
        sim.current_year=2026
        sim.CANDIDATES_USED_THIS_YEAR=set()

    def test_uploaded_world_population_and_geography(self):
        self.assertEqual(sum(len(cs) for cs in sim.CITY_DATA.values()),48)
        self.assertEqual(sum(d['population'] for cs in sim.CITY_DATA.values() for d in cs.values()),14109)
        self.assertEqual(len(sim.CITY_DATA),7)
        self.assertEqual(sim.CITY_DATA['Leon']['Tallahassee']['population'],905)
        self.assertEqual(sim.CITY_DATA['Biscayne']['Miami']['population'],388)
        self.assertEqual((sim.SVG_VIEW_W,sim.SVG_VIEW_H),(118,128))

    def test_registration_reference_and_population_conservation(self):
        totals={k:0 for k in ['registered_voters','registered_democrats','registered_republicans','independents']}
        for cs in sim.CITY_DATA.values():
            for d in cs.values():
                self.assertEqual(d['registered_voters']+d['not_in_modeled_electorate'],d['population'])
                self.assertEqual(sum(d[k] for k in ['registered_democrats','registered_republicans','independents']),d['registered_voters'])
                for k in totals:totals[k]+=d[k]
        for key,share in [('registered_democrats',.3133),('registered_republicans',.3961),('independents',.2906)]:
            self.assertAlmostEqual(totals[key]/totals['registered_voters'],share,delta=.003)
        self.assertFalse(sim.REGISTRATION_MODEL['official_party_registration'])

    def test_voting_preference_remains_separate(self):
        for cs in sim.CITY_DATA.values():
            for city,d in cs.items():
                voters=sim.create_registered_voters(city)
                target=d['registered_voters']*sim.CITY_PVI_REFERENCE[city]/100
                self.assertLessEqual(abs(voters['registered_republicans']+voters['independents']/2-target),.5)

    def test_three_cycles_fill_every_office_on_shared_schedule(self):
        original_draw=sim.draw_map
        original_file=sim.HISTORY_FILE
        try:
            sim.draw_map=lambda *args:None
            with tempfile.TemporaryDirectory() as folder:
                sim.HISTORY_FILE=str(pathlib.Path(folder)/'Florida.json')
                with contextlib.redirect_stdout(io.StringIO()):
                    for _ in range(3):sim.main('ideology-and-elections')
                self.assertEqual(sim.history['year'],2032)
                self.assertEqual(len(sim.history['representatives']),48)
                self.assertEqual(len(sim.history['governors']),7)
                self.assertEqual(len(sim.history['senators']),14)
                self.assertTrue(sim.history['president'])
        finally:
            sim.draw_map=original_draw
            sim.HISTORY_FILE=original_file

if __name__=='__main__':unittest.main()