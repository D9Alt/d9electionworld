import gzip
import json
from pathlib import Path
import unittest
import Vermont_Simulator as sim
import voting_reference


class VermontTests(unittest.TestCase):
    def test_uploaded_population_and_geography(self):
        self.assertEqual(len(sim.CITY_TO_STATE), 31)
        self.assertEqual(len(sim.CITY_DATA), 6)
        self.assertEqual(sum(r['population'] for cities in sim.CITY_DATA.values() for r in cities.values()), 8906)
        self.assertEqual(sim.SVG_VIEW_W, 56)
        self.assertEqual(sim.SVG_VIEW_H, 80)

    def test_multi_year_local_references_and_original_term_limits(self):
        row = voting_reference.REFERENCES['vermont']['Burlington']
        self.assertEqual(row['years'], [2022, 2024, 2026])
        self.assertEqual(row['scope'], 'municipality')
        self.assertTrue(sim.term_limit_reached({'terms': 2}, 'President'))
        root = Path(__file__).resolve().parents[1]/'data/vermont'
        seed = json.loads(gzip.decompress((root/'seed.json.gz').read_bytes()))
        self.assertEqual(seed['year'], 2026)
        self.assertEqual(seed['city_pvi']['Burlington'], row['republican_share'])