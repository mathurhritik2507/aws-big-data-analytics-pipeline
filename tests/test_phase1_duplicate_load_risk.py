"""Characterize duplicate-load risk in the offline Phase 1 SQL analogue.

This is not an idempotent loader or a Hive integration test.
"""
import unittest

from test_phase1_row_order_invariance import ROWS, aggregate


class DuplicateLoadRiskTests(unittest.TestCase):
    def test_repeated_batch_doubles_delay_totals(self):
        airports, carriers, total = aggregate(ROWS)
        repeated_airports, repeated_carriers, repeated_total = aggregate(ROWS + ROWS)
        self.assertEqual(total, 26.0)
        self.assertEqual(repeated_total, 52.0)
        self.assertEqual(repeated_airports, {k: 2 * v for k, v in airports.items()})
        self.assertEqual(repeated_carriers, {k: 2 * v for k, v in carriers.items()})
        self.assertEqual(sum(repeated_airports.values()), repeated_total)
        self.assertEqual(sum(repeated_carriers.values()), repeated_total)

    def test_repeated_excluded_rows_do_not_change_totals(self):
        excluded = [row for row in ROWS if row[-2] or row[-1]]
        self.assertEqual(len(excluded), 2)
        self.assertEqual(aggregate(ROWS + excluded), aggregate(ROWS))


if __name__ == "__main__":
    unittest.main()
