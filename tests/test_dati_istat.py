"""Ogni numero ISTAT dei modelli e' uguale a quello dei file ufficiali ISTAT in dati/istat/.

Controlla studio/kalman/data.py (piramidi, nati, morti, iscritti e cancellati, aggiustamenti) e
borgo/sim_model.js (piramide di partenza, serie storica). Solo libreria standard.
Uso: python3 -m unittest tests/test_dati_istat.py
"""
import csv
import hashlib
import os
import re
import sys
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ISTAT = os.path.join(ROOT, 'dati', 'istat')
sys.path.insert(0, os.path.join(ROOT, 'studio', 'kalman'))
import data as D  # noqa: E402


def read(path, mode='r'):
    with open(path, mode, **({} if 'b' in mode else {'encoding': 'utf-8'})) as fh:
        return fh.read()


def rows(name, skip):
    lines = read(os.path.join(ISTAT, name)).splitlines()[skip:]
    return list(csv.reader(lines, delimiter=';'))


def bands(by_age):
    """{eta: n} -> 18 fasce di cinque anni, 85+ sommato"""
    out = [0] * 18
    for age, n in by_age.items():
        out[min(age // 5, 17)] += n
    return out


def posas(year):
    """(uomini, donne) per fascia al 1 gennaio, dalla tabella ISTAT POSAS"""
    head, *body = rows('posas_%d_076058.csv' % year, 1)
    im, iff = head.index('Totale maschi'), head.index('Totale femmine')
    m = {int(r[2]): int(r[im]) for r in body if r[2] != '999'}
    f = {int(r[2]): int(r[iff]) for r in body if r[2] != '999'}
    return bands(m), bands(f)


def ricostruzione():
    """{anno: (uomini, donne)} al 1 gennaio 2002-2019, tutte le cittadinanze"""
    lines = rows('ricostruzione_eta_2002_2019_076058.csv', 0)
    years = None
    block = {}
    section = None
    for r in lines:
        if r and r[0].startswith('Cittadinanza italiana'):
            break                                  # dopo il primo blocco: solo italiani, poi stranieri
        if r[:1] == ['Età/Anno']:
            years = [int(y) for y in r[1:]]
        elif r[:1] == ['Età']:
            section = r[1]
        elif r and section in ('Maschi', 'Femmine') and (r[0].isdigit() or r[0].startswith('100')):
            age = 100 if r[0].startswith('100') else int(r[0])
            for y, n in zip(years, r[1:]):
                block.setdefault((section, y), {})[age] = int(n)
    return {y: (bands(block[('Maschi', y)]), bands(block[('Femmine', y)])) for y in years}


def rbd():
    """{anno: (inizio, nati, morti, iscritti, cancellati, fine)} 2001-2018, tutte le cittadinanze"""
    head, *body = rows('rbd_2001_2018_076058.csv', 0)
    out = {}
    for r in body:
        if r[1] == 'Maschi e femmine' and r[11] == 'Tutte':
            v = [int(x) for x in r[2:11]]
            out[int(r[0])] = (v[0], v[1], v[2], v[3] + v[5], v[4] + v[6], v[8])
    return out


def p2(year):
    """(inizio, nati, morti, iscritti, cancellati, aggiustamento, fine) dell'anno, bilancio ISTAT P2"""
    head, row = rows('p2_%d_076058.csv' % year, 1)
    g = lambda name: int(row[head.index(name + ' - Totale')] or 0)
    return (g('Popolazione censita al 1° gennaio'), g('Nati vivi'), g('Morti'),
            g('Immigrati da altro Comune') + g("Immigrati dall'estero"),
            g('Emigrati per altro Comune') + g("Emigrati per l'estero"),
            g('Aggiustamento statistico'), g('Popolazione censita al 31 dicembre'))


def js_array(name):
    src = read(os.path.join(ROOT, 'borgo', 'sim_model.js'))
    m = re.search(r'var %s = \[([^\]]*)\]' % name, src)
    return [float(v) if '.' in v else int(v) for v in re.split(r'[\s,]+', m.group(1).strip()) if v]


class ChecksumsTest(unittest.TestCase):
    def test_every_cut_has_its_checksum(self):
        sums = {}
        for line in read(os.path.join(ISTAT, 'SHA256SUMS')).splitlines():
            if line.startswith('#'):
                continue
            h, kind, name = line.split()
            if kind == 'ritaglio':
                sums[name] = h
        cuts = sorted(n for n in os.listdir(ISTAT) if n.endswith('.csv'))
        self.assertEqual(sorted(sums), cuts)
        for name in cuts:
            with self.subTest(file=name):
                data = read(os.path.join(ISTAT, name), 'rb')
                self.assertEqual(hashlib.sha256(data).hexdigest(), sums[name])


class StudyDataTest(unittest.TestCase):
    """studio/kalman/data.py contro i file ISTAT"""

    def test_pyramids_2019_2026_are_the_istat_ones(self):
        for y in range(2019, 2027):
            with self.subTest(year=y):
                self.assertEqual(tuple(D.PYR[y]), posas(y))

    def test_pyramids_2002_2018_are_the_istat_reconstruction(self):
        ric = ricostruzione()
        for y in range(2002, 2019):
            with self.subTest(year=y):
                self.assertEqual(tuple(D.PYR[y]), ric[y])
        self.assertEqual(ric[2019], posas(2019), 'ricostruzione e POSAS dicono lo stesso per il 2019')

    def test_flows_2002_2018_are_the_istat_reconstruction(self):
        r = rbd()
        for y in range(2002, 2019):
            with self.subTest(year=y):
                _, births, deaths, arrivals, departures, _ = r[y]
                self.assertEqual((D.BIRTHS[y], D.DEATHS[y], D.MOVES[y]), (births, deaths, (arrivals, departures)))

    def test_flows_2019_2025_are_the_istat_balance(self):
        for y in range(2019, 2026):
            with self.subTest(year=y):
                _, births, deaths, arrivals, departures, adj, _ = p2(y)
                self.assertEqual((D.BIRTHS[y], D.DEATHS[y], D.MOVES[y], D.ADJUSTMENT[y]),
                                 (births, deaths, (arrivals, departures), adj))

    def test_1591_residents(self):
        self.assertEqual(p2(2025)[-1], 1591)
        self.assertEqual(sum(sum(s) for s in D.PYR[2026]), 1591)


class SiteModelDataTest(unittest.TestCase):
    """borgo/sim_model.js contro i file ISTAT"""

    def test_starting_pyramid_is_istat_1_january_2026(self):
        self.assertEqual((js_array('MAL0'), js_array('FEM0')), posas(2026))

    def test_measured_migration_curve_is_the_study_one(self):
        src = read(os.path.join(ROOT, 'studio', 'kalman', 'model.py'))
        raw = src.split('MIGW_MEASURED=np.array([', 1)[1].split('])', 1)[0]
        self.assertEqual(js_array('MIGW_MEASURED'), [float(v) for v in raw.split(',')])

    def test_history_series_against_istat(self):
        """REAL_POP (31 dicembre 2001-2025) del sito contro l'ISTAT di oggi.

        Dal 2019 coincide. Prima no: il sito usa ancora la serie pubblicata prima della
        ricostruzione intercensuaria ISTAT. Le differenze sono scritte qui, una per una,
        perche' nessuno le cambi senza accorgersene.
        """
        real = js_array('REAL_POP')
        self.assertEqual(len(real), 25)
        istat = {y: v[-1] for y, v in rbd().items()}
        istat.update({y: p2(y)[-1] for y in range(2019, 2026)})
        diff = {2001 + i: (v, istat[2001 + i]) for i, v in enumerate(real) if v != istat[2001 + i]}
        self.assertEqual(diff, {
            2001: (2147, 2139), 2002: (2155, 2157), 2003: (2140, 2145), 2004: (2122, 2120),
            2005: (2112, 2107), 2006: (2081, 2071), 2007: (2080, 2076), 2008: (2057, 2055),
            2009: (2045, 2044), 2010: (2029, 2031), 2011: (2016, 2018), 2012: (2006, 2017),
            2014: (1957, 1950), 2015: (1910, 1905), 2016: (1881, 1878), 2017: (1851, 1840)})


if __name__ == '__main__':
    unittest.main()
