"""Le tabelle dello studio, agganciate a quello che gli script stampano.

Legge studio/risultati/*.txt, scritti da tools/rifai_studio.py (make studio). Se un numero cambia,
il test dice quale riga. Solo libreria standard. Uso: python3 -m unittest tests/test_studio.py
"""
import os
import unittest

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'studio', 'risultati')


def lines(name):
    with open(os.path.join(OUT, name + '.txt'), encoding='utf-8') as fh:
        return [l.rstrip() for l in fh]


class StudyTablesTest(unittest.TestCase):
    def assertLines(self, name, expected):
        got = lines(name)
        for line in expected:
            with self.subTest(file=name, line=line):
                self.assertIn(line, got)

    def test_filter_today(self):
        """Il filtro di Kalman sulla serie ISTAT 2002-2026: stime di oggi e futuro senza interventi"""
        self.assertLines('final', [
            '2026 pop 1591.0 C 167±13 d 9.6±4.9 a 0.93±0.15 mort 0.98±0.07 trend -0.07±0.70',
            '2031 median 1431 80% 1377-1482 site 1430 site from 1591 1424',
            '2036 median 1263 80% 1153-1370 site 1260 site from 1591 1253',
            '2046 median 915 80% 716-1202 site 914 site from 1591 901',
            '2052 median 715 80% 531-1153 site 695 site from 1591 683',
        ])

    def test_filter_on_the_past(self):
        """23 casi, partenze dal 2008 al 2021, previsioni a 5 e a 10 anni"""
        self.assertLines('ekf_backtest', [
            'h 5 n 14 MAPE EKF 1.7 max 5.3 bias 0.6 | fixed (hindsight) 1.3 max 3.4 bias -0.2',
            'h 10 n 9 MAPE EKF 4.6 max 10.9 bias 4.1 | fixed (hindsight) 1.4 max 3.2 bias 0.4',
            'coverage 80%: 20/23',
        ])

    def test_site_band_on_the_past(self):
        """la fascia semplificata del sito (partenze ±7, fecondita' x0,85 e x1,15): 19 casi su 23"""
        got = '\n'.join(lines('corner_backtest'))
        self.assertIn('d±5 (np.int64(15), 23,', got)
        self.assertIn('d±7 (np.int64(19), 23,', got)
        self.assertIn('d±9 (np.int64(19), 23,', got)
        self.assertIn('fixed 8±7 (np.int64(22), 23,', got)

    def test_two_models_future(self):
        """contare per eta' (filtro) contro simulare ogni abitante, 200 giri, seme 6935"""
        self.assertLines('agents', [
            'start 2026: filter d 9.6 a 0.93 q 0.98 couples 167, gross arrivals 26.1/yr',
            '2031     -  1432 (1378-1483)       1430 (1381-1484)       |   1432  1429 (1402-1454)',
            '2036     -  1263 (1154-1370)       1270 (1149-1365)       |   1265  1254 (1216-1297)',
            '2046     -  916 (716-1203)         912 (598-1173)         |    926  879 (819-948)',
            '2052     -  715 (531-1153)         714 (256-1137)         |    716  662 (597-730)',
            '  2036 couples  120 vs   68 (fixed rates   66), share of women 15-49 in a couple 0.69 vs 0.39, births  4.6 vs  3.2',
            'runs per case 200, seed 6935, total N s',
        ])

    def test_two_models_on_the_past(self):
        """partenze 2010 e 2015, solo con i dati noti allora, contro abitanti e nati veri"""
        self.assertLines('agents', [
            '2015  1950  1954 (1902-2006)       1944 (1877-1990)       |   1955  1951 (1914-1976)',
            '2020  1777  1854 (1732-1963)       1828 (1690-1924)       |   1852  1826 (1782-1875)',
            '2026  1591  1725 (1491-1932)       1678 (1442-1852)       |   1721  1684 (1616-1734)',
            'births 2010-2025: counts (fixed rates) 197, agents median 151, real 161',
            '2020  1777  1817 (1768-1868)       1817 (1768-1864)       |   1817  1808 (1777-1839)',
            '2026  1591  1624 (1505-1758)       1622 (1503-1731)       |   1628  1606 (1549-1646)',
            'births 2015-2025: counts (fixed rates) 119, agents median 96, real 91',
        ])

    def test_who_moves_by_age(self):
        """coorti di cinque anni: si cambia residenza soprattutto a 30-34 anni, e a 50-64 qualcuno torna"""
        self.assertLines('migration_by_age', [
            '| 30-34 | -89 | -71 | -58 / -52 |',
            '| 50-64 | +19 | +32 | +11 / +17 |',
            '| **somma** | -155 | -172 | -44 / -74 |',
        ])
        gaps = [l for l in lines('migration_by_age') if l.startswith('largest gap')]
        self.assertEqual(len(gaps), 2)
        self.assertTrue(all(l.endswith('-> OK') for l in gaps), gaps)

    def test_study_scripts_own_checks(self):
        self.assertIn('OK', lines('test_balance'))
        self.assertIn('OK', lines('test_agents'))
        self.assertLines('model', ['max gap with the site (migCurve=measured) 0',
                                   'max gap with the site (migCurve=theory) 0'])


if __name__ == '__main__':
    unittest.main()
