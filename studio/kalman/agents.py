"""Person-by-person simulation of Pescopagano, an independent check of model.py and of the filter (issue #1163).

Each simulated resident has an age in years, a sex and, possibly, a partner. Nobody is a real person: the
starting residents are drawn from the ISTAT pyramid of data.py (counts by 5-year band and sex, nothing else).
Demography only: no money, no businesses as agents. B, the number of active businesses, enters only as the
number in the couple-formation rate of model.couples, updated with the same equation as model.step.

One year, with the rates of model.py (the order of model.step):
  1. couples: each fertile couple (woman 15-49) ends with probability DELTA; new couples form among single
     people of 15-49, Poisson with mean ALPHA*rho*2*sm*sf/(sm+sf), as in model.couples;
  2. births: each woman of 15-49 in a couple has a child with probability ASFR*KFERT*a (48.7% girls). Same
     expected total as model.flows, where every fertile woman counts with the couple share C/ff;
  3. deaths: probability QX*q by band;
  4. moves: net departures d (+4 when the children 0-14 are fewer than SCH), split into gross flows. Arrivals
     are Poisson with the mean of the registry arrivals of the 10 years before the start (data.MOVES), departures
     Poisson with mean d + arrivals. Who leaves is drawn with weight MIGW by band; a partner leaves too and
     counts in the departures. Who arrives is single, with age from MIGW and sex from model.FS;
  5. everybody is one year older; the newborns enter at age 0.
Rates and their uncertainty come from the filter (ekf.py) at the start year: couples C, net departures d,
fertility a, mortality q and the departure trend t. In the main variant each run draws them from the filter
estimate and lets them drift each year as ekf.forecast does; in the «fixed» variant they stay at the estimate.

numpy and scipy only (scipy through ekf.fit). Not imported by the site. Run: python3 agents.py  (about 40 s)
It prints every number of docs/studi/due-modelli-a-confronto.md."""
import sys
import time

import numpy as np

import ekf as E
from data import PYR, MOVES, BIRTHS
# the theoretical curve until #1187: the measured one has negative shares (returns), which cannot be a probability
from model import (ASFR, QX, MIGW_THEORY as MIGW, FS, ALPHA, DELTA, KFERT, SCH, iC, iD, iA, iQ)

E.PHI, E.PR[4], E.PR[0], E.ST0 = .95, .3, 1., 1.   # the settings of final.py
iT = E.iT
RUNS = 200
SEED = 6935
FEMALE_BIRTHS = .487
TOP_AGE = 95   # 85+ is drawn uniformly in 85-94


def band(age):
    return np.minimum(age // 5, 17)


def gross_arrivals(start):
    """mean registry arrivals per year in the 10 years before start (only data known at start)"""
    ys = [y for y in range(start - 10, start) if y in MOVES]
    return float(np.mean([MOVES[y][0] for y in ys]))


class Town:
    """the residents of one run; arrays indexed by person, a dead or departed person stays with here=False"""

    def __init__(self, men, women, couples, rng, cap=4000):
        self.rng = rng
        self.age = np.zeros(cap, int)
        self.fem = np.zeros(cap, bool)
        self.partner = np.full(cap, -1)
        self.here = np.zeros(cap, bool)
        self.n = 0
        for b in range(18):
            hi = 5 * b + 5 if b < 17 else TOP_AGE
            for count, female in ((men[b], False), (women[b], True)):
                self.add(rng.integers(5 * b, hi, int(count)), np.full(int(count), female))
        w = np.flatnonzero(self.fertile() & self.fem[:self.n])
        m = np.flatnonzero(self.fertile() & ~self.fem[:self.n])
        k = int(min(round(couples), len(w), len(m)))
        self.pair(rng.choice(w, k, replace=False), rng.choice(m, k, replace=False))

    def add(self, ages, female):
        k = len(ages)
        if self.n + k > len(self.age):
            grow = max(k, len(self.age))
            self.age = np.r_[self.age, np.zeros(grow, int)]
            self.fem = np.r_[self.fem, np.zeros(grow, bool)]
            self.partner = np.r_[self.partner, np.full(grow, -1)]
            self.here = np.r_[self.here, np.zeros(grow, bool)]
        s = slice(self.n, self.n + k)
        self.age[s], self.fem[s], self.partner[s], self.here[s] = ages, female, -1, True
        self.n += k

    def pair(self, a, b):
        self.partner[a], self.partner[b] = b, a

    def remove(self, idx):
        self.here[idx] = False
        p = self.partner[idx]
        p = p[p >= 0]
        self.partner[p] = -1
        self.partner[idx] = -1

    def fertile(self):
        a = self.age[:self.n]
        return self.here[:self.n] & (a >= 15) & (a <= 49)

    def counts(self):
        """(men, women) by band, the state of model.py"""
        h = np.flatnonzero(self.here[:self.n]); b = band(self.age[h]); f = self.fem[h]
        return np.bincount(b[~f], minlength=18).astype(float), np.bincount(b[f], minlength=18).astype(float)

    def fertile_couples(self):
        fw = np.flatnonzero(self.fertile() & self.fem[:self.n])
        return fw[self.partner[fw] >= 0]

    def step(self, B, d, a, q, arrivals):
        """one calendar year; returns (births, deaths, departures, arrivals)"""
        rng = self.rng
        m0, f0 = self.counts(); pop = m0 + f0
        # 1. couples (model.couples)
        fc = self.fertile_couples()
        end = fc[rng.random(len(fc)) < DELTA]
        self.partner[self.partner[end]] = -1; self.partner[end] = -1
        fert = self.fertile()
        sw = np.flatnonzero(fert & self.fem[:self.n] & (self.partner[:self.n] < 0))
        sm = np.flatnonzero(fert & ~self.fem[:self.n] & (self.partner[:self.n] < 0))
        rho = np.clip(.42 + .0015 * (B * .25 - 22.5), .15, .95)
        mean_new = ALPHA * rho * 2 * len(sm) * len(sw) / max(1, len(sm) + len(sw))
        k = min(rng.poisson(mean_new), len(sm), len(sw))
        self.pair(rng.choice(sw, k, replace=False), rng.choice(sm, k, replace=False))
        # 2. births
        mothers = self.fertile_couples()
        nb = int((rng.random(len(mothers)) < np.minimum(1, ASFR[band(self.age[mothers])] * KFERT * a)).sum())
        # 3. deaths
        h = np.flatnonzero(self.here[:self.n])
        dead = h[rng.random(len(h)) < np.minimum(.9, QX[band(self.age[h])] * q)]
        self.remove(dead)
        # 4. moves
        o = d + (4. if pop[:3].sum() < SCH else 0.)
        arr = max(arrivals, -o)
        n_out = rng.poisson(o + arr)
        h = np.flatnonzero(self.here[:self.n]); bh = band(self.age[h])
        w = MIGW[bh] / np.maximum(1, np.bincount(bh, minlength=18))[bh]
        keys = np.where(w > 0, rng.random(len(h)) ** (1 / np.maximum(w, 1e-12)), -1)
        gone = []
        for i in h[np.argsort(-keys)]:
            if len(gone) >= n_out:
                break
            if not self.here[i]:
                continue
            p = self.partner[i]
            for j in ((i, p) if p >= 0 else (i,)):
                self.here[j] = False; gone.append(j)
        gone = np.array(gone, int); self.here[gone] = True; self.remove(gone)
        n_in = rng.poisson(arr)
        bi = rng.choice(18, n_in, p=MIGW)
        ages = 5 * bi + rng.integers(0, 5, n_in)
        self.add(ages, rng.random(n_in) < FS[bi])
        # 5. one year older, then the newborns
        self.age[:self.n] += 1
        self.add(np.zeros(nb, int), rng.random(nb) < FEMALE_BIRTHS)
        return nb, len(dead), len(gone), n_in

    def size(self):
        return int(self.here[:self.n].sum())


def simulate(start, x, P, B, q, years, runs=RUNS, seed=SEED, drift=True):
    """population at 1 January of start..start+years for each run, plus fertile couples and births per year"""
    rng = np.random.default_rng(seed)
    idx = [iC, iD, iA, iQ, iT]
    mean, cov = x[idx], P[np.ix_(idx, idx)]
    L = np.linalg.cholesky(cov + 1e-9 * np.eye(5))
    sd, sa, sq, _, st = q
    m, f = (np.array(v, float) for v in PYR[start])
    arrivals = gross_arrivals(start)
    pop = np.zeros((runs, years + 1)); cpl = np.zeros((runs, years + 1)); births = np.zeros((runs, years))
    for r in range(runs):
        C, d, a, qq, t = mean + (L @ rng.standard_normal(5) if drift else 0)
        a, qq = max(.2, a), max(.4, qq)
        town = Town(m, f, max(0., C), rng)
        b, cust = B, (m.sum() + f.sum()) / B
        pop[r, 0] = town.size(); cpl[r, 0] = len(town.fertile_couples())
        for k in range(years):
            mm, ff = town.counts(); tot = (mm + ff).sum(); work = (mm + ff)[3:13].sum()
            births[r, k] = town.step(b, max(-50., d), a, qq, arrivals)[0]
            via = min(tot / cust, work / 2.5)
            b = float(np.clip(b - (max(0, b - via) * .30 + b * .02), 0, via * 1.15))
            d, t = d + t, E.PHI * t
            if drift:
                d += rng.normal(0, sd); t += rng.normal(0, st)
                a = max(.2, a + rng.normal(0, sa)); qq = max(.4, qq + rng.normal(0, sq))
            pop[r, k + 1] = town.size(); cpl[r, k + 1] = len(town.fertile_couples())
    return pop, cpl, births


def band80(v):
    lo, med, hi = np.percentile(v, [10, 50, 90])
    return '%d (%d-%d)' % (round(med), round(lo), round(hi))


def compare(start, targets, n_filter):
    q = E.fit(start); x, P, B, _ = E.filt(q, y1=start)
    n = max(targets) - start
    mc = E.forecast(x, P, B, q, n, N=n_filter)
    counts = E.runt(x, n, B)
    ag, cpl, births = simulate(start, x, P, B, q, n)
    fx, cplf, _ = simulate(start, x, P, B, q, n, drift=False)
    print('\nstart %d: filter d %.1f a %.2f q %.2f couples %.0f, gross arrivals %.1f/yr' %
          (start, x[iD], x[iA], x[iQ], x[iC], gross_arrivals(start)))
    print('year  real  filter median (80%)   agents median (80%)   | fixed rates: counts  agents median (80%)')
    for y in targets:
        k = y - start
        real = '%5d' % E.real(y) if y in PYR else '    -'
        print('%d %s  %-22s %-22s | %6d  %s' % (y, real, band80(mc[:, k]), band80(ag[:, k]), round(counts[k]), band80(fx[:, k])))
    last = min(max(targets), 2026)
    s, b, cust, cb = np.array(x, float), B, x[:36].sum() / B, 0.
    for _ in range(start, last):
        cb += E.flows(s, b)[0]; s, b = E.adv(s, b, None, cust)
    real = sum(BIRTHS[y] for y in range(start, last)) if last - 1 in BIRTHS else None
    if last > start:
        print('births %d-%d: counts (fixed rates) %.0f, agents median %.0f%s' % (
            start, last - 1, cb, np.median(births[:, :last - start].sum(1)), ', real %d' % real if real else ''))
    return x, B, ag, cpl, births, cplf


def couples_check(x, B, cpl, cplf, births, start, years):
    """fertile couples and births: the aggregate model (fixed rates) against the simulated residents"""
    s, b, cust = np.array(x, float), B, x[:36].sum() / B
    print('fertile couples and births per year: counts model (fixed rates) vs agents (median; mean births)')
    for k in range(years):
        if k in (0, 1, 5, 10, 20, years - 1):
            e = E.flows(s, b); ff = s[18:36][3:10].sum()
            print('  %d couples %4.0f vs %4.0f (fixed rates %4.0f), share of women 15-49 in a couple %.2f vs %.2f, births %4.1f vs %4.1f' %
                  (start + k, s[iC], np.median(cpl[:, k]), np.median(cplf[:, k]), s[iC] / ff, np.median(cpl[:, k]) / ff, e[0], births[:, k].mean()))
        s, b = E.adv(s, b, None, cust)


if __name__ == '__main__':
    t0 = time.time()
    x, B, ag, cpl, births, cplf = compare(2026, (2031, 2036, 2046, 2052), 4000)
    couples_check(x, B, cpl, cplf, births, 2026, 26)
    compare(2010, (2015, 2020, 2026), 1000)
    compare(2015, (2020, 2026), 1000)
    took = time.time() - t0
    print('\nruns per case %d, seed %d, total %.0f s' % (RUNS, SEED, took))
    sys.exit(0 if took < 60 else 1)
