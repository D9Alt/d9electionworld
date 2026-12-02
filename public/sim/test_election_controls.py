import copy
import importlib
import random
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).parent))
import cultural_names
import election_controls as controls
import registration


class ElectionControlTests(unittest.TestCase):
    def test_kansas_ticket_splitting_is_candidate_specific_and_exclusive(self):
        strong = {'quality': 95, 'ideology': {'overall': 60}}
        weak = {'quality': 10, 'ideology': {'overall': 90}}
        self.assertGreater(controls.ticket_split_rate('kansas', strong, weak, 60), controls.ticket_split_rate('kansas', weak, strong, 60))
        self.assertGreater(controls.ticket_split_rate('kansas', strong, weak, 60), 0)
        self.assertEqual(controls.ticket_split_rate('tennessee', strong, weak, 60), 0)

    def test_scandals_flip_votes_without_changing_registration(self):
        sim = importlib.import_module('Kansas_Simulator')
        registration.install(sim, 'kansas')
        d = {'name': 'Test Democrat', 'party': 'Democrat', 'quality': 50}
        r = {'name': 'Test Republican', 'party': 'Republican', 'quality': 50}
        before = copy.deepcopy(sim.CITY_DATA)
        random.seed(7)
        clean = controls.controlled_election(sim, 'kansas', d, r, 0, cities=['Wichita'])
        random.seed(7)
        scandal = controls.controlled_election(sim, 'kansas', d, r, 0, cities=['Wichita'], scandals={'Democrat': {'severity': 100, 'description': 'Campaign scandal'}})
        self.assertLess(scandal['democratic_votes'], clean['democratic_votes'])
        self.assertGreater(scandal['scandal_crossovers']['Democrat'], 0)
        self.assertEqual(scandal['democratic_votes']+scandal['republican_votes'], clean['democratic_votes']+clean['republican_votes'])
        self.assertEqual(sim.CITY_DATA, before)

    def test_regional_naming_assignments(self):
        for module, world_id, city, culture in [
            ('SouthCarolina_Simulator', 'south-carolina', 'St Helena Island', 'Gullah'),
            ('NorthDakota_Simulator', 'north-dakota', 'Dickinson', 'German'),
            ('NorthDakota_Simulator', 'north-dakota', 'Linton', 'German'),
            ('NorthDakota_Simulator', 'north-dakota', 'Mandan', 'German'),
            ('NorthDakota_Simulator', 'north-dakota', 'Grand Forks', 'Norwegian'),
            ('Alaska_Simulator', 'alaska', 'Utqiagvik', 'Iñupiat'),
            ('Alaska_Simulator', 'alaska', 'Bethel', 'Yup’ik'),
        ]:
            with self.subTest(city=city):
                self.assertEqual(cultural_names.infer_culture(importlib.import_module(module), world_id, city), culture)


if __name__ == '__main__':
    unittest.main()