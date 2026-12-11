"""Check authoring/module2/session25.json (Kruskal-Wallis and Friedman).

Recomputes every case from its table with SciPy/NumPy, checks each printed cutoff against the
class tables (transcribed below from Chi_Squared_Table2.pdf, Friedman_ChiSquared_Table.pdf and
Session 25 page 11), and runs the SPEC validation list.
Run from the repo root:  python3 bme423/authoring/module2/check_session25.py
"""
import json, re, pathlib, sys
import numpy as np
from scipy import stats

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
d = json.loads((HERE / 'session25.json').read_text())
errs = []
def need(c, msg):
    if not c: errs.append(msg)
def close(a, b, t=1e-3):
    return abs(float(a) - float(b)) <= t

# printed class table values
CHI2 = {2: {'0.050': 5.991, '0.025': 7.378, '0.010': 9.210, '0.005': 10.597},
        4: {'0.050': 9.488, '0.025': 11.143, '0.010': 13.277, '0.005': 14.860}}
FRIEDMAN = {(3, 4): [(6.50, .042), (8.00, .005)], (3, 8): [(6.25, .047), (9.00, .010)],
            (4, 5): [(7.80, .049), (9.96, .009)]}

def kw_from_table(tab):
    cols = len(tab['headers']) // 2
    groups, ranks = [], []
    for c in range(cols):
        groups.append([r[2 * c] for r in tab['rows'] if r[2 * c] != ""])
        ranks.append([r[2 * c + 1] for r in tab['rows'] if r[2 * c + 1] != ""])
    return groups, ranks

def fr_from_table(tab):
    k = (len(tab['headers']) - 1) // 2
    M = [[r[1 + 2 * t] for t in range(k)] for r in tab['rows']]
    R = [[r[2 + 2 * t] for t in range(k)] for r in tab['rows']]
    return np.array(M, float), np.array(R, float)

for c in d['cases']:
    cid, v = c['id'], c['values']
    if 'groups' in v:  # Kruskal-Wallis
        groups, ranks = kw_from_table(c['table'])
        need(groups == v['groups'], f'{cid}: table groups differ from values')
        allv = np.concatenate([np.array(g, float) for g in groups]); N = len(allv)
        r = stats.rankdata(allv); split = np.cumsum([len(g) for g in groups])[:-1]
        R = np.split(r, split)
        for gi in range(len(groups)):
            need(np.allclose(R[gi], ranks[gi]), f'{cid}: printed ranks wrong in group {gi+1}')
        Rt = [x.sum() for x in R]; Rb = [x.mean() for x in R]
        D = sum(len(x) * (m - (N + 1) / 2) ** 2 for x, m in zip(R, Rb)); H = 12 * D / (N * (N + 1))
        _, cnt = np.unique(allv, return_counts=True); T = int(sum((t - 1) * t * (t + 1) for t in cnt))
        CF = 1 - T / (N * (N ** 2 - 1)); Hs = stats.kruskal(*groups).statistic
        need(close(Hs, H / CF, 1e-9), f'{cid}: own corrected H differs from scipy')
        need(all(close(a, b) for a, b in zip(Rt, v['Rt'])), f'{cid}: Rt')
        need(close(D, v['D']) and close(H, v['H']) and v['tieSum'] == T and close(CF, v['CF'], 1e-6), f'{cid}: D/H/ties/CF')
        need(close(Hs, v['Hcorrected']), f'{cid}: corrected H')
        nu = len(groups) - 1; crit = CHI2[nu]['0.050']
        need(v['nu'] == nu and v['critical'] == crit, f'{cid}: nu/critical')
        graded = Hs if c['answerName'].startswith('Corrected') else H
        need(abs(graded - c['answer']) <= c['tolerance'], f'{cid}: answer {c["answer"]} vs {graded}')
        cols = sorted(CHI2[nu].items(), key=lambda kv: kv[1])
        above = [float(a) for a, b in cols if Hs > b]
        print(f'{cid}: N={N} Rt={Rt} D={D:.4f} H={H:.4f} CF={CF:.5f} Hc={Hs:.4f} nu={nu} reject={Hs > crit} P<{min(above) if above else ">0.05"}')
        if 'Dslide' in v:  # slide used rounded mean ranks
            Ds = sum(len(x) * (m - (N + 1) / 2) ** 2 for x, m in zip(R, [round(m, 2) for m in Rb]))
            need(close(Ds, v['Dslide'], 0.005), f'{cid}: slide D with rounded means {Ds}')
    else:  # Friedman
        M, Rp = fr_from_table(c['table'])
        need(M.tolist() == np.array(v['matrix'], float).tolist(), f'{cid}: table matrix differs from values')
        n, k = M.shape
        r = np.array([stats.rankdata(row) for row in M])
        need(np.allclose(r, Rp), f'{cid}: printed within-subject ranks wrong')
        Rt = r.sum(0); S = ((Rt - n * (k + 1) / 2) ** 2).sum()
        chi = 12 * S / (n * k * (k + 1)); chi2 = 12 / (n * k * (k + 1)) * (Rt ** 2).sum() - 3 * n * (k + 1)
        need(close(chi, chi2, 1e-9), f'{cid}: S form and computing form disagree')
        T = 0
        for row in M:
            _, cnt = np.unique(row, return_counts=True); T += int(sum((t - 1) * t * (t + 1) for t in cnt))
        CF = 1 - T / (n * k * (k ** 2 - 1)); chic = chi / CF
        sp = stats.friedmanchisquare(*M.T).statistic  # scipy applies the same tie correction
        need(close(sp, chic, 1e-9), f'{cid}: corrected chi_r^2 differs from scipy')
        need(np.allclose(Rt, v['Rt']) and close(chi, v['chi2r']) and v['tieSum'] == T and close(CF, v['CF'], 1e-6) and close(chic, v['chi2rCorrected']), f'{cid}: values')
        graded = chic if c['answerName'].startswith('Corrected') else chi
        need(abs(graded - c['answer']) <= c['tolerance'], f'{cid}: answer {c["answer"]} vs {graded}')
        lk = c['lookup']
        if k >= 5 or (k == 4 and n > 8) or (k == 3 and n > 15):
            nu = k - 1
            need(lk['path'] == 'sources/tables/Chi_Squared_Table2.pdf' and lk['row'] == str(nu) and lk['value'] == CHI2[nu]['0.050'], f'{cid}: chi-square lookup')
            reject = chic > CHI2[nu]['0.050']
            print(f'{cid}: n={n} k={k} Rt={Rt.tolist()} chi_r2={chi:.4f} CF={CF:.4f} corrected={chic:.4f} chi-square nu={nu} reject={reject}')
        else:
            pr = FRIEDMAN[(k, n)]
            need(lk['printed'] == [list(x) for x in pr] and lk['value'] == pr[0][0] and lk['pValue'] == pr[0][1], f'{cid}: Friedman lookup {lk}')
            need(lk['row'] == f'n = {n}' and f'k = {k}' in lk['column'], f'{cid}: Friedman lookup row/column')
            if k == 4:
                need(lk['path'] == 'sources/session25.pdf' and lk['page'] == 11, f'{cid}: k = 4 P must cite page 11')
            reached = [p for cv, p in pr if chic >= cv - 1e-9]
            print(f'{cid}: n={n} k={k} Rt={Rt.tolist()} chi_r2={chi:.4f} CF={CF:.4f} corrected={chic:.4f} printed={pr} P<={min(reached) if reached else ">"+str(pr[0][1])}')
    # every step general before work, lookups in steps match class tables
    for i, st in enumerate(c['steps']):
        need(st.get('general') and st.get('work') and st.get('words'), f'{cid} step {i+1}: general/work/words')
        need(list(st).index('general') < list(st).index('work'), f'{cid} step {i+1}: general must come before work')
        tl = st.get('tableLookup')
        if tl:
            need(tl['path'].startswith('sources/tables/') and (ROOT / tl['path']).exists(), f'{cid} step {i+1}: table file')
            if 'Chi_Squared' in tl['path']:
                need(CHI2[int(tl['row'])][tl['column']] == tl['value'], f'{cid} step {i+1}: chi-square value')
                for col, val in tl.get('otherColumns', {}).items():
                    need(CHI2[int(tl['row'])][col] == val, f'{cid} step {i+1}: chi-square {col}')

# slide arithmetic
need(sum([(2-1)*2*3, (4-1)*4*5, (3-1)*3*4]) == 90, 'page 13 tie sum')
need(close(8 * ((9.25-12.5)**2 + (10.25-12.5)**2 + (18-12.5)**2), 367) and close(12*367/600, 7.34), 'page 18')
need(close(626.92 / (31*32/12), 7.58, 0.005), 'page 8 H')

# SPEC validation
m = d['module']
need(m['id'] == 25 and m['count'] == 21 and [s['page'] for s in m['slides']] == list(range(1, 22)), 'slides 1..21')
need(len(list((ROOT / 'assets' / 'session25').glob('*.webp'))) == 21, 'webp count')
mids = {x['id'] for x in d['methods']}; cids = {x['id'] for x in d['cases']}
for s in m['slides']:
    need(len(s['paragraphs']) == 3 and len(set(s['paragraphs'])) == 3, f'p{s["page"]}: 3 distinct paragraphs')
    need(s['topic'] in mids and s['case'] in (None, *cids), f'p{s["page"]}: topic/case')
ids = [x['id'] for k in ('methods', 'cases', 'questions') for x in d[k]]
need(len(ids) == len(set(ids)), 'duplicate ids')
need(all(i.startswith('s25') for i in mids) and all(i.startswith('s25-') for i in cids), 'method/case prefixes')
need(3 <= len(d['methods']) <= 6 and 5 <= len(d['cases']) <= 8, 'method/case counts')
need(all(x['example'] in cids for x in d['methods']), 'method examples')
need(all(any(c['topic'] == x['id'] for c in d['cases']) for x in d['methods']), 'each method has a case')
qs = d['questions']
need(len(qs) == 40 and [q['id'] for q in qs] == [f'm2-s25-q{i:03d}' for i in range(1, 41)], '40 questions in order')
for q in qs:
    need(q['case'] in (None, *cids) and q['topic'] in mids and len(set(q['options'])) == 4 and q['correct'] in range(4), q['id'])
num = sum(q['case'] is not None for q in qs)
runs = max(len(list(g)) for _, g in __import__('itertools').groupby(q['correct'] for q in qs))
need(0.55 <= num / 40 <= 0.7 and runs <= 2, f'numeric share {num}/40, longest run of same key {runs}')
# writing rules
prose = json.dumps(d, ensure_ascii=False)
for pat, why in [(r'\b[Yy]ou(r)?\b', 'reader address'), (r'\b[Ww]e\b', 'we'), (r"\b[Ll]et'?s\b", "let's"),
                 (r'\bprofessor\b', 'professor'), (r'\b[Hh]e\b', 'he'), (r'\bpictur(e|es|ed)\b(?!\s+(a|an|the|\d))', 'picture as noun')]:
    hits = re.findall(r'.{30}' + pat + r'.{30}', prose)
    need(not hits, f'{why}: {hits[:3]}')
for c in d['cases']:
    if c['source'] == 'Original practice example':
        need(c['title'].startswith('Original practice example') and c['context'].startswith('Original practice example'), f'{c["id"]}: label original')

print('\n'.join(errs) if errs else f'PASS: {len(m["slides"])} slides, {len(d["methods"])} methods, {len(d["cases"])} cases, {len(qs)} questions ({num} numeric)')
sys.exit(1 if errs else 0)
