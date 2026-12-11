"""Check authoring/module2/session26.json (time-to-event analysis: Kaplan-Meier and the log-rank test).

Recomputes every case independently from its raw times or table rows (survival tables, Kaplan-Meier
estimates, standard errors, truncated 95% limits, medians and their confidence intervals, log-rank
expected counts, U_L, s_UL, z), compares the lecture examples with the printed slide values, checks
every cutoff against the infinity row of the class t table (t_table.pdf page 2), cross-checks the
survdiff chi-square against U_L^2/s_UL^2, and runs the SPEC validation list.
Run from the repo root:  python3 bme423/authoring/module2/check_session26.py
"""
import json, re, math, pathlib, sys, itertools
import numpy as np
from scipy import stats

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
d = json.loads((HERE / 'session26.json').read_text())
errs = []
def need(c, msg):
    if not c: errs.append(msg)
def close(a, b, t=1e-3):
    return abs(float(a) - float(b)) <= t

# printed t table, page 2, infinity row (two-tailed P)
TINF = {'0.50': 0.6745, '0.20': 1.2816, '0.10': 1.6449, '0.05': 1.9600, '0.02': 2.3263, '0.01': 2.5758,
        '0.005': 2.8070, '0.002': 3.0902, '0.001': 3.2905}
Z = TINF['0.05']

def parse(times):
    return [float(str(t).rstrip('+')) for t in times], [0 if str(t).endswith('+') else 1 for t in times]

def km(times, z=Z):
    T, E = parse(times); S = 1.0; c = 0.0; out = []
    for t in sorted({x for x, e in zip(T, E) if e}):
        n = sum(x >= t for x in T); dd = sum(1 for x, e in zip(T, E) if x == t and e)
        S *= (n - dd) / n
        if n > dd: c += dd / (n * (n - dd))
        se = S * math.sqrt(c)
        out.append(dict(t=t, n=n, d=dd, F=(n - dd) / n, S=S, term=dd / (n * (n - dd)) if n > dd else None, se=se, lo=S - z * se, hi=S + z * se))
    return out

def median(rows):
    return next((r['t'] for r in rows if r['S'] <= 0.5 + 1e-12), None)

def median_ci(rows):
    return (next((r['t'] for r in rows if r['lo'] <= 0.5), None), next((r['t'] for r in rows if r['hi'] <= 0.5), None))

def logrank(rows):
    U = V = E = 0.0; out = []
    for t, d1, n1, d2, n2 in rows:
        n, dd = n1 + n2, d1 + d2; e = n1 * dd / n
        v = n1 * n2 * dd * (n - dd) / (n * n * (n - 1)) if n > 1 else 0.0
        U += d1 - e; V += v; E += e; out.append((t, d1, n1, d2, n2, dd, n, dd / n, e, d1 - e, v))
    return out, U, V, E

def risk_rows(g1, g2):
    T1, E1 = parse(g1); T2, E2 = parse(g2)
    ts = sorted({x for x, e in zip(T1, E1) if e} | {x for x, e in zip(T2, E2) if e})
    return [(t, sum(1 for x, e in zip(T1, E1) if x == t and e), sum(x >= t for x in T1),
             sum(1 for x, e in zip(T2, E2) if x == t and e), sum(x >= t for x in T2)) for t in ts]

def check_km_table(cid, tab, rows, dec):
    """Interval rows must match n, d, F, S; censored rows must be dashes."""
    ev = [r for r in tab['rows'] if r[2] != '—']
    cen = [r for r in tab['rows'] if r[2] == '—']
    need(len(ev) == len(rows), f'{cid}: {len(ev)} interval rows, expected {len(rows)}')
    for r, k in zip(ev, rows):
        need(float(r[1]) == k['t'] and r[3] == k['n'] and r[4] == k['d'], f'{cid}: row t={r[1]} n/d')
        need(close(r[5], k['F'], 0.6 * 10 ** -dec) and close(r[6], k['S'], 0.6 * 10 ** -dec), f'{cid}: row t={r[1]} F/S {r[5]} {r[6]}')
    need(all(str(r[1]).endswith('+') and set(r[2:]) == {'—'} for r in cen), f'{cid}: censored rows must be dashes')

def prange(z):
    cols = sorted(TINF.items(), key=lambda kv: kv[1])
    lo = [p for p, v in cols if v < z]; hi = [p for p, v in cols if v > z]
    return (hi[0] if hi else None, lo[-1] if lo else None)  # (smaller P bound, larger P bound)

def check_lookup(where, lk):
    need(lk is not None and lk['path'] == 'sources/tables/t_table.pdf' and (ROOT / lk['path']).exists(), f'{where}: t table path')
    need(lk['page'] == 2 and lk['row'] == '∞' and lk['column'] == '0.05' and lk['value'] == TINF['0.05'] and lk['approximation'] is False, f'{where}: lookup {lk}')

C = {c['id']: c for c in d['cases']}

# ---- 1. Plutonian timeline (pages 4, 5, 8, 9)
c = C['s26-plutonian-timeline']; v = c['values']
times = [f"{x - s}" + ('' if e else '+') for _, s, x, e in v['plutonians']]
need(times == v['times'] == [r[4] for r in c['table']['rows']], 'timeline: times since entry')
need(sorted(times, key=lambda t: (float(t.rstrip('+')), t.endswith('+'))) == ['2', '6', '7', '7', '7+', '8', '9', '11+', '12', '12+'], 'timeline: slide page 5 times')
P = km(times)
need([r['n'] for r in P] == [10, 9, 8, 5, 4, 2] == v['n'] and [r['d'] for r in P] == [1, 1, 2, 1, 1, 1] == v['d'], 'timeline: Table 11-1 n/d')
need(c['answer'] == P[3]['n'] == 5, 'timeline: answer n_4')

# ---- 2. Plutonian Kaplan-Meier (Table 11-2)
c = C['s26-plutonian-km']
check_km_table(c['id'], c['table'], P, 3)
SLIDE_F = [0.900, 0.889, 0.750, 0.800, 0.750, 0.500]; SLIDE_S = [0.900, 0.800, 0.600, 0.480, 0.360, 0.180]
need(all(close(r['F'], f, 5e-4) and close(r['S'], s, 5e-4) for r, f, s in zip(P, SLIDE_F, SLIDE_S)), 'Table 11-2 slide values')
need(median(P) == 8 == c['values']['median'], 'Plutonian median')
need(abs(P[-1]['S'] - c['answer']) <= c['tolerance'], 'Plutonian S(12)')

# ---- 3. Plutonian SE and CI (Table 11-3)
c = C['s26-plutonian-ci']
SLIDE_TERM = [0.011, 0.014, 0.042, 0.050, 0.083, 0.500]; SLIDE_SE = [0.095, 0.126, 0.155, 0.164, 0.161, 0.151]
SLIDE_LO = [0.714, 0.552, 0.296, 0.159, 0.044, 0.000]; SLIDE_HI = [1.000, 1.000, 0.904, 0.801, 0.676, 0.475]
for r, tm, se, lo, hi, row in zip(P, SLIDE_TERM, SLIDE_SE, SLIDE_LO, SLIDE_HI, c['table']['rows']):
    L, H = max(0, r['lo']), min(1, r['hi'])
    need(close(r['term'], tm, 5e-4) and close(r['se'], se, 5e-4) and close(L, lo, 5e-4) and close(H, hi, 5e-4), f'Table 11-3 slide row t={r["t"]}')
    need(close(row[7], r['se'], 5e-4) and close(float(row[8].rstrip('*')), L, 5e-4) and close(float(row[9].rstrip('*')), H, 5e-4), f'pluto-ci table row t={r["t"]}')
    need(row[8].endswith('*') == (r['lo'] < 0) and row[9].endswith('*') == (r['hi'] > 1), f'pluto-ci truncation marks t={r["t"]}')
need(close(0.600 * math.sqrt(1 / 90 + 1 / 72 + 2 / 48), 0.155, 5e-4), 'page 15 SE at t = 7')
need(list(median_ci(P)) == [7, 12] == c['values']['medianCI'], 'page 17 median CI [7, 12]')
need(abs(P[2]['se'] - c['answer']) <= c['tolerance'], 'pluto-ci answer')

# ---- 4. Homework 4 Problem 3
c = C['s26-hw4-lung']; H4 = km(c['values']['times'])
check_km_table(c['id'], c['table'], H4, 5)
SOL = [(22, 14, 2, 0.85714, 0.85714), (32, 11, 1, 0.90909, 0.77922), (39, 10, 3, 0.70000, 0.54545), (44, 6, 2, 0.66667, 0.36363),
       (50, 4, 1, 0.75000, 0.27273), (58, 3, 1, 0.66667, 0.18182), (65, 2, 1, 0.50000, 0.09098)]
slips = []
for r, (t, n, dd, F, S) in zip(H4, SOL):
    need(r['t'] == t and r['n'] == n and r['d'] == dd and close(r['F'], F, 1e-5), f'HW4 solution row {t}')
    if not close(r['S'], S, 6e-6): slips.append((t, S, round(r['S'], 5)))
need(slips == [(44, 0.36363, 0.36364), (65, 0.09098, 0.09091)], f'HW4 solution slips {slips}')
need(median(H4) == 44 == c['answer'], 'HW4 median')
print('HW4 solution cumulative slips (printed, exact):', slips)

# ---- 5. bone marrow log-rank (Tables 11-4 to 11-6)
c = C['s26-marrow-logrank']; v = c['values']
AUTO, ALLO = v['autologous'], v['allogenic']
need(len(AUTO) == 33 and len(ALLO) == 21 and sum(parse(AUTO)[1]) == 26 and sum(parse(ALLO)[1]) == 8, 'Table 11-4 counts')
rows = [tuple(r[:5]) for r in c['table']['rows']]
need([list(r) for r in rows] == v['printedRows'], 'marrow table differs from printed rows')
out, U, V, E1 = logrank(rows)
for r, row in zip(out, c['table']['rows']):
    need(row[5] == r[5] and row[6] == r[6] and all(close(a, b, 6e-4) for a, b in zip(row[7:], r[7:])), f'marrow row t={row[0]}')
SLIDE_E = [2.444, 1.800, 1.191, 1.200, 0.605, 1.190, 1.200, 1.211, 0.583, 1.714, 0.563, 0.548, 0.593, 1.200, 0.572, 1.091, 0.526, 1.200]
SLIDE_V = [0.897, 0.691, 0.471, 0.469, 0.239, 0.470, 0.468, 0.465, 0.243, 0.691, 0.246, 0.248, 0.241, 0.460, 0.246, 0.472, 0.249, 0.617]
bad_e = [r[0] for r, e in zip(out, SLIDE_E) if not close(r[8], e, 5e-4)]
need(bad_e == [28], f'Table 11-6 e slips {bad_e}')
need(all(close(r[10], s, 5e-4) for r, s in zip(out, SLIDE_V)), 'Table 11-6 variance contributions')
need(close(U, 6.575, 5e-4) and close(V, 7.884, 5e-4) and close(math.sqrt(V), 2.808, 5e-4), f'U_L/s2 {U} {V}')
z = (abs(U) - 0.5) / math.sqrt(V)
need(close((6.575 - 0.5) / 2.808, 2.163, 5e-4) and abs(z - c['answer']) <= c['tolerance'], f'marrow z {z}')
need(close(U, v['UL'], 1e-9) and close(V, v['s2UL'], 1e-9) and close(z, v['z'], 1e-9), 'marrow values')
true_rows = risk_rows(AUTO, ALLO)
diff = [(a[0], a[2], b[2], a[4], b[4]) for a, b in zip(true_rows, rows) if a != b]
need(diff == [(17, 17, 17, 13, 14), (24, 15, 16, 11, 11)], f'Table 11-6 risk-set slips {diff}')
_, Ut, Vt, Et = logrank(true_rows); zt = (abs(Ut) - 0.5) / math.sqrt(Vt)
need(close(Ut, v['exactRiskSets']['UL'], 1e-9) and close(zt, v['exactRiskSets']['z'], 1e-9), 'exact risk-set values')
need(zt > Z and z > Z, 'marrow decision')
need(prange(z) == ('0.02', '0.05') and v['Prange'] == '0.02 < P < 0.05', 'marrow P range')
print(f'marrow printed rows: U_L={U:.4f} s2={V:.4f} s={math.sqrt(V):.4f} z={z:.4f}; exact risk sets: U_L={Ut:.4f} s2={Vt:.4f} z={zt:.4f}; E_auto={Et:.3f}')
# Table 11-5 survival curves
A5 = km(AUTO); B5 = km(ALLO)
SLIDE_A5 = [0.909, 0.848, 0.817, 0.787, 0.757, 0.727, 0.697, 0.636, 0.605, 0.545, 0.514, 0.484, 0.420, 0.388, 0.323, 0.291, 0.145]
SLIDE_B5 = [0.952, 0.904, 0.857, 0.809, 0.762, 0.714, 0.666, 0.605]
sa = [r['t'] for r, s in zip(A5, SLIDE_A5) if not close(r['S'], s, 5e-4)]
sb = [r['t'] for r, s in zip(B5, SLIDE_B5) if not close(r['S'], s, 5e-4)]
need(sa == [3, 4, 5, 10, 14, 17] and sb == [2, 4, 12, 24], f'Table 11-5 rounding slips {sa} {sb}')

# ---- 6. R output
c = C['s26-marrow-routput']; v = c['values']
Rk = km(AUTO, z=stats.norm.ppf(0.975))
for r, p in zip(Rk, v['summaryPrinted']):
    need(r['t'] == p[0] and r['n'] == p[1] and r['d'] == p[2] and close(r['S'], p[3], 6e-4) and close(r['se'], p[4], 6e-5)
         and close(r['lo'], p[5], 6e-6) and close(min(1, r['hi']), p[6], 6e-4), f'summary(Fit) row {p[0]}')
for r, row in zip(Rk, c['table']['rows']):
    need(close(row[3], r['S'], 6e-4) and close(row[4], r['se'], 6e-5), f'R table row {row[0]}')
need(median(Rk) == 17 == c['answer'] and median(km(ALLO)) is None, 'R medians')
sd = v['survdiff']
need(sd['Observed'] == [26, 8] and close(Et, sd['Expected'][0], 0.05) and close(34 - Et, sd['Expected'][1], 0.05), 'survdiff expected')
need(close((26 - Et) ** 2 / Et, sd['OE2E'][0], 0.005) and close((8 - (34 - Et)) ** 2 / (34 - Et), sd['OE2E'][1], 0.005), 'survdiff (O-E)^2/E')
need(close(Ut ** 2 / Vt, sd['OE2V'][0], 0.005) and close(Ut ** 2 / Vt, sd['Chisq'], 0.05), 'survdiff chi-square = U_L^2/s2')
need(close((6.575 / 2.808) ** 2, 5.48, 0.005), 'lecture (U_L/s_UL)^2 = 5.48')
need(close(stats.chi2.sf(Ut ** 2 / Vt, 1), sd['p'], 0.005), 'survdiff p')

# ---- 7. original gait
c = C['s26-orig-gait-km']; G = km(c['values']['times'])
tab = {'rows': [r[:7] for r in c['table']['rows']]}
check_km_table(c['id'], tab, G, 3)
for r, row in zip(G, [x for x in c['table']['rows'] if x[2] != '—']):
    need(close(row[7], r['se'], 6e-4) and close(float(row[8].rstrip('*')), max(0, r['lo']), 6e-4) and close(float(row[9].rstrip('*')), min(1, r['hi']), 6e-4), f'gait CI t={r["t"]}')
need(median(G) == 10 == c['answer'] and close(G[2]['S'], 0.5, 1e-12), 'gait median at exactly 0.5')
need(next(r['t'] for r in G if r['S'] < 0.5) == 12, 'gait strict-inequality distractor')
need(list(median_ci(G)) == c['values']['medianCI'] == [10, 18], 'gait median CI')
print(f'gait: S={[round(r["S"], 4) for r in G]} median={median(G)} CI={median_ci(G)}')

# ---- 8. original mice log-rank
c = C['s26-orig-mice-logrank']; v = c['values']
mr = risk_rows(v['control'], v['drug']); mo, Um, Vm, Em = logrank(mr)
for r, row in zip(mo, c['table']['rows']):
    need(float(row[0]) == r[0] and list(row[1:7]) == list(r[1:7]) and all(close(a, b, 6e-4) for a, b in zip(row[7:], r[7:])), f'mice row t={row[0]}')
zm = (abs(Um) - 0.5) / math.sqrt(Vm)
need(close(Um, v['UL'], 1e-9) and close(Vm, v['s2UL'], 1e-9) and abs(zm - c['answer']) <= c['tolerance'], 'mice values')
need(zm < Z and prange(zm) == ('0.20', '0.50') and v['Prange'] == '0.20 < P < 0.50', 'mice decision and P range')
print(f'mice: U_L={Um:.4f} s2={Vm:.4f} z={zm:.4f} chi(no cc)={Um**2/Vm:.4f}')

# ---- steps and lookups
for c in d['cases']:
    cid = c['id']
    for i, st in enumerate(c['steps']):
        need(st.get('general') and st.get('work') and st.get('words'), f'{cid} step {i+1}: general/work/words')
        need(list(st).index('general') < list(st).index('work'), f'{cid} step {i+1}: general must come before work')
        if st.get('tableLookup'): check_lookup(f'{cid} step {i+1}', st['tableLookup'])
    if c['lookup'] is not None: check_lookup(cid, c['lookup'])
    need(c['module'] == 26 and c['tolerance'] > 0 and isinstance(c['answer'], (int, float)), f'{cid}: module/answer')
    if c['hypotheses']:
        need('same' in c['hypotheses']['nullWords'], f'{cid}: null hypothesis in words')
for cid in ['s26-plutonian-ci', 's26-marrow-logrank', 's26-orig-gait-km', 's26-orig-mice-logrank']:
    need(any(st.get('tableLookup') for st in C[cid]['steps']), f'{cid}: needs a tableLookup step')

# ---- SPEC validation
m = d['module']
need(m['id'] == 26 and m['count'] == 37 and [s['page'] for s in m['slides']] == list(range(1, 38)), 'slides 1..37')
need(m['date'] == '2026-11-30' and m['pdf'] == 'sources/session26.pdf' and m['pptx'] == 'sources/session26.pptx', 'module date/pdf/pptx')
need(len(list((ROOT / 'assets' / 'session26').glob('*.webp'))) == 37, 'webp count')
mids = {x['id'] for x in d['methods']}; cids = set(C)
for s in m['slides']:
    need(len(s['paragraphs']) == 3 and len(set(s['paragraphs'])) == 3, f'p{s["page"]}: 3 distinct paragraphs')
    need(s['topic'] in mids and s['case'] in (None, *cids), f'p{s["page"]}: topic/case')
    need(bool(s['equations']) == bool(s['symbols']), f'p{s["page"]}: symbols iff equations')
need(m['slides'][1]['core'] is False, 'p2 core false')
ids = [x['id'] for k in ('methods', 'cases', 'questions') for x in d[k]]
need(len(ids) == len(set(ids)), 'duplicate ids')
need(all(i.startswith('s26') for i in mids) and all(i.startswith('s26-') for i in cids), 'method/case prefixes')
need(3 <= len(d['methods']) <= 6 and 5 <= len(d['cases']) <= 8, 'method/case counts')
need(all(x['example'] in cids for x in d['methods']), 'method examples')
need(all(any(c['topic'] == x['id'] for c in d['cases']) for x in d['methods']), 'each method has a case')
qs = d['questions']
need(len(qs) == 40 and [q['id'] for q in qs] == [f'm2-s26-q{i:03d}' for i in range(1, 41)], '40 questions in order')
for q in qs:
    need(q['case'] in (None, *cids) and q['topic'] in mids and len(set(q['options'])) == 4 and q['correct'] in range(4) and q['module'] == 26, q['id'])
num = sum(q['case'] is not None for q in qs)
runs = max(len(list(g)) for _, g in itertools.groupby(q['correct'] for q in qs))
need(0.55 <= num / 40 <= 0.7 and runs <= 2, f'numeric share {num}/40, longest run of same key {runs}')
need(len({q['correct'] for q in qs}) == 4, 'all keys used')
# writing rules
prose = json.dumps(d, ensure_ascii=False)
for pat, why in [(r'\b[Yy]ou(r)?\b', 'reader address'), (r'\b[Ww]e\b', 'we'), (r"\b[Ll]et'?s\b", "let's"),
                 (r'\b[Pp]rofessor\b', 'professor'), (r'\b[Hh]e\b', 'he'), (r'\bpictur(e|es|ed)\b(?!\s+(a|an|the|\d))', 'picture as noun')]:
    hits = re.findall(r'.{0,30}' + pat + r'.{0,30}', prose)
    need(not hits, f'{why}: {hits[:3]}')
for c in d['cases']:
    if c['source'] == 'Original practice example':
        need(c['title'].startswith('Original practice example') and c['context'].startswith('Original practice example'), f'{c["id"]}: label original')

print('\n'.join(errs) if errs else f'PASS: {len(m["slides"])} slides, {len(d["methods"])} methods, {len(d["cases"])} cases, {len(qs)} questions ({num} numeric)')
sys.exit(1 if errs else 0)
