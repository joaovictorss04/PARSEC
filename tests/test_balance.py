import io
import unittest
from datetime import date
from math import exp

from balance import Observation, simulate
from csv_cli import read_rows


def row(unit, day, rain, etp, cad=100):
    return Observation(unit, date(2026, 1, day), rain, etp, cad)


class BalanceTests(unittest.TestCase):
    def test_dry_down_and_threshold(self):
        first, second = simulate([row("A", 1, .49, 10), row("A", 2, .5, 10)])
        self.assertEqual(first.rain, 0)
        self.assertEqual(second.rain, .5)
        self.assertAlmostEqual(second.arm, 100 * exp(-19.5 / 100))
        self.assertGreater(second.deficit, 0)

    def test_recharge_and_conservation(self):
        rows = [row("A", 1, 0, 10), row("A", 2, 8, 5), row("A", 3, 30, 5)]
        results = simulate(rows)
        self.assertLess(results[1].arm, 100)
        self.assertEqual(results[-1].arm, 100)
        self.assertGreater(results[-1].excess, 0)
        for result in results:
            self.assertAlmostEqual(result.rain, result.alt + result.etr + result.excess)

    def test_independent_units_and_sorted_dates(self):
        a, b = simulate([row("B", 1, 0, 0, 40), row("A", 1, 0, 10)])
        self.assertEqual((a.unit, b.unit, b.arm), ("A", "B", 40))

    def test_equal_rain_and_etp_preserves_state(self):
        a, b = simulate([row("A", 1, 0, 10), row("A", 2, 5, 5)])
        self.assertEqual((b.arm, b.neg_ac, b.etr, b.deficit), (a.arm, a.neg_ac, 5, 0))

    def test_gap_and_duplicate_rejected(self):
        for day in (1, 3):
            with self.assertRaisesRegex(ValueError, "duplicada ou lacuna"):
                simulate([row("A", 1, 0, 5), row("A", day, 0, 5)])

    def test_nonfinite_negative_and_nonpositive_cad_rejected(self):
        for invalid in (row("A", 1, float("nan"), 5), row("A", 1, 0, -1), row("A", 1, 0, 5, 0)):
            with self.assertRaises(ValueError):
                simulate([invalid])

    def test_missing_csv_value_is_not_zero(self):
        raw = io.StringIO("unidade,data,chuva_mm,etp_mm,cad_mm\nA,2026-01-01,,5,100\n")
        with self.assertRaisesRegex(ValueError, "Linha 2"):
            read_rows(raw)
