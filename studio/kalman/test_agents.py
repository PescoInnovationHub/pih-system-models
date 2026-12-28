"""Checks for agents.py (issue #1163): the simulated residents start from the ISTAT pyramid and, on average,
produce the births, deaths and net departures of model.flows in one year.

Run: python3 docs/studi/kalman/test_agents.py   (numpy and scipy, a few seconds)
"""
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agents as A
import model as M
from data import PYR

MEN, WOMEN = (np.array(v, float) for v in PYR[2026])
B0 = 120.


def start_state(d=10., a=1., q=1.):
    return M.x0(MEN, WOMEN, d, a, q)


class TownTest(unittest.TestCase):
    def test_starts_from_the_pyramid(self):
        x = start_state()
        town = A.Town(MEN, WOMEN, x[M.iC], np.random.default_rng(0))
        m, f = town.counts()
        self.assertEqual(town.size(), 1591)
        np.testing.assert_array_equal(m, MEN)
        np.testing.assert_array_equal(f, WOMEN)
        self.assertEqual(len(town.fertile_couples()), round(x[M.iC]))

    def test_same_seed_same_result(self):
        x = start_state()
        P = np.eye(41) * .01
        q = (.5, .03, .03, 1., .2)
        r1 = A.simulate(2026, np.r_[x, 0.], P, B0, q, 5, runs=3, seed=7)[0]
        r2 = A.simulate(2026, np.r_[x, 0.], P, B0, q, 5, runs=3, seed=7)[0]
        np.testing.assert_array_equal(r1, r2)

    def test_one_year_has_the_flows_of_model_py(self):
        x = start_state(d=10., a=.93, q=.98)
        births, deaths, out = M.flows(x, B0)
        rng = np.random.default_rng(1)
        got = []
        for _ in range(400):
            town = A.Town(MEN, WOMEN, x[M.iC], rng)
            nb, nd, no, ni = town.step(B0, 10., .93, .98, A.gross_arrivals(2026))
            got.append((nb, nd, no - ni))
        got = np.mean(got, 0)
        self.assertAlmostEqual(got[0], births, delta=1.)
        self.assertAlmostEqual(got[1], deaths, delta=1.5)
        self.assertAlmostEqual(got[2], out, delta=2.)

    def test_a_couple_stops_being_fertile_at_50(self):
        town = A.Town(np.zeros(18), np.zeros(18), 0, np.random.default_rng(2))
        town.add(np.array([49, 49]), np.array([True, False]))
        town.pair(np.array([0]), np.array([1]))
        self.assertEqual(len(town.fertile_couples()), 1)
        town.age[:town.n] += 1
        self.assertEqual(len(town.fertile_couples()), 0)

    def test_gross_arrivals_use_only_the_past(self):
        self.assertAlmostEqual(A.gross_arrivals(2004), (68 + 66) / 2)


if __name__ == '__main__':
    unittest.main()
