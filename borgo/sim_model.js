(function (global) {
    function clamp(x, lo, hi) { return Math.max(lo, Math.min(hi, x)); }

    var BAND_LABELS = ['0-4', '5-9', '10-14', '15-19', '20-24', '25-29', '30-34', '35-39',
        '40-44', '45-49', '50-54', '55-59', '60-64', '65-69', '70-74', '75-79', '80-84', '85+'];
    // 1 gennaio 2026: piramide ufficiale ISTAT al 1/1/2025 (1.616 residenti) proiettata di un anno
    // e riscalata alla stima ISTAT al 1/1/2026 (1.597 residenti).
    var POP0 = [29, 45, 57, 77, 70, 67, 73, 78, 77, 96, 125, 145, 136, 130, 106, 110, 64, 112];
    var FEM0 = [15, 23, 32, 34, 29, 36, 38, 39, 32, 47, 66, 69, 71, 67, 54, 60, 31, 60];
    var MAL0 = POP0.map(function (p, i) { return p - FEM0[i]; });
    var P0 = POP0.reduce(function (a, b) { return a + b; }, 0);
    var NB = 18;
    // Imprese attive con sede a Pescopagano: il Registro Imprese ne conta 629 iscritte,
    // ma molte sono cessate. Il numero attivo non e' noto con precisione, quindi lo
    // trattiamo come intervallo e i risultati escono come banda.
    var BIZ_LO = 95, BIZ_MID = 120, BIZ_HI = 160, B0 = BIZ_MID;

    var ASFR = { 3: 0.002, 4: 0.015, 5: 0.045, 6: 0.075, 7: 0.055, 8: 0.013, 9: 0.001 };
    var QX = [0.0006, 0.0001, 0.0001, 0.0003, 0.0004, 0.0005, 0.0006, 0.0009, 0.0015, 0.0025,
        0.004, 0.007, 0.011, 0.017, 0.028, 0.045, 0.075, 0.095];
    var MIGW = [0, 0.02, 0.03, 0.15, 0.20, 0.13, 0.15, 0.10, 0.07, 0.05, 0.03, 0.02, 0.02, 0.01, 0.01, 0.005, 0.003, 0.002];
    var mws = MIGW.reduce(function (a, b) { return a + b; }, 0);
    MIGW = MIGW.map(function (w) { return w / mws; });
    var femShare = POP0.map(function (p, i) { return p > 0 ? FEM0[i] / p : 0.5; });

    var FERT_LO = 3, FERT_HI = 9, ALPHA = 0.206, DELTA = 0.08, KFERT = 1.552, PHIC0 = 0.551;
    var STAGE_JOBS = { idea: 1, pre: 3, seed: 6, A: 12 };
    var TRANS = { i2p: 0.15, p2s: 0.20, s2A: 0.10 };
    var FAIL = { idea: 0.25, pre: 0.20, seed: 0.15, A: 0.10 };
    var EMP_PER_BIZ = 2.5;
    var SCH_THR = 70, CAP_POP = 2200;
    // L'ospedale San Francesco di Paola non e' un presidio di prossimita': e' il Centro
    // Riabilitativo di alta specialita' dell'AOR San Carlo (4 unita' operative, ~63 posti
    // letto piu' 9 day hospital). Il bacino e' regionale, quindi non chiude perche' il
    // paese si spopola: e' una decisione sanitaria regionale. Nel modello e' un datore di
    // lavoro gia' compreso nella calibrazione di base; se chiude, il paese perde quei posti.
    var HOSP_JOBS_LOCAL = 45;   // valore centrale: non e' pubblicato, nella UI e' uno slider
    // Pompaggio idroelettrico Edison-Webuild sulla diga di Saetta: 700 milioni, 210 MW,
    // cantiere di 70 mesi con maestranze locali. Al 2026 attende ancora la concessione
    // regionale e l'autorizzazione ministeriale, quindi e' uno scenario condizionale.
    var DAM_YEARS = 6;          // 70 mesi di cantiere
    var DAM_PEAK_LOCAL = 70;    // valore centrale: non e' pubblicato, nella UI e' uno slider
    var DAM_PERMANENT = 12;     // presidio di esercizio dopo la messa in servizio
    var START_YEAR = 2026, MC = 120;

    // popolazione residente al 31 dicembre, 2001-2025 (l'ultimo valore e la stima ISTAT al 1/1/2026)
    var REAL_POP = [2147, 2155, 2140, 2122, 2112, 2081, 2080, 2057, 2045, 2029,
        2016, 2006, 1969, 1957, 1910, 1881, 1851, 1807, 1777, 1727, 1702, 1664, 1648, 1616, 1597];
    var REAL_YEARS = [];
    for (var ry = 0; ry < REAL_POP.length; ry++) REAL_YEARS.push(2001 + ry);

    var spare = null;
    function gauss() {
        if (spare !== null) { var s = spare; spare = null; return s; }
        var u = 0, v = 0;
        while (u === 0) u = Math.random();
        while (v === 0) v = Math.random();
        var m = Math.sqrt(-2 * Math.log(u)), a = 2 * Math.PI * v;
        spare = m * Math.sin(a); return m * Math.cos(a);
    }
    function poisson(l) {
        if (l <= 0) return 0;
        if (l > 30) return Math.max(0, Math.round(l + Math.sqrt(l) * gauss()));
        var L = Math.exp(-l), k = 0, p = 1;
        do { k++; p *= Math.random(); } while (p > L);
        return k - 1;
    }
    function fertileFM(pop, fem) {
        var fm = 0, ff = 0;
        for (var i = FERT_LO; i <= FERT_HI; i++) { ff += fem[i]; fm += pop[i] - fem[i]; }
        return [fm, ff];
    }
    function asfrPotential(fem) {
        var b = 0;
        for (var k in ASFR) b += fem[k] * ASFR[k];
        return b;
    }
    function stepStartups(S, attract, supp, cap) {
        var tI = clamp(TRANS.i2p * (1 + 0.06 * supp), 0, 0.55);
        var tP = clamp(TRANS.p2s * (1 + 0.06 * supp), 0, 0.55);
        var tA = clamp(TRANS.s2A * (1 + 0.06 * supp) * (1 + 0.10 * cap), 0, 0.6);
        var fI = Math.max(0.4 * FAIL.idea, FAIL.idea * (1 - 0.05 * supp));
        var fP = Math.max(0.4 * FAIL.pre, FAIL.pre * (1 - 0.05 * supp));
        var fS = Math.max(0.4 * FAIL.seed, FAIL.seed * (1 - 0.05 * supp));
        var fA = Math.max(0.4 * FAIL.A, FAIL.A * (1 - 0.05 * supp));
        var out = {
            idea: S.idea * (1 - tI - fI) + attract,
            pre: S.pre * (1 - tP - fP) + S.idea * tI,
            seed: S.seed * (1 - tA - fS) + S.pre * tP,
            A: S.A * (1 - fA) + S.seed * tA
        };
        var jm = 1 + 0.04 * cap;
        var jobs = out.idea * STAGE_JOBS.idea + out.pre * STAGE_JOBS.pre +
            out.seed * STAGE_JOBS.seed * jm + out.A * STAGE_JOBS.A * jm;
        return { S: out, jobs: jobs, alive: out.idea + out.pre + out.seed + out.A };
    }
    function damJobs(t, opts) {
        if (!opts.dam) return 0;
        var peak = opts.damPeak == null ? DAM_PEAK_LOCAL : opts.damPeak;
        var perm = opts.damPermanent == null ? DAM_PERMANENT : opts.damPermanent;
        var start = opts.damStart == null ? 1 : opts.damStart;
        var k = t - start;
        if (k < 0) return 0;
        if (k >= DAM_YEARS) return perm;
        // rampa: sale nei primi due anni, plateau, poi scende alla chiusura del cantiere
        var shape = k < 2 ? (k + 1) / 2 : (k < DAM_YEARS - 1 ? 1 : 0.4);
        return peak * shape;
    }

    function attractAt(t, opts) {
        if (!opts.events) return opts.attractIdea || 0;
        var sched = [2, 5, 14];
        return t < sched.length ? sched[t] : (opts.plateau == null ? 8 : opts.plateau);
    }

    function project(opts, stochastic) {
        opts = opts || {};
        var svc = opts.svc == null ? 2 : opts.svc;
        var migBase = opts.mig == null ? 10 : opts.mig;
        var supp = opts.supp || 0, cap = opts.cap || 0;
        var fertMul = opts.fertMul == null ? 1 : opts.fertMul;
        var years = opts.years || 60;
        var scale = opts.popScale == null ? 1 : opts.popScale;
        var ageSkew = opts.ageSkew == null ? 0 : opts.ageSkew;
        var couplesMul = opts.couples0 == null ? 1 : opts.couples0;
        var tourism = opts.tourism == null ? 0 : opts.tourism;
        var remote = opts.remote == null ? 0 : opts.remote;
        var biz0 = (opts.biz0 == null ? BIZ_MID : opts.biz0) * scale;
        var pop = POP0.map(function (p) { return p * scale; });
        var fem = FEM0.map(function (f) { return f * scale; });
        if (ageSkew !== 0) {
            var moved = 0, movedF = 0, frac = clamp(Math.abs(ageSkew), 0, 0.6);
            var from = ageSkew > 0 ? [13, NB - 1] : [2, 9];
            var to = ageSkew > 0 ? [2, 9] : [13, NB - 1];
            var i2;
            for (i2 = from[0]; i2 <= from[1]; i2++) {
                var mv = pop[i2] * frac, mvF = fem[i2] * frac;
                pop[i2] -= mv; fem[i2] -= mvF; moved += mv; movedF += mvF;
            }
            var span = to[1] - to[0] + 1;
            for (i2 = to[0]; i2 <= to[1]; i2++) { pop[i2] += moved / span; fem[i2] += movedF / span; }
        }
        var p0 = pop.reduce(function (a, b) { return a + b; }, 0);
        var capPop = opts.housing == null ? CAP_POP * scale : opts.housing;
        var CUSTB = p0 / biz0;
        var B = biz0;
        var S = { idea: 0, pre: 0, seed: 0, A: 0 };
        var ff0 = 0; for (var fi = FERT_LO; fi <= FERT_HI; fi++) ff0 += fem[fi];
        var C = clamp(PHIC0 * couplesMul, 0, 0.95) * ff0, yp = 1;
        var out = {
            year: [], pop: [], births: [], deaths: [], biz: [], couples: [], jobs: [],
            p65: [], school: [], hosp: [], dam: [], u1: [], stages: [], pyr: null,
            p0: 0, marks: { halve: null, school: null, hosp: null, nonviable: null }
        };
        out.p0 = Math.round(p0);
        for (var t = 0; t <= years; t++) {
            var tot = pop.reduce(function (a, b) { return a + b; }, 0);
            var children = pop[0] + pop[1] + pop[2];
            var workAge = 0; for (var wi = 3; wi <= 12; wi++) workAge += pop[wi];
            var over65 = 0; for (var oi = 13; oi < NB; oi++) over65 += pop[oi];
            var schoolOpen = children >= SCH_THR * scale;
            var hospOpen = opts.hospital !== false;   // scelta sanitaria regionale, non soglia locale

            out.year.push(START_YEAR + t);
            out.pop.push(Math.max(0, Math.round(tot)));
            out.biz.push(Math.max(0, Math.round(B)));
            out.couples.push(Math.max(0, Math.round(C)));
            out.p65.push(tot > 0 ? Math.round(100 * over65 / tot) : 0);
            out.school.push(schoolOpen ? 1 : 0);
            out.hosp.push(hospOpen ? 1 : 0);
            if (out.marks.halve === null && tot <= p0 / 2) out.marks.halve = START_YEAR + t;
            if (out.marks.school === null && !schoolOpen) out.marks.school = START_YEAR + t;
            if (out.marks.hosp === null && !hospOpen) out.marks.hosp = START_YEAR + t;
            var damNow = damJobs(t, opts);
            out.dam.push(Math.round(damNow));
            if (out.marks.nonviable === null && (workAge < 300 * scale || B < 15 * scale)) out.marks.nonviable = START_YEAR + t;
            if (t === 30) out.pyr = {
                males: pop.map(function (p, i) { return Math.round(p - fem[i]); }),
                females: fem.map(function (f) { return Math.round(f); })
            };

            var headroom = clamp(1 - tot / capPop, 0, 1);

            var attract = attractAt(t, opts);
            out.u1.push(attract);
            var st = stepStartups(S, attract, supp, cap); S = st.S;
            var jobs = Math.min(st.jobs, 0.55 * workAge);
            out.jobs.push(Math.round(jobs));
            out.stages.push({
                idea: Math.round(S.idea), pre: Math.round(S.pre),
                seed: Math.round(S.seed), A: Math.round(S.A)
            });

            var remoteJobs = remote * 1.5 * headroom;
            var demand = (tot / CUSTB) * (1 + 0.045 * tourism) + remoteJobs / EMP_PER_BIZ;
            var labour = workAge / EMP_PER_BIZ;
            var viable = Math.min(demand, labour);
            var closures = Math.max(0, B - viable) * 0.30 + B * 0.02;
            B = clamp(B + st.alive * 0.6 - closures, 0, viable * 1.15);

            var socialBiz = B * 0.25;
            var fmm = fertileFM(pop, fem), fmF = fmm[0], ffF = fmm[1];
            var Sm = Math.max(0, fmF - C), Sf = Math.max(0, ffF - C);
            var rho = clamp(0.42 + 0.03 * (svc - 2) + 0.0015 * (socialBiz - 22.5 * scale)
                + 0.004 * (jobs + remoteJobs + damNow * 0.5) * headroom
                + 0.008 * tourism, 0.15, 0.95);
            var Uexp = ALPHA * rho * 2 * Sm * Sf / ((Sm + Sf) > 0 ? (Sm + Sf) : 1);
            var U = stochastic ? poisson(Uexp) : Uexp;
            C = clamp(C + U - DELTA * C, 0, 0.98 * Math.min(fmF, ffF));
            var phi = ffF > 0 ? C / ffF : 0;
            var birthsExp = asfrPotential(fem) * KFERT * fertMul * phi;
            var births = stochastic ? poisson(birthsExp) : birthsExp;
            out.births.push(births);

            var D = 0;
            for (var di = 0; di < NB; di++) D += pop[di] * QX[di];
            out.deaths.push(D);

            yp = 0.95 * yp + 0.05 * (1 + jobs * 0.01);
            // Un posto di lavoro che nasce o si perde e' uno shock transitorio: le persone
            // seguono il cantiere e se ne vanno quando chiude. Per questo il cantiere e la
            // chiusura dell'ospedale entrano come variazione, non come livello permanente.
            var damDelta = damNow - damJobs(t - 1, opts);
            var hospJobs = opts.hospJobs == null ? HOSP_JOBS_LOCAL : opts.hospJobs;
            var hospShock = (!hospOpen && t < 5) ? -hospJobs / 5 : 0;
            var netMig = -migBase * scale + 0.55 * (jobs + remoteJobs) * headroom
                + 1.2 * (damDelta + hospShock)
                + 0.15 * damNow * headroom
                - (schoolOpen ? 0 : 4 * scale);

            var np = new Array(NB).fill(0), nf = new Array(NB).fill(0);
            for (var j = 0; j < NB; j++) {
                var sv = pop[j] * (1 - QX[j]), svF = fem[j] * (1 - QX[j]);
                var up = j < NB - 1 ? sv / 5 : sv / 20, upF = j < NB - 1 ? svF / 5 : svF / 20;
                np[j] += sv - up; nf[j] += svF - upF;
                if (j < NB - 1) { np[j + 1] += up; nf[j + 1] += upF; } else { np[j] += up; nf[j] += upF; }
                var m = netMig * MIGW[j];
                np[j] = Math.max(0, np[j] + m);
                nf[j] = Math.max(0, nf[j] + m * femShare[j]);
            }
            np[0] += births; nf[0] += births * 0.487;
            pop = np; fem = nf;
        }
        return out;
    }

    // Intervallo di incertezza sui parametri. L'ampiezza e' guidata dall'emigrazione
    // di base (il saldo migratorio oscilla molto di anno in anno) e dalla fecondita.
    // Il numero di imprese, pur non noto con precisione, sposta il risultato di ~1 abitante.
    var UNCERTAINTY = { mig: [8, 14], fertMul: [0.85, 1.15] };

    function merge(a, b) {
        var out = {}, k;
        for (k in a) if (Object.prototype.hasOwnProperty.call(a, k)) out[k] = a[k];
        for (k in b) if (Object.prototype.hasOwnProperty.call(b, k)) out[k] = b[k];
        return out;
    }

    function envelope(opts) {
        opts = opts || {};
        var years = opts.years || 60;
        var lo = [], hi = [], y;
        for (y = 0; y <= years; y++) { lo.push(Infinity); hi.push(-Infinity); }
        for (var i = 0; i < UNCERTAINTY.mig.length; i++) {
            for (var j = 0; j < UNCERTAINTY.fertMul.length; j++) {
                var r = project(merge(opts, { mig: UNCERTAINTY.mig[i], fertMul: UNCERTAINTY.fertMul[j] }), false);
                for (y = 0; y <= years; y++) {
                    if (r.pop[y] < lo[y]) lo[y] = r.pop[y];
                    if (r.pop[y] > hi[y]) hi[y] = r.pop[y];
                }
            }
        }
        var b = band(opts, 40);   // le bande sono dominate dai parametri, non dal caso
        for (y = 0; y <= years; y++) {
            if (b.lo[y] < lo[y]) lo[y] = b.lo[y];
            if (b.hi[y] > hi[y]) hi[y] = b.hi[y];
        }
        return { lo: lo, hi: hi };
    }

    function band(opts, mc) {
        mc = mc || MC;
        var years = (opts && opts.years) || 60;
        var cols = [], lo = [], hi = [];
        for (var i = 0; i < mc; i++) {
            var s = project(opts, true);
            for (var y = 0; y <= years; y++) {
                if (!cols[y]) cols[y] = [];
                cols[y].push(s.pop[y]);
            }
        }
        for (var y2 = 0; y2 <= years; y2++) {
            cols[y2].sort(function (a, b) { return a - b; });
            lo.push(cols[y2][Math.floor(0.10 * mc)]);
            hi.push(cols[y2][Math.floor(0.90 * mc)]);
        }
        return { lo: lo, hi: hi };
    }

    function kalmanTrend(yv, q, r) {
        q = q == null ? 4 : q; r = r == null ? 25 : r;
        var lvl = yv[0], slp = 0, P = [[100, 0], [0, 100]];
        var est = [], slopes = [];
        for (var k = 0; k < yv.length; k++) {
            if (k > 0) {
                lvl = lvl + slp;
                P = [[P[0][0] + 2 * P[0][1] + P[1][1], P[0][1] + P[1][1]], [P[1][0] + P[1][1], P[1][1] + q]];
            }
            var Sv = P[0][0] + r, Kl = P[0][0] / Sv, Ks = P[1][0] / Sv, innov = yv[k] - lvl;
            lvl += Kl * innov; slp += Ks * innov;
            P = [[P[0][0] * (1 - Kl), P[0][1] * (1 - Kl)], [P[1][0] - Ks * P[0][0], P[1][1] - Ks * P[0][1]]];
            est.push(lvl); slopes.push(slp);
        }
        return { lvl: lvl, slp: slp, sdSlope: Math.sqrt(Math.max(0, P[1][1])), est: est, slopes: slopes };
    }

    var PRESETS = {
        nothing: { events: false, attractIdea: 0, supp: 0, cap: 0, svc: 2 },
        idea1: { events: false, attractIdea: 1, supp: 0, cap: 0, svc: 3 },
        preseed1: { events: false, attractIdea: 1, supp: 2, cap: 0, svc: 4 },
        seed1: { events: false, attractIdea: 1, supp: 3, cap: 2, svc: 5 },
        idea5: { events: false, attractIdea: 5, supp: 3, cap: 0, svc: 6 },
        pih: { events: true, supp: 8, cap: 6, svc: 8 },
        dam: { events: false, attractIdea: 0, supp: 0, cap: 0, svc: 2, dam: true },
        noHospital: { events: false, attractIdea: 0, supp: 0, cap: 0, svc: 2, hospital: false }
    };

    function breakEven(opts, idx, maxAttract) {
        idx = idx == null ? 30 : idx;
        maxAttract = maxAttract == null ? 20 : maxAttract;
        var target = project(merge(opts, { attractIdea: 0, events: false }), false).p0;
        function popAt(n) {
            return project(merge(opts, { attractIdea: n, events: false }), false).pop[idx];
        }
        if (popAt(maxAttract) < target) return null;
        var lo = 0, hi = maxAttract;
        while (lo < hi) {
            var mid = Math.floor((lo + hi) / 2);
            if (popAt(mid) >= target) hi = mid; else lo = mid + 1;
        }
        return lo;
    }

    function paramsFromStages(stages, extra) {
        var total = stages.idea + stages.preseed + stages.seed + stages.seriesa;
        var supp = clamp(stages.seed * 1.2 + stages.seriesa * 2.0, 0, 10);
        var cap = clamp(stages.seed * 0.8 + stages.seriesa * 2.0, 0, 10);
        var svc = clamp(2 + total * 0.7 + stages.seed * 0.4 + stages.seriesa * 0.8, 2, 10);
        return {
            attractIdea: total, supp: supp, cap: cap, svc: svc,
            mig: (extra && extra.mig) || 10,
            years: (extra && extra.years) || 60
        };
    }

    global.PescoSim = {
        project: project, band: band, envelope: envelope, kalmanTrend: kalmanTrend,
        breakEven: breakEven,
        UNCERTAINTY: UNCERTAINTY,
        HOSP_JOBS_LOCAL: HOSP_JOBS_LOCAL, DAM_PEAK_LOCAL: DAM_PEAK_LOCAL,
        DAM_YEARS: DAM_YEARS, DAM_PERMANENT: DAM_PERMANENT,
        PRESETS: PRESETS, paramsFromStages: paramsFromStages,
        BAND_LABELS: BAND_LABELS, POP0: POP0, FEM0: FEM0, MAL0: MAL0,
        REAL_YEARS: REAL_YEARS, REAL_POP: REAL_POP, STAGE_JOBS: STAGE_JOBS,
        constants: { P0: P0, B0: BIZ_MID, BIZ_LO: BIZ_LO, BIZ_MID: BIZ_MID, BIZ_HI: BIZ_HI,
            CAP_POP: CAP_POP, SCH_THR: SCH_THR, START_YEAR: START_YEAR, YEARS: 60 }
    };
    global.PescoSimAdv = global.PescoSim;
})(window);
