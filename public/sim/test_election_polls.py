import copy
import gzip
import json
from pathlib import Path
import random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parent))
import NorthDakota_Simulator as sim
import election_controls as controls
from polling import sample_poll


class PollTests(unittest.TestCase):
    def row(self):
        return {'seatId': 'Representative | Trenton', 'seat': 'Trenton', 'office': 'Representative',
                'cities': ['Trenton'], 'incumbent': None, 'poll_seed': 12345,
                'candidates': [{'name': 'Poll Democrat', 'party': 'Democrat', 'quality': 50},
                               {'name': 'Poll Republican', 'party': 'Republican', 'quality': 50}],
                'rng': random.getstate(), 'result': {'democratic_percent': 100, 'republican_percent': 0}}

    def test_pre_election_poll_has_sampling_error_not_exact_results(self):
        row = self.row()
        poll = controls.forecast(sim, 'north-dakota', [row], 0, {})[0]
        self.assertNotIn('democratic_percent', poll)
        self.assertNotIn('total_votes', poll)
        self.assertGreater(poll['poll']['margin_of_error'], 0)
        self.assertNotEqual(poll['poll']['democratic_percent'], 100)
        self.assertEqual(poll['poll']['confidence_level'], 95)

    def test_poll_does_not_use_election_day_result_or_rng(self):
        row = self.row()
        first = controls.forecast(sim, 'north-dakota', [row], 0, {})
        row['result'] = {'democratic_percent': 0, 'republican_percent': 100}
        row['rng'] = random.Random(999).getstate()
        self.assertEqual(first, controls.forecast(sim, 'north-dakota', [row], 0, {}))

    def test_polling_preserves_election_rng_and_candidates(self):
        row = self.row()
        before = copy.deepcopy(row)
        state = random.getstate()
        controls.forecast(sim, 'north-dakota', [row], 0, {})
        self.assertEqual(random.getstate(), state)
        self.assertEqual(row, before)

    def test_survey_error_and_undecided_support(self):
        poll = sample_poll(.5, 600, 44)
        self.assertEqual(poll['margin_of_error'], 4.0)
        self.assertAlmostEqual(poll['democratic_percent'] + poll['republican_percent'] + poll['undecided_percent'], 100)
        self.assertGreater(poll['undecided_percent'], 0)
        self.assertGreater(sample_poll(.5, 100, 44)['margin_of_error'], poll['margin_of_error'])

    def test_three_independent_simulated_poll_sources_per_race(self):
        poll = controls.forecast(sim, 'north-dakota', [self.row()], 0, {})[0]
        self.assertEqual(len(poll['poll_sources']), 3)
        self.assertEqual(len({p['source'] for p in poll['poll_sources']}), 3)
        self.assertTrue(all(p['simulated'] for p in poll['poll_sources']))
        for source in poll['poll_sources']:
            self.assertGreater(source['undecided_percent'], 0)
            self.assertAlmostEqual(source['democratic_percent']+source['republican_percent']+source['undecided_percent'], 100)
        self.assertGreater(len({(p['democratic_percent'], p['undecided_percent']) for p in poll['poll_sources']}), 1)

    def test_environment_and_scandals_change_poll_not_just_labels(self):
        row = self.row()
        neutral = controls.forecast(sim, 'north-dakota', [row], 0, {})[0]['poll']['democratic_percent']
        dem_environment = controls.forecast(sim, 'north-dakota', [row], 30, {})[0]['poll']['democratic_percent']
        scandal = controls.forecast(sim, 'north-dakota', [row], 0, {row['seatId']: {'Democrat': {'severity': 100}}})[0]['poll']['democratic_percent']
        self.assertGreater(dem_environment, neutral)
        self.assertLess(scandal, neutral)

    def test_trenton_north_dakota_is_conservative_in_engine_and_assets(self):
        self.assertGreater(sim.CITY_PVI_REFERENCE['Trenton'], 50)
        self.assertGreater(sim.CITY_DATA['Bakken']['Trenton']['election_republicans'], sim.CITY_DATA['Bakken']['Trenton']['election_democrats'])
        root = Path(__file__).resolve().parents[1] / 'data' / 'north-dakota'
        cities = json.loads(gzip.decompress((root/'cities.json.gz').read_bytes()))
        seed = json.loads(gzip.decompress((root/'seed.json.gz').read_bytes()))
        self.assertLess(cities['Trenton']['pvi'], 50)  # Display PVI is Democratic share.
        self.assertGreater(seed['city_pvi']['Trenton'], 50)  # Raw simulator PVI is Republican share.
        self.assertEqual(seed['city_registration']['Bakken']['Trenton']['population'], 383)


if __name__ == '__main__':
    unittest.main()