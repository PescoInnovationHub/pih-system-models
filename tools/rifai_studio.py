"""Riesegue tutti i conti dello studio e scrive quello che stampano in studio/risultati/.

Uso:  python3 tools/rifai_studio.py      (circa 4 minuti su un portatile; numpy e scipy)

Ogni script gira nella sua cartella, studio/kalman, senza rete. Il caso ha sempre un seme
fisso dentro gli script (1 per il filtro, 6935 per la simulazione per abitanti), quindi due
esecuzioni danno gli stessi numeri. Dopo, tests/test_studio.py confronta i numeri con quelli
attesi. Dall'output si toglie solo la durata in secondi, che cambia da un computer all'altro.
"""
import os
import re
import subprocess
import sys
import time

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
KALMAN = os.path.join(ROOT, 'studio', 'kalman')
OUT = os.path.join(ROOT, 'studio', 'risultati')

# nome del risultato, comando, che cosa calcola
RUNS = [
    ('test_balance', ['test_balance.py'], 'il bilancio demografico ISTAT torna ogni anno'),
    ('test_agents', ['test_agents.py'], 'prove della simulazione per abitanti'),
    ('model', ['model.py'], 'model.py contro le serie del sito che partivano da 1.597'),
    ('migration_by_age', ['migration_by_age.py'], 'chi cambia residenza, eta per eta'),
    ('final', ['final.py'], 'filtro di Kalman: stime di oggi e futuro senza interventi'),
    ('ekf_backtest', ['ekf.py', '.95', '.3', '1', '1'], 'prova del filtro sul passato, 23 casi'),
    ('corner_backtest', ['corner_backtest.py'], 'prova sul passato della fascia del sito'),
    ('agents', ['agents.py'], 'contare per eta contro simulare ogni abitante'),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    env = dict(os.environ, PYTHONHASHSEED='0')
    worst = 0
    for name, cmd, what in RUNS:
        t0 = time.time()
        res = subprocess.run([sys.executable] + cmd, cwd=KALMAN, capture_output=True, text=True, env=env)
        took = time.time() - t0
        text = res.stdout + res.stderr
        text = re.sub(r'total \d+ s', 'total N s', text)          # agents.py
        text = re.sub(r'Ran (\d+) tests? in [\d.]+s', r'Ran \1 tests', text)   # unittest
        with open(os.path.join(OUT, name + '.txt'), 'w', encoding='utf-8') as fh:
            fh.write(text)
        code = res.returncode
        note = ''
        if name == 'agents' and code == 1 and 'runs per case' in text:
            # agents.py si da' 60 secondi: oltre, esce con 1 anche se ha stampato tutto.
            note = ' (piu\' di 60 s: i numeri ci sono, li controlla tests/test_studio.py)'
            code = 0
        worst = max(worst, code)
        print('%-17s %5.0f s  uscita %d  %s%s' % (name, took, res.returncode, what, note), flush=True)
    for junk in ('final.npz',):
        p = os.path.join(KALMAN, junk)
        if os.path.exists(p):
            os.remove(p)
    print('risultati in studio/risultati/; ora: python3 -m unittest tests/test_studio.py')
    return worst


if __name__ == '__main__':
    sys.exit(main())
