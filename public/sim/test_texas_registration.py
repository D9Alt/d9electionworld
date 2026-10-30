import importlib.util
import pathlib
import unittest

SOURCE = pathlib.Path(__file__).with_name("Texas_Simulator_Full.py")
spec = importlib.util.spec_from_file_location("texas_test", SOURCE)
sim = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sim)


class TexasRegistrationTests(unittest.TestCase):
    def test_every_city_conserves_population_without_registering_every_resident(self):
        for cities in sim.CITY_DATA.values():
            for city, data in cities.items():
                with self.subTest(city=city):
                    total = sum(data[k] for k in ("registered_democrats", "registered_republicans", "independents"))
                    self.assertEqual(total, data["registered_voters"])
                    self.assertEqual(total + data["not_in_modeled_electorate"], data["population"])
                    self.assertLess(total, data["population"])
                    self.assertTrue(data["registration_is_modeled"])

    def test_neutral_independents_preserve_each_city_target_not_forced_equality(self):
        for cities in sim.CITY_DATA.values():
            for city, data in cities.items():
                with self.subTest(city=city):
                    target = data["registered_voters"] * sim.CITY_PVI_REFERENCE[city] / 100
                    neutral_republicans = data["registered_republicans"] + data["independents"] / 2
                    self.assertLessEqual(abs(neutral_republicans - target), 0.5)

    def test_party_mirrored_preferences_receive_mirrored_buckets(self):
        data = {"population": 1000, "independents": 240}
        left = sim.modeled_city_registration(data, 30)
        right = sim.modeled_city_registration(data, 70)
        self.assertEqual(left["registered_democrats"], right["registered_republicans"])
        self.assertEqual(left["registered_republicans"], right["registered_democrats"])
        self.assertEqual(left["independents"], right["independents"])


if __name__ == "__main__":
    unittest.main()