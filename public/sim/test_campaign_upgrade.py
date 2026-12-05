import copy
import importlib
import importlib.util
import json
from pathlib import Path
import random
import types
import unittest

import cultural_names
import demographics
import election_controls as controls
import primaries
import registration

ROOT = Path(__file__).resolve().parents[2]


class CampaignUpgradeTests(unittest.TestCase):
    def primary_row(self):
        pools = {party: [{'name': f'{party} Candidate {i}', 'party': party, 'quality': 20+30*i, 'fundraising': 0, 'home_city': 'Cody'} for i in range(3)] for party in ('Democrat', 'Republican')}
        return {'seatId': 'Representative | Cody', 'seat': 'Cody', 'office': 'Representative', 'cities': ['Cody'], 'incumbent': None,
                'poll_seed': 1234, 'primary_seed': 8912, 'primary_pools': pools, 'candidates': [pools['Democrat'][0], pools['Republican'][0]], 'primary_done': False}

    def test_primary_candidate_limits_are_one_to_three(self):
        row = self.primary_row()
        for count in (1, 2, 3):
            candidates = row['primary_pools']['Democrat'][:count]
            self.assertEqual(len(primaries.roster(row, {'Democrat': {'primary_candidates': candidates}}, 'Democrat')), count)
        self.assertEqual(primaries.roster(row, {'Democrat': {'primary_candidates': []}}, 'Democrat'), [])
        for candidates in (row['primary_pools']['Democrat']+[{'name': 'Fourth'}],):
            with self.assertRaises(ValueError):
                primaries.roster(row, {'Democrat': {'primary_candidates': candidates}}, 'Democrat')

    def test_unopposed_primary_nominates_without_fabricated_ballots(self):
        sim = importlib.import_module('Wyoming_Simulator')
        row = self.primary_row()
        primaries.resolve(sim, [row], {})
        self.assertTrue(row['primary_done'])
        self.assertEqual(row['primary_results']['Democrat']['winner'], 'Democrat Candidate 0')
        self.assertTrue(row['primary_results']['Democrat']['unopposed'])
        self.assertEqual(row['primary_results']['Democrat']['total_votes'], 0)

    def test_automatic_challengers_are_random_but_never_empty(self):
        counts = {primaries.automatic_count(seed) for seed in range(100)}
        self.assertEqual(counts, {1, 2, 3})

    def test_empty_party_is_only_explicit_and_general_race_is_uncontested(self):
        sim = importlib.import_module('Wyoming_Simulator')
        row = self.primary_row()
        primaries.resolve(sim, [row], {row['seatId']: {'Republican': {'primary_candidates': []}}})
        self.assertIsNone(row['candidates'][1])
        result = controls.controlled_election(sim, 'wyoming', *row['candidates'], 0, cities=['Cody'])
        self.assertEqual(result['winner_party'], 'Democrat')
        self.assertEqual(result['republican_votes'], 0)
        self.assertEqual(result['election_type'], 'Uncontested')
        random.seed(1)
        contested = controls.controlled_election(sim, 'wyoming', row['primary_pools']['Democrat'][0], row['primary_pools']['Republican'][0], 0, cities=['Cody'])
        self.assertFalse(set(contested) - set(result))

    def test_active_jurisdiction_eligibility_and_reassignment(self):
        sim = importlib.import_module('Wyoming_Simulator')
        row = self.primary_row()
        source = {'politicians': {
            'Local': {'name': 'Local', 'party': 'Democrat', 'home_city': 'Cody', 'home_state': sim.CITY_TO_STATE['Cody'], 'quality': 75},
            'Outside': {'name': 'Outside', 'party': 'Democrat', 'home_city': 'Laramie', 'home_state': sim.CITY_TO_STATE['Laramie']},
            'Dead': {'name': 'Dead', 'party': 'Democrat', 'home_city': 'Cody', 'death_year': 2024},
            'Retired': {'name': 'Retired', 'party': 'Democrat', 'home_city': 'Cody', 'retired': True}}}
        second = self.primary_row()
        second['seatId'] = 'Governor | '+sim.CITY_TO_STATE['Cody']
        second['office'] = 'Governor'
        primaries.eligible_people(sim, [row, second], source)
        self.assertEqual([p['name'] for p in row['eligible']['Democrat']], ['Local'])
        campaign = {second['seatId']: {'Democrat': {'primary_candidates': [source['politicians']['Local']]}}}
        updated = primaries.reassign(sim, [row, second], campaign, row['seatId'], 'Democrat', 'Local')
        self.assertEqual(updated[second['seatId']]['Democrat']['primary_candidates'], [])
        self.assertIn('Local', [c['name'] for c in updated[row['seatId']]['Democrat']['primary_candidates']])
        with self.assertRaises(ValueError):
            primaries.reassign(sim, [row], {}, row['seatId'], 'Democrat', 'Dead')

    def test_contested_primary_counts_votes_and_does_not_replay_poll_rng(self):
        sim = importlib.import_module('Wyoming_Simulator')
        row = self.primary_row()
        campaign = {'Democrat': {'primary_candidates': row['primary_pools']['Democrat']}}
        state = random.getstate()
        view, _ = primaries.preview(sim, row, campaign)
        self.assertEqual(len(view['Democrat']['poll_sources']), 3)
        primaries.resolve(sim, [row], {row['seatId']: campaign})
        result = row['primary_results']['Democrat']
        self.assertGreater(result['total_votes'], 0)
        self.assertEqual(sum(c['votes'] for c in result['candidates']), result['total_votes'])
        self.assertEqual(random.getstate(), state)
        self.assertEqual(len(result['candidates']), 3)

    def test_fundraising_is_bounded_symmetric_and_diminishing(self):
        self.assertEqual(controls.fundraising_advantage(0, 0), 0)
        self.assertEqual(controls.fundraising_advantage(1000000, 1000000), 0)
        self.assertAlmostEqual(controls.fundraising_advantage(1000000000, 0), .03)
        self.assertAlmostEqual(controls.fundraising_advantage(0, 1000000000), -.03)
        self.assertLess(controls.fundraising_advantage(2000000, 0), 2*controls.fundraising_advantage(1000000, 0))
        for amount in (-1, float('inf'), 1000000001):
            with self.assertRaises(ValueError):
                controls.validate_fundraising(amount)

    def test_fundraising_changes_votes_not_registration(self):
        sim = importlib.import_module('Kansas_Simulator')
        registration.install(sim, 'kansas')
        before = copy.deepcopy(sim.CITY_DATA)
        candidates = [{'name': 'Campaign D', 'party': 'Democrat', 'quality': 50}, {'name': 'Campaign R', 'party': 'Republican', 'quality': 50}]
        random.seed(42)
        neutral = controls.controlled_election(sim, 'kansas', *candidates, 0, cities=['Wichita'])
        random.seed(42)
        funded = controls.controlled_election(sim, 'kansas', *candidates, 0, cities=['Wichita'], scandals={'Democrat': {'fundraising': 1000000000}})
        self.assertGreater(funded['democratic_votes'], neutral['democratic_votes'])
        self.assertEqual(funded['democratic_votes']+funded['republican_votes'], neutral['democratic_votes']+neutral['republican_votes'])
        self.assertEqual(sim.CITY_DATA, before)

    def test_name_pool_exhaustion_adds_middle_names_not_numbers(self):
        pools = cultural_names.POOLS['Acadian']
        occupied = {f'{first} {last}': {} for first in pools[0]+pools[1] for last in pools[2]}
        sim = types.SimpleNamespace(history={'politicians': occupied}, CULTURAL_NAME_POOLS={})
        random.seed(12)
        name, _ = cultural_names.generate_name(sim, 'Acadian')
        self.assertFalse(any(char.isdigit() for char in name))
        self.assertNotIn(name, occupied)
        self.assertGreaterEqual(len(name.split()), 3)

    def test_all_white_world_rules_and_north_dakota_reservations(self):
        for world in ('norcal', 'kansas', 'wyoming', 'colorado', 'indiana', 'pennsylvania', 'west-virginia'):
            for city in demographics.REFERENCES[world]:
                self.assertEqual(demographics.profile(world, 'Example Person', city)['race'], 'White')
        for city in demographics.REFERENCES['north-dakota']:
            expected = 'Native American' if city in ('Rolla', 'Fort Yates') else 'White'
            self.assertEqual(demographics.profile('north-dakota', 'Example Person', city)['race'], expected)
        self.assertEqual(demographics.REFERENCES['north-dakota']['Rolla']['culture'], 'Ojibwe')
        self.assertEqual(demographics.REFERENCES['north-dakota']['Fort Yates']['culture'], 'Lakota')

    def test_selected_world_groups(self):
        for world, allowed in [('south-carolina', {'White', 'Black'}), ('tennessee', {'White', 'Black'}), ('louisiana', {'White', 'Black'}),
                               ('florida', {'White', 'Black', 'Hispanic'}), ('texas', {'White', 'Hispanic'}), ('central-california', {'White', 'Hispanic'}),
                               ('arizona', {'White', 'Navajo', 'Hispanic'})]:
            for reference in demographics.REFERENCES[world].values():
                self.assertTrue({c['group'] for c in reference['categories']}.issubset(allowed))
                self.assertAlmostEqual(sum(c['share'] for c in reference['categories']), 1)

    def test_new_jersey_diversity_and_regional_patterns(self):
        refs = demographics.REFERENCES
        def group_share(world, city, group):
            return sum(c['share'] for c in refs[world][city]['categories'] if c['group']==group)
        self.assertGreater(len({c['group'] for c in refs['new-jersey']['Newark']['categories']}), 3)
        self.assertGreater(group_share('new-jersey', 'Hoboken', 'White'), group_share('new-jersey', 'Newark', 'White'))
        self.assertGreater(group_share('arizona', 'Tuba City', 'Navajo'), group_share('arizona', 'Nogales', 'Navajo'))
        self.assertGreater(group_share('arizona', 'Nogales', 'Hispanic'), group_share('arizona', 'Tuba City', 'Hispanic'))
        self.assertIn('Inuit', {c['group'] for c in refs['alaska']['Nome']['categories']})
        self.assertIn('Yup’ik', {c['group'] for c in refs['alaska']['Bethel']['categories']})

    def test_wyoming_rectangle_preserves_every_original_zone(self):
        spec = importlib.util.spec_from_file_location('wy_display', ROOT/'scripts/build-wyoming-display.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        source = json.loads((ROOT/'scripts/data/wyoming-zones.json').read_text())
        owners = module.rectangularize(source)
        self.assertEqual(len(owners), 80*64)
        self.assertEqual(len(set(owners.values())), 31)
        for city, cells in source['cities'].items():
            for x, y in cells:
                self.assertEqual(owners[x, y], city)

    def test_wyoming_registration_uses_official_counts_not_generic_shares(self):
        sim = importlib.import_module('Wyoming_Simulator')
        data, model = registration.city_estimates(sim, 'wyoming')
        self.assertEqual(model['sources'][0]['Democrat'], 31672)
        self.assertEqual(model['sources'][0]['Republican'], 218999)
        self.assertEqual(model['sources'][0]['Other'], 30548)
        total = sum(c['registered_voters'] for cities in data.values() for c in cities.values())
        rep = sum(c['registered_republicans'] for cities in data.values() for c in cities.values())
        self.assertAlmostEqual(rep/total, 218999/281219, delta=.001)


if __name__ == '__main__':
    unittest.main()