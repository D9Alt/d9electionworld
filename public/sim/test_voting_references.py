import copy
import gzip
import importlib
import json
from pathlib import Path
import sys
import types
import unittest

sys.path.insert(0, str(Path(__file__).parent))
import registration
import voting_reference

ROOT = Path(__file__).resolve().parents[2]
import importlib.util
spec = importlib.util.spec_from_file_location('baseline_builder', ROOT/'scripts/build-voting-references.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)
spec = importlib.util.spec_from_file_location('observation_compiler', ROOT/'scripts/voting-baselines.py')
compiler = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compiler)


class VotingReferenceTests(unittest.TestCase):
    def test_norcal_data_and_functions_are_untouched(self):
        data = {'Example': {'NorCal city': {'population': 123}}}
        pvi = {'NorCal city': 42}
        ensure = lambda history: None
        voters = lambda city: {}
        sim = types.SimpleNamespace(CITY_DATA=data, CITY_PVI_REFERENCE=pvi,
                                    ensure_ideology_data=ensure, create_registered_voters=voters)
        before = copy.deepcopy(vars(sim))
        registration.install(sim, 'norcal')
        voting_reference.install(sim, 'norcal')
        self.assertEqual(sim.CITY_DATA, before['CITY_DATA'])
        self.assertIs(sim.CITY_DATA, data)
        self.assertIs(sim.CITY_PVI_REFERENCE, pvi)
        self.assertIs(sim.ensure_ideology_data, ensure)
        self.assertIs(sim.create_registered_voters, voters)
        self.assertNotIn('norcal', voting_reference.REFERENCES)

    def test_years_2022_2024_2026_receive_equal_weight_not_turnout(self):
        row = builder.baseline({'observations': [
            {'year': 2022, 'scope': 'municipality', 'geography': 'Example', 'republican_share': 30},
            {'year': 2024, 'scope': 'municipality', 'geography': 'Example', 'republican_share': 60},
            {'year': 2026, 'scope': 'municipality', 'geography': 'Example', 'republican_share': 90}]})
        self.assertEqual(row['republican_share'], 60)
        self.assertEqual(row['years'], [2022, 2024, 2026])
        self.assertEqual(row['missing_years'], [])

    def test_missing_2026_is_not_fabricated(self):
        row = voting_reference.REFERENCES['maine']['Portland']
        self.assertEqual(row['years'], [2022, 2024])
        self.assertEqual(row['missing_years'], [2026])
        self.assertEqual(len(row['observations']), 2)

    def test_actual_2026_wyoming_is_included(self):
        row = next(iter(voting_reference.REFERENCES['wyoming'].values()))
        self.assertEqual(row['years'], [2022, 2024, 2026])
        self.assertEqual(row['missing_years'], [])

    def test_baselines_are_not_all_counties(self):
        local = voting_reference.REFERENCES['maine']['Portland']
        self.assertEqual(local['scope'], 'municipality')
        self.assertEqual(local['geography'], 'Portland')
        for observation in local['observations']:
            self.assertEqual(observation['local_weight'], 1)
            self.assertNotEqual(observation['local_results'][0]['republican_share'], observation['fallback_results'][0]['republican_share'])

    def test_total_modes_are_not_double_counted(self):
        rows = [{'county_name': 'A', 'jurisdiction_name': 'B', 'precinct': 'C', 'office': 'US PRESIDENT', 'district': '', 'candidate': 'X', 'party_simplified': 'DEMOCRAT', 'mode': mode, 'votes': votes} for mode, votes in [('TOTAL', '100'), ('ELECTION DAY', '60'), ('ABSENTEE', '40')]]
        self.assertEqual(sum(r['votes'] for r in compiler.deduplicate_modes(rows)), 100)
        self.assertEqual(sum(r['votes'] for r in compiler.deduplicate_modes(rows[1:])), 100)

    def test_trenton_remains_conservative_with_multiple_years(self):
        row = voting_reference.REFERENCES['north-dakota']['Trenton']
        self.assertEqual(row['years'], [2022, 2024])
        self.assertEqual(row['geography'], 'Williams')
        self.assertGreater(row['republican_share'], 50)

    def test_fallbacks_are_explicit_not_fabricated_city_results(self):
        alaska = voting_reference.REFERENCES['alaska']['Bethel']
        self.assertEqual(alaska['scope'], 'named precinct proxy')
        self.assertEqual(alaska['geography'], 'Bethel')
        self.assertEqual(alaska['observations'][0]['local_weight'], .75)
        self.assertIn('not a verified city boundary', alaska['note'])
        self.assertEqual(voting_reference.REFERENCES['kansas']['Atchinson']['match_name'], 'Atchison')

    def test_data_update_preserves_python_formula_and_schedule(self):
        sim = importlib.import_module('NorthDakota_Simulator')
        formula = sim.simulate_election
        schedule = copy.deepcopy(sim.SENATE_SCHEDULE)
        limits = sim.term_limit_reached
        population = sum(row['population'] for cities in sim.CITY_DATA.values() for row in cities.values())
        registration.install(sim, 'north-dakota')
        self.assertIs(sim.simulate_election, formula)
        self.assertIs(sim.term_limit_reached, limits)
        self.assertEqual(sim.SENATE_SCHEDULE, schedule)
        self.assertEqual(sum(row['population'] for cities in sim.CITY_DATA.values() for row in cities.values()), population)
        self.assertEqual(population, 19662)
        for cities in sim.CITY_DATA.values():
            for row in cities.values():
                self.assertEqual(row['registered_democrats'] + row['registered_republicans'] + row['independents'], row['registered_voters'])
                self.assertEqual(row['election_democrats'] + row['election_republicans'] + row['election_independents'], row['registered_voters'])

    def test_all_seventeen_other_worlds_have_matching_assets_and_sources(self):
        self.assertEqual(len(voting_reference.REFERENCES), 18)
        root = Path(__file__).resolve().parents[1] / 'data'
        for world_id, references in voting_reference.REFERENCES.items():
            cities = json.loads(gzip.decompress((root/world_id/'cities.json.gz').read_bytes()))
            seed = json.loads(gzip.decompress((root/world_id/'seed.json.gz').read_bytes()))
            self.assertEqual(set(cities), set(references))
            for city, row in references.items():
                self.assertGreaterEqual(len(row['years']), 2)
                self.assertEqual(cities[city]['voting_reference'], row)
                self.assertAlmostEqual(cities[city]['pvi'], 100-row['republican_share'])
                self.assertEqual(seed['city_pvi'][city], row['republican_share'])
                self.assertTrue(row['source_url'].startswith('https://'))

    def test_named_precincts_blend_75_percent_local_25_percent_context(self):
        observation = voting_reference.REFERENCES['alaska']['Bethel']['observations'][0]
        local = sum(r['republican_share'] for r in observation['local_results'])/len(observation['local_results'])
        fallback = sum(r['republican_share'] for r in observation['fallback_results'])/len(observation['fallback_results'])
        self.assertAlmostEqual(observation['republican_share'], .75*local+.25*fallback, places=4)

    def test_decimal_vote_counts_are_not_dropped(self):
        self.assertEqual(compiler.vote_count('140.0'), 140)
        with self.assertRaises(ValueError):
            compiler.vote_count('*')

    def test_conflicting_counts_exclude_both_parties_not_guessed_results(self):
        base = {'county_name': 'A', 'jurisdiction_name': 'B', 'precinct': 'C', 'office': 'GOVERNOR', 'district': '', 'mode': 'TOTAL'}
        rows = [{**base, 'candidate': 'D', 'party_simplified': 'DEMOCRAT', 'votes': '10'},
                {**base, 'candidate': 'D', 'party_simplified': 'DEMOCRAT', 'votes': '20'},
                {**base, 'candidate': 'R', 'party_simplified': 'REPUBLICAN', 'votes': '15'}]
        self.assertEqual(compiler.deduplicate_modes(rows), [])


if __name__ == '__main__':
    unittest.main()