"""Demographic balance check for data.py (Pescopagano, ISTAT 076058).

population(y+1) = population(y) + births - deaths + arrivals - departures

where population(y) is the population at 1 January of y and the flows are those of the calendar year y.
The only exceptions are the years in which ISTAT applies a statistical adjustment from the permanent census
(data.ADJUSTMENT). The general census of 2011 and the first permanent census of 2018 are not exceptions: the
ISTAT intercensal reconstruction (2002-2018) already puts their correction inside the flows.

Run: python3 docs/studi/kalman/test_balance.py   (numpy and scipy are not needed)
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D

POP = {y: sum(m) + sum(f) for y, (m, f) in D.PYR.items()}
CENSUS_YEARS = sorted(y for y, a in D.ADJUSTMENT.items() if a)


def residual(y):
    a, d = D.MOVES[y]
    return POP[y + 1] - (POP[y] + D.BIRTHS[y] - D.DEATHS[y] + a - d)


class BalanceTest(unittest.TestCase):
    def test_every_year_has_its_flows(self):
        self.assertEqual(sorted(D.BIRTHS), list(range(2002, 2026)))
        self.assertEqual(sorted(D.DEATHS), sorted(D.BIRTHS))
        self.assertEqual(sorted(D.MOVES), sorted(D.BIRTHS))
        self.assertEqual(sorted(POP), list(range(2002, 2027)))

    def test_balance_closes_except_census_years(self):
        wrong = {y: residual(y) for y in D.MOVES if y not in CENSUS_YEARS and residual(y) != 0}
        self.assertEqual(wrong, {}, 'years where population does not follow the flows')

    def test_census_years_are_exactly_the_istat_adjustments(self):
        gaps = {y: residual(y) for y in D.MOVES if residual(y) != 0}
        print('census-year exceptions (year: gap in people):', gaps)
        self.assertEqual(gaps, {y: D.ADJUSTMENT[y] for y in CENSUS_YEARS})

    def test_2011_and_2018_close(self):
        self.assertEqual([residual(2011), residual(2018)], [0, 0])

    def test_foreign_and_households(self):
        self.assertEqual(sorted(D.FOREIGN), list(range(2002, 2027)))
        for y, n in D.FOREIGN.items():
            self.assertTrue(0 <= n <= POP[y], y)
        self.assertEqual(sorted(D.HOUSEHOLDS_31DEC), list(range(2018, 2026)))
        for y, n in D.HOUSEHOLDS_31DEC.items():
            self.assertTrue(0 < n < POP[y + 1], y)


if __name__ == '__main__':
    unittest.main()
