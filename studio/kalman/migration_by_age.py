"""Net change of residence by age and sex in Pescopagano, 2002-2026, from the ISTAT pyramids (issue #1160).

Main method, exact five-year cohorts: band k on 1 January of year y is compared with band k+1 on 1 January
of y+5, the same people five years older. Survivors use the five-year death probability 1-(1-QX)^5 scaled
to the real deaths of the five years; births of the five years enter 0-4 (no deaths, 48.7% girls); 80-84
and 85+ both end in 85+. Two chains: 2002-2022 and 2006-2026. The sum over bands equals MOVES plus the
census correction of the five years: printed as a check.

Second method, yearly residuals: the pyramid of 1 January of year y is aged by one year (1/5 of each 5-year band moves up,
85+ stays), deaths of the year are shared by age with model.QX scaled to the observed total, births enter
the 0-4 band (48.7% girls, as in model.py). The gap with the pyramid of 1 January y+1 is the net migration
of the band. Its sum equals the registry balance MOVES (in - out) plus the census correction of the year,
which ISTAT books only in the total (2011, 2018-2025): the correction is printed apart, never spread.

Numpy only (plus zlib from the standard library for the PNG). Run: python3 migration_by_age.py
It prints every number of docs/studi/chi-parte-e-chi-torna.md and writes chi-parte-e-chi-torna.png."""
import os
import struct
import zlib

import numpy as np

from data import PYR, BIRTHS, DEATHS, MOVES
from model import QX, MIGW_THEORY as MIGW  # the curve the site shows today (#1162)

NB = 18
FEMALE_BIRTHS = .487
YEARS = range(2002, 2026)
CHAINS = (2002, 2006)
COHORT_GROUPS = [('0-4', 0, 1), ('5-14', 1, 3), ('15-19', 3, 4), ('20-24', 4, 5), ('25-29', 5, 6), ('30-34', 6, 7),
                 ('35-39', 7, 8), ('40-44', 8, 9), ('45-49', 9, 10), ('50-64', 10, 13), ('65+', 13, 18)]
PERIODS = [(2002, 2006), (2007, 2011), (2012, 2016), (2017, 2021), (2022, 2025)]
BANDS = ['%d-%d' % (5 * i, 5 * i + 4) for i in range(NB - 1)] + ['85+']


def age_one_year(m, f, births, deaths):
    """expected (men, women) on 1 January y+1 with nobody moving"""
    pop = m + f
    qx = np.minimum(.9, QX * deaths / (pop * QX).sum())
    out = []
    for x, share in ((m, 1 - FEMALE_BIRTHS), (f, FEMALE_BIRTHS)):
        sv = x * (1 - qx)
        up = sv / 5.
        up[-1] = 0.
        e = sv - up
        e[1:] += up[:-1]
        e[0] += births * share
        out.append(e)
    return out


def residuals():
    """{year: (men by band, women by band)} net migration, plus {year: census correction}"""
    res, census = {}, {}
    for y in YEARS:
        m0, f0 = (np.array(v, float) for v in PYR[y])
        m1, f1 = (np.array(v, float) for v in PYR[y + 1])
        em, ef = age_one_year(m0, f0, BIRTHS[y], DEATHS[y])
        res[y] = (m1 - em, f1 - ef)
        i, o = MOVES[y]
        census[y] = (m1.sum() + f1.sum()) - (m0.sum() + f0.sum()) - (BIRTHS[y] - DEATHS[y] + i - o)
    return res, census


def five_year_cohorts():
    """{chain start: (men by band, women by band)} net change of residence by age at the end of each 5 years"""
    out, worst = {}, 0.
    print('Five-year cohorts, check: sum over bands = registry net (in - out) + census correction')
    print('years      cohorts  registry  census  0-4 (births vs children)')
    for start in CHAINS:
        men, wom = np.zeros(NB), np.zeros(NB)
        for y in range(start, start + 20, 5):
            m0, f0 = (np.array(v, float) for v in PYR[y])
            m1, f1 = (np.array(v, float) for v in PYR[y + 5])
            births = sum(BIRTHS[t] for t in range(y, y + 5))
            deaths = sum(DEATHS[t] for t in range(y, y + 5))
            q5 = 1 - (1 - QX) ** 5
            sv = 1 - q5 * deaths / ((m0 + f0) * q5).sum()
            r = []
            for x0, x1, share in ((m0, m1, 1 - FEMALE_BIRTHS), (f0, f1, FEMALE_BIRTHS)):
                e = np.zeros(NB)
                e[1:] = (x0 * sv)[:-1]
                e[-1] += x0[-1] * sv[-1]
                e[0] = births * share
                r.append(x1 - e)
            men += r[0]
            wom += r[1]
            reg = sum(MOVES[t][0] - MOVES[t][1] for t in range(y, y + 5))
            cen = (m1.sum() + f1.sum()) - (m0.sum() + f0.sum()) - (births - deaths + reg)
            tot = r[0].sum() + r[1].sum()
            worst = max(worst, abs(tot - reg - cen))
            print('%d-%d  %+7.1f  %+8d  %+6d  %+5.1f' % (y, y + 5, tot, reg, cen, r[0][0] + r[1][0]))
        out[start] = (men, wom)
    print('largest gap %.1e -> %s' % (worst, 'OK' if worst < 1e-6 else 'FAILED'))
    print('\nFive-year cohorts: net change of residence by age at the end (people, - = more left than came)')
    print('| eta alla fine | ' + ' | '.join('%d-%d' % (c, c + 20) for c in CHAINS) + ' | di cui donne |')
    print('|---|---|---|---|')
    for g, a, b in COHORT_GROUPS:
        tot = ['%+d' % round((out[c][0] + out[c][1])[a:b].sum()) for c in CHAINS]
        fem = ' / '.join('%+d' % round(out[c][1][a:b].sum()) for c in CHAINS)
        print('| %s | %s | %s |' % (g, ' | '.join(tot), fem))
    print('| **somma** | %s | %s |' % (' | '.join('%+d' % round((out[c][0] + out[c][1]).sum()) for c in CHAINS),
                                     ' / '.join('%+d' % round(out[c][1].sum()) for c in CHAINS)))
    return out, worst


def agreement(coh, res):
    """yearly residuals summed over the same 20 years as each chain, by the same age groups"""
    print('\nAgreement: five-year cohorts vs yearly residuals over the same 20 years')
    print('| eta | ' + ' | '.join('coorti %d-%d | residui %d-%d' % (c, c + 20, c, c + 20) for c in CHAINS) + ' |')
    print('|---' * (1 + 2 * len(CHAINS)) + '|')
    yr = {c: sum(res[y][0] + res[y][1] for y in range(c, c + 20)) for c in CHAINS}
    for g, a, b in COHORT_GROUPS:
        cells = []
        for c in CHAINS:
            cells += ['%+d' % round((coh[c][0] + coh[c][1])[a:b].sum()), '%+d' % round(yr[c][a:b].sum())]
        print('| %s | %s |' % (g, ' | '.join(cells)))


def balance(res, census):
    print('Balance check: residuals summed over ages = registry net (in - out) + census correction')
    print('year  residuals  registry  census  gap')
    worst = 0.
    for y in YEARS:
        r = res[y][0].sum() + res[y][1].sum()
        i, o = MOVES[y]
        gap = r - (i - o) - census[y]
        worst = max(worst, abs(gap))
        print('%d  %+9.1f  %+8d  %+6d  %+.1e' % (y, r, i - o, census[y], gap))
    print('largest gap %.1e -> %s' % (worst, 'OK' if worst < 1e-6 else 'FAILED'))
    years_c = [y for y in YEARS if census[y]]
    print('census corrections in %s, total %+d people' % (years_c, sum(census.values())))
    return worst


def period_tables(res, census):
    tot = {p: np.zeros(NB) for p in PERIODS}
    men, wom = np.zeros(NB), np.zeros(NB)
    for y in YEARS:
        m, f = res[y]
        men += m
        wom += f
        for p in PERIODS:
            if p[0] <= y <= p[1]:
                tot[p] += m + f
    print('\nNet migration by band and period (people, + arrivals, - departures), both sexes')
    print('| eta | ' + ' | '.join('%d-%s' % (a, str(b)[2:]) for a, b in PERIODS) + ' | 2002-25 | uomini | donne |')
    print('|---' * (len(PERIODS) + 4) + '|')
    for k in range(NB):
        cells = ['%+d' % round(tot[p][k]) for p in PERIODS]
        print('| %s | %s | %+d | %+d | %+d |' % (BANDS[k], ' | '.join(cells), round(men[k] + wom[k]), round(men[k]), round(wom[k])))
    row = lambda f: ' | '.join(f(p) for p in PERIODS)
    reg = lambda p: sum(MOVES[y][0] - MOVES[y][1] for y in range(p[0], p[1] + 1))
    cen = lambda p: sum(census[y] for y in range(p[0], p[1] + 1))
    print('| **somma** | %s | %+d | %+d | %+d |' % (row(lambda p: '%+d' % round(tot[p].sum())), round((men + wom).sum()), round(men.sum()), round(wom.sum())))
    print('| di cui anagrafe | %s | %+d | | |' % (row(lambda p: '%+d' % reg(p)), sum(reg(p) for p in PERIODS)))
    print('| di cui revisioni censuarie | %s | %+d | | |' % (row(lambda p: '%+d' % cen(p)), sum(cen(p) for p in PERIODS)))
    return men, wom


def broad(men, wom):
    groups = [('0-14', 0, 3), ('15-19', 3, 4), ('20-34', 4, 7), ('35-49', 7, 10), ('50-64', 10, 13), ('65-79', 13, 16), ('80+', 16, 18)]
    allp = men + wom
    print('\nBroad ages, 2002-2025: total, per year, men, women')
    for g, a, b in groups:
        print('%-6s %+5d  %+5.1f/yr  M %+4d  F %+4d' % (g, round(allp[a:b].sum()), allp[a:b].sum() / len(YEARS), round(men[a:b].sum()), round(wom[a:b].sum())))
    out, inn = -allp[allp < 0].sum(), allp[allp > 0].sum()
    print('bands with net departures lose %d, bands with net arrivals gain %d' % (round(out), round(inn)))
    k = int(np.argmin(allp))
    print('largest net loss: %s (%+d), largest net gain: %s (%+d)' % (BANDS[k], round(allp[k]), BANDS[int(np.argmax(allp))], round(allp.max())))
    return allp


def compare_migw(allp):
    """MIGW is the share of the yearly net departures taken from each band in the site simulation"""
    net_out = -allp.sum()
    obs = -allp / net_out
    print('\nShare of net departures by band: observed 2002-2025 vs MIGW (model.py)')
    print('| eta | osservato | simulazione (MIGW) |')
    print('|---|---|---|')
    for k in range(NB):
        print('| %s | %+.0f%% | %.0f%% |' % (BANDS[k], 100 * obs[k], 100 * MIGW[k]))
    w = lambda s, a, b: 100 * s[a:b].sum()
    print('\nBroad ages, share of net departures')
    print('| eta | osservato 2002-25 | simulazione (MIGW) |')
    print('|---|---|---|')
    for g, a, b in BROAD:
        print('| %s | %+.0f%% | %.0f%% |' % (g, w(obs, a, b), w(MIGW, a, b)))
    print('net departures 2002-2025: %d people, %.1f per year' % (round(net_out), net_out / len(YEARS)))
    return obs


BROAD = [('0-14', 0, 3), ('15-19', 3, 4), ('20-34', 4, 7), ('35-49', 7, 10), ('50-64', 10, 13), ('65+', 13, 18)]


def sensitivity():
    """QX is flat at old ages: the 65+ bands mostly show where deaths were put, not moves"""
    global QX
    q0 = QX.copy()
    print('\nSensitivity: death rates of 75+ multiplied by f (totals per broad age, 2002-2025)')
    print('f    ' + '  '.join('%6s' % g for g, _, _ in BROAD))
    for fac in (1., 1.6, 2.):
        QX = q0.copy()
        QX[15:] *= fac
        r, _ = residuals()
        a = sum(r[y][0] + r[y][1] for y in YEARS)
        print('%.1f  ' % fac + '  '.join('%+6d' % round(a[i:j].sum()) for _, i, j in BROAD))
    QX = q0


# ---------------------------------------------------------------- PNG with numpy only (3x5 pixel font)
FONT = {'0': '111101101101111', '1': '010110010010111', '2': '111001111100111', '3': '111001111001111',
        '4': '101101111001001', '5': '111100111001111', '6': '111100111101111', '7': '111001001001001',
        '8': '111101111101111', '9': '111101111001111', '-': '000000111000000', '+': '000010111010000',
        ' ': '000000000000000', '.': '000000000000010', '/': '001001010100100', ':': '000010000010000',
        'A': '010101111101101', 'B': '110101110101110', 'C': '011100100100011', 'D': '110101101101110',
        'E': '111100110100111', 'F': '111100110100100', 'G': '011100101101011', 'H': '101101111101101',
        'I': '111010010010111', 'L': '100100100100111', 'M': '101111111101101', 'N': '110101101101101',
        'O': '010101101101010', 'P': '110101110100100', 'R': '110101110101101', 'S': '011100010001110',
        'T': '111010010010010', 'U': '101101101101111', 'V': '101101101101010', 'Z': '111001010100111',
        'Q': '010101101110011', '(': '010100100100010', ')': '010001001001010', 'W': '101101111111101'}


def text(img, s, x, y, color, sc=2):
    for ch in s.upper():
        g = np.array([int(c) for c in FONT.get(ch, FONT[' '])]).reshape(5, 3).astype(bool)
        img[y:y + 5 * sc, x:x + 3 * sc][np.kron(g, np.ones((sc, sc), bool))] = color
        x += 4 * sc


def png(path, img):
    raw = b''.join(b'\x00' + row.tobytes() for row in img.astype(np.uint8))
    chunk = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    with open(path, 'wb') as fh:
        fh.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', img.shape[1], img.shape[0], 8, 2, 0, 0, 0))
                 + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def chart(path, coh):
    """yearly average of the two cohort chains, ages 0-64 (above 65 the deaths dominate)"""
    K = 13
    W, H, L, R, T, B = 1000, 560, 80, 20, 70, 80
    img = np.full((H, W, 3), 255, np.uint8)
    n = 20. * len(CHAINS)
    vm = sum(coh[c][0] for c in CHAINS) / n
    vf = sum(coh[c][1] for c in CHAINS) / n
    sim = -MIGW * (-(vm + vf).sum())
    lo, hi = -3., 1.
    ypix = lambda v: int(round(T + (hi - v) / (hi - lo) * (H - T - B)))
    for v in np.arange(lo, hi + .01, .5):
        img[ypix(v), L:W - R] = (225, 225, 225) if v else (0, 0, 0)
        text(img, '%+.1f' % v if v else '0', 20, ypix(v) - 5, (60, 60, 60))
    bw = (W - L - R) / K
    blue, red, grey = (40, 90, 170), (200, 60, 60), (30, 30, 30)
    for k in range(K):
        x0 = int(L + k * bw + 6)
        for j, (v, c) in enumerate(((vm[k], blue), (vf[k], red))):
            a, b = sorted((ypix(0), ypix(v)))
            xs = x0 + j * int((bw - 12) / 2)
            img[a:b + 1, xs:xs + int((bw - 12) / 2) - 2] = c
        ys = ypix(sim[k])
        img[ys - 2:ys + 3, int(L + k * bw + 2):int(L + (k + 1) * bw - 2)] = grey
        lab = BANDS[k]
        text(img, lab, int(L + k * bw + bw / 2 - len(lab) * 4), H - B + 12, (60, 60, 60))
    text(img, 'PESCOPAGANO 2002-2026: CAMBI DI RESIDENZA NETTI PER ETA, MEDIA ANNUA (PERSONE/ANNO)', L, 18, grey, 2)
    img[45:55, L:L + 20] = blue
    text(img, 'UOMINI', L + 26, 45, grey)
    img[45:55, L + 110:L + 130] = red
    text(img, 'DONNE', L + 136, 45, grey)
    img[48:53, L + 220:L + 240] = grey
    text(img, 'SIMULAZIONE DEL SITO (MIGW)', L + 246, 45, grey)
    text(img, 'ETA ALLA FINE DI 5 ANNI. SOTTO LO ZERO: PIU USCITE CHE ENTRATE. FONTE: ISTAT, PIRAMIDI AL 1 GENNAIO', L, H - 35, (90, 90, 90))
    png(path, img)


if __name__ == '__main__':
    coh, worst_c = five_year_cohorts()
    print('\n--- second method: yearly residuals ---')
    res, census = residuals()
    worst = max(worst_c, balance(res, census))
    agreement(coh, res)
    men, wom = period_tables(res, census)
    allp = broad(men, wom)
    compare_migw(allp)
    sensitivity()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'chi-parte-e-chi-torna.png')
    chart(out, coh)
    print('\nchart written: docs/studi/chi-parte-e-chi-torna.png')
    raise SystemExit(0 if worst < 1e-6 else 1)
