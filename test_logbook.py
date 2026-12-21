import unittest

from logbook import Entry, mileage, stats


class TestLogbook(unittest.TestCase):
    def test_mileage_between_fills(self):
        entries = [
            Entry("2026-12-21", "fuel", 4000, litres=10, price_per_litre=100),
            Entry("2026-12-28", "fuel", 4350, litres=10, price_per_litre=100),
        ]
        self.assertEqual(mileage(entries), 35.0)  # 350 km / 10 L

    def test_mileage_needs_two_fills(self):
        self.assertIsNone(mileage([Entry("2026-12-21", "fuel", 4000, 10, 100)]))

    def test_stats_totals(self):
        entries = [
            Entry("2026-12-21", "fuel", 4000, litres=10, price_per_litre=100),
            Entry("2026-12-22", "service", 4050, note="Chain lube"),
        ]
        st = stats(entries)
        self.assertEqual(st["total_fuel_cost_inr"], 1000.0)
        self.assertEqual(st["last_odo_km"], 4050)


if __name__ == "__main__":
    unittest.main()
