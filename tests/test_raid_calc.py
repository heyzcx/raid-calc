import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import raid_calc


class ParseSizeTest(unittest.TestCase):
    def test_decimal_and_binary_units(self):
        self.assertEqual(raid_calc.parse_size("4TB"), 4e12)
        self.assertEqual(raid_calc.parse_size("2TiB"), 2 * 1024**4)
        self.assertEqual(raid_calc.parse_size("500GB"), 500e9)
        self.assertEqual(raid_calc.parse_size("1024"), 1024.0)

    def test_invalid(self):
        with self.assertRaises(Exception):
            raid_calc.parse_size("lots")


class CompareTest(unittest.TestCase):
    def test_four_disks(self):
        rows = {r["level"]: r for r in raid_calc.compare(4, 4e12)}
        self.assertEqual(rows["0"]["usable_bytes"], 16e12)
        self.assertEqual(rows["1"]["usable_bytes"], 4e12)
        self.assertEqual(rows["1"]["tolerated"], 3)
        self.assertEqual(rows["5"]["usable_bytes"], 12e12)
        self.assertEqual(rows["6"]["usable_bytes"], 8e12)
        self.assertEqual(rows["6"]["tolerated"], 2)
        self.assertEqual(rows["10"]["usable_bytes"], 8e12)
        self.assertAlmostEqual(rows["5"]["efficiency"], 0.75)

    def test_minimum_disk_counts(self):
        self.assertEqual(set(raid_calc.raid_levels(1)), {"0"})
        self.assertEqual(set(raid_calc.raid_levels(2)), {"0", "1"})
        self.assertNotIn("6", raid_calc.raid_levels(3))
        self.assertNotIn("10", raid_calc.raid_levels(5))  # odd count

    def test_level_filter(self):
        rows = raid_calc.compare(6, 2e12, only={"6"})
        self.assertEqual([r["level"] for r in rows], ["6"])
        self.assertEqual(rows[0]["usable_bytes"], 8e12)


if __name__ == "__main__":
    unittest.main()
