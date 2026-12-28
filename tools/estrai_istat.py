"""Estrae dai file ISTAT originali le sole righe di Pescopagano (codice comune 076058).

Uso:
    python3 tools/estrai_istat.py <cartella con i file .zip scaricati>

I file si scaricano da https://demo.istat.it/data/ (elenco e indirizzi in dati/istat/FONTI.md).
Lo script scrive i ritagli in dati/istat/ e aggiorna dati/istat/SHA256SUMS con l'impronta
dei file originali e dei ritagli. Non serve la rete: lavora sui file gia' scaricati.
Serve solo la libreria standard di Python.
"""
import hashlib
import io
import os
import sys
import zipfile

CODE = '076058'
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'dati', 'istat')

# file originale -> (ritaglio, tipo)
SOURCES = {}
for y in range(2019, 2027):
    SOURCES['POSAS_%d_it_076_Potenza.zip' % y] = ('posas_%d_076058.csv' % y, 'posas')
for y in range(2019, 2026):
    SOURCES['P2_%d_it_076_Potenza.zip' % y] = ('p2_%d_076058.csv' % y, 'p2')
SOURCES['RBD-Dataset.csv.zip'] = ('rbd_2001_2018_076058.csv', 'rbd')
SOURCES['PopolazioneEta-SingolaArea-Comuni.zip'] = ('ricostruzione_eta_2002_2019_076058.csv', 'ric')


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def cut(kind, z):
    if kind == 'ric':
        name = [n for n in z.namelist() if '_%s-' % CODE in n]
        assert len(name) == 1, name
        return z.read(name[0])
    text = z.read(z.namelist()[0]).decode('utf-8-sig')
    lines = text.splitlines()
    if kind == 'rbd':   # una riga di intestazione, poi Anno;Sesso;...;Codice comune;...
        keep = lines[:1] + [l for l in lines[1:] if l.split(';')[12:13] == [CODE]]
    else:               # titolo, intestazione, poi "076058";"Pescopagano";...
        keep = lines[:2] + [l for l in lines[2:] if l.startswith('"%s"' % CODE)]
    assert len(keep) > 2, kind
    return ('\n'.join(keep) + '\n').encode('utf-8')


def main(folder):
    sums = []
    for src, (dst, kind) in sorted(SOURCES.items()):
        raw = open(os.path.join(folder, src), 'rb').read()
        data = cut(kind, zipfile.ZipFile(io.BytesIO(raw)))
        with open(os.path.join(OUT, dst), 'wb') as fh:
            fh.write(data)
        sums.append('%s  originale  %s' % (sha256(raw), src))
        sums.append('%s  ritaglio   %s' % (sha256(data), dst))
        print('%-45s -> %s (%d byte)' % (src, dst, len(data)))
    with open(os.path.join(OUT, 'SHA256SUMS'), 'w') as fh:
        fh.write('# sha256 dei file ISTAT originali e dei ritagli di Pescopagano (076058)\n')
        fh.write('\n'.join(sums) + '\n')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
