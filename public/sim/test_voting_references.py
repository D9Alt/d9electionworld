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

    def test_trenton_uses_actual_williams_county_vote_counts(self):
        row = voting_reference.REFERENCES['north-dakota']['Trenton']
        self.assertEqual(row['year'], 2024)
        self.assertEqual(row['geography'], 'Williams County')
        self.assertEqual(row['republican_votes'], 12501)
        self.assertEqual(row['democratic_votes'], 2276)
        self.assertAlmostEqual(row['republican_share'], 100*12501/(12501+2276), places=4)
        self.assertGreater(row['republican_share'], 50)

    def test_fallbacks_are_explicit_not_fabricated_city_results(self):
        alaska = voting_reference.REFERENCES['alaska']['Bethel']
        self.assertEqual(alaska['scope'], 'statewide fallback')
        self.assertEqual(alaska['geography'], 'Alaska')
        self.assertIn('coarse fallback', alaska['note'])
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
        self.assertEqual(len(voting_reference.REFERENCES), 17)
        root = Path(__file__).resolve().parents[1] / 'data'
        for world_id, references in voting_reference.REFERENCES.items():
            cities = json.loads(gzip.decompress((root/world_id/'cities.json.gz').read_bytes()))
            seed = json.loads(gzip.decompress((root/world_id/'seed.json.gz').read_bytes()))
            self.assertEqual(set(cities), set(references))
            for city, row in references.items():
                self.assertEqual(cities[city]['voting_reference'], row)
                self.assertAlmostEqual(cities[city]['pvi'], 100-row['republican_share'])
                self.assertEqual(seed['city_pvi'][city], row['republican_share'])
                self.assertTrue(row['source_url'].startswith('https://'))


if __name__ == '__main__':
    unittest.main()