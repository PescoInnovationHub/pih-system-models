"""Il modello dello studio (studio/kalman/model.py, Python) e quello del sito (borgo/sim_model.js) sono lo stesso.

Senza fondatori, dalla piramide ISTAT del 2026 con 8 partenze nette l'anno, le due righe di codice
devono dare gli stessi abitanti anno per anno, con la stessa curva delle partenze per eta'.
Scarto ammesso: una persona (il sito arrotonda ogni anno, Python no). Servono numpy e node.
Uso: python3 -m unittest tests/test_modello_studio.py
"""
import json
import os
import shutil
import subprocess
import sys
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, os.path.join(ROOT, 'studio', 'kalman'))
import model as M  # noqa: E402
from data import PYR  # noqa: E402

YEARS = 26   # 2026-2052


def site(curve):
    js = ("global.window = {}; require(%s); const S = window.PescoSim;"
          "console.log(JSON.stringify(S.project({ migCurve: %s }, false).pop.slice(0, %d)));"
          % (json.dumps(os.path.join(ROOT, 'borgo', 'sim_model.js')), json.dumps(curve), YEARS + 1))
    return json.loads(subprocess.run([shutil.which('node'), '-e', js], capture_output=True, text=True,
                                     check=True).stdout)


def study(weights):
    saved = M.MIGW
    try:
        M.MIGW = weights
        return [round(v) for v in M.run(M.x0(*PYR[2026], d=8.), YEARS)]
    finally:
        M.MIGW = saved


@unittest.skipIf(shutil.which('node') is None, 'serve node')
class SameModelTest(unittest.TestCase):
    def test_theoretical_curve_the_one_of_the_published_figures(self):
        s, p = site('theory'), study(M.MIGW_THEORY)
        self.assertEqual((s[0], s[10], s[26]), (1591, 1277, 771))
        self.assertLessEqual(max(abs(a - b) for a, b in zip(s, p)), 1, (s, p))

    def test_measured_curve(self):
        s, p = site('measured'), study(M.MIGW_MEASURED)
        self.assertLessEqual(max(abs(a - b) for a, b in zip(s, p)), 1, (s, p))

    def test_the_study_filter_uses_the_measured_curve(self):
        """il filtro e la prova sul passato girano con la curva misurata, i numeri del sito con quella teorica"""
        self.assertIs(M.MIGW, M.MIGW_MEASURED)


if __name__ == '__main__':
    unittest.main()
