"""Independent check of part_b.json (Module III neuroscience practice, part B).
Recomputes every case value, answer and quiz option from the raw data with NumPy/SciPy, checks the
printed cutoffs, ids, quiz structure and the wording rules.
Run: /Users/jordanlopez/fsl/bin/python3 authoring/m3/neuro/check_part_b.py   (exits 0 when all checks pass)"""
import json, os, re, sys
from collections import defaultdict
import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
NEURO = os.path.join(HERE, '..', '..', 'module2', 'neuro')
D = json.load(open(os.path.join(HERE, 'part_b.json')))
bad = []


def ok(cond, msg):
    if not cond:
        bad.append(msg)


def close(a, b, rel=1e-6, ab=1e-9):
    return abs(float(a) - float(b)) <= max(ab, rel * max(abs(float(a)), abs(float(b))))


def shown(x, s, d):
    """the number x printed with d decimals (or as an integer) appears in string s"""
    cands = {('%.' + str(d) + 'f') % x, (('%.' + str(d) + 'f') % x).rstrip('0').rstrip('.')}
    return any(re.search(r'(?<![\d.])' + re.escape(c) + r'(?![\d])', s) for c in cands)


# ---------------------------------------------------------------- printed tables (as recorded in the existing packs)
INF = {'0.50': 0.6745, '0.20': 1.2816, '0.10': 1.6449, '0.05': 1.9600, '0.02': 2.3263, '0.01': 2.5758, '0.005': 2.8070, '0.002': 3.0902, '0.001': 3.2905}
CHI = {2: {'0.050': 5.991, '0.025': 7.378, '0.010': 9.210, '0.005': 10.597}, 3: {'0.050': 7.815, '0.025': 9.348, '0.010': 11.345, '0.005': 12.838},
       19: {'0.050': 30.144}, 9: {'0.050': 16.919}}
FRIED = {(3, 8): [(6.25, .047), (9.00, .010)], (3, 9): [(6.22, .048), (8.67, .010)], (3, 10): [(6.20, .046), (8.60, .012)], (4, 6): [(7.60, .043), (10.20, .010)]}
T23 = {'0.50': 0.685, '0.20': 1.319, '0.05': 2.069}
for col, v in INF.items():
    ok(abs(v - stats.norm.ppf(1 - float(col) / 2)) < 6e-5, 'infinity row ' + col)
for df, row in CHI.items():
    for col, v in row.items():
        ok(abs(v - stats.chi2.isf(float(col), df)) < 6e-4, 'chi-square df %d col %s' % (df, col))
for col, v in T23.items():
    ok(round(stats.t.isf(float(col) / 2, 23), 3) == v, 't row 23 col ' + col)


def friedman_exactP(k, n, stat):
    """exact P of chi_r^2 >= stat under H0 (no ties), by enumerating rank sums with a DP over subjects"""
    import itertools
    perms = list(itertools.permutations(range(1, k + 1)))
    dist = {tuple([0] * k): 1}
    for _ in range(n):
        nd = defaultdict(int)
        for key, c in dist.items():
            for p in perms:
                nd[tuple(a + b for a, b in zip(key, p))] += c
        dist = nd
    tot = len(perms) ** n
    hits = sum(c for key, c in dist.items() if 12 / (n * k * (k + 1)) * sum(r * r for r in key) - 3 * n * (k + 1) >= stat - 1e-9)
    return hits / tot


# the printed P values are the exact tail probabilities, to the printed 3 decimals. One printed entry is known not to
# match (k = 3, n = 9: 8.67 is printed with P = .010, its exact P is .006). No case uses that row; it is listed in notes.
KNOWN_TABLE_SLIPS = {(3, 9, 8.67)}
for (k, n), pr in FRIED.items():
    for v, p in pr:
        ex = friedman_exactP(k, n, v)
        if (k, n, v) in KNOWN_TABLE_SLIPS:
            ok(abs(ex - 0.006) < 0.0005, 'known Friedman slip changed')
            print('note: printed Friedman entry k=%d n=%d %.2f (P = %.3f) has exact P = %.4f; not used by any case' % (k, n, v, p, ex))
        else:
            ok(abs(ex - p) < 0.0015, 'Friedman table k=%d n=%d value %s P %s vs exact %.4f' % (k, n, v, p, ex))

# ---------------------------------------------------------------- structure, ids, ref key sets
REF, METHODS = {}, {}
for s in (23, 24, 25, 26):
    r = json.load(open(os.path.join(NEURO, 'ref', 'session%d.json' % s)))
    for m in r['methods']:
        METHODS[m['id']] = s
    for rc in r['cases']:
        prev = REF.get(rc['topic'])
        REF[rc['topic']] = (set(rc), len(rc['steps']) if prev is None else min(prev[1], len(rc['steps'])))
cases = {c['id']: c for c in D['cases']}
ok(len(D['cases']) == 9 and len(cases) == 9, 'nine unique cases')
ok([c['id'] for c in D['cases']] == ['m3n-b%02d' % i for i in range(1, 10)], 'case ids m3n-b01..09')
ok([q['id'] for q in D['questions']] == ['m3n-qb%02d' % i for i in range(1, 10)], 'question ids m3n-qb01..09')
want = {'s24mwnormal': 2, 's24wnormal': 1, 's25kwties': 1, 's25friedtable': 2, 's26median': 1, 's26logrank': 1, 's23sensspec': 1}
got = defaultdict(int)
for c in D['cases']:
    got[c['topic']] += 1
    ok(c['topic'] in METHODS and c['module'] == METHODS[c['topic']], c['id'] + ' topic/module')
    keys, nsteps = REF[c['topic']]
    ok(keys <= set(c), c['id'] + ' missing ref keys ' + str(keys - set(c)))
    ok(len(c['steps']) >= nsteps, c['id'] + ' fewer steps than ref')
    ok(c['source'].startswith('Original') and 'practice' in c['source'], c['id'] + ' source label')
    ok(abs(c['tolerance'] - max(0.001, 0.005 * abs(c['answer']))) < 1e-6 or c['topic'] == 's26median', c['id'] + ' tolerance')
    for s in c['steps']:
        ok(s['title'] and s['general'] and s['work'] and s['words'], c['id'] + ' empty step part')
    hdr = ' '.join(c['table']['headers']).lower()
    ok('rank' not in hdr and 'ŝ' not in hdr and 'e_i' not in hdr, c['id'] + ' table shows solution columns')
    qtext = c['context'] + ' ' + ' '.join(c['tasks'])
    ok(not re.search(r'\bMann\b|Whitney|Wilcoxon|Kruskal|Friedman|log-rank|logrank|signed-rank|rank-sum', qtext, re.I), c['id'] + ' question names the test')
ok(dict(got) == want, 'topic counts ' + str(dict(got)))


def col(c, j):
    return [r[j] for r in c['table']['rows'] if r[j] != '']


def stepwork(c):
    return ' '.join(w for s in c['steps'] for w in s['work'])


def bracket(z):
    cols = list(INF)
    for a, b in zip(cols, cols[1:]):
        if INF[a] < z < INF[b]:
            return '%s < P < %s' % (b, a)
    return 'P < 0.001' if z > INF['0.001'] else 'P > 0.50'


EXP = {}  # case id -> dict of independently recomputed numbers used by the quiz checks


def chk_vals(c, exp):
    v = c['values']
    for k, x in exp.items():
        ok(k in v, '%s values missing %s' % (c['id'], k))
        if k not in v:
            continue
        if isinstance(x, (list, tuple)):
            ok(len(v[k]) == len(x) and all((close(a, b) if isinstance(b, (int, float)) and not isinstance(b, bool) else a == b) for a, b in zip(v[k], x)), '%s values %s' % (c['id'], k))
        elif isinstance(x, (bool, str)):
            ok(v[k] == x, '%s values %s %r vs %r' % (c['id'], k, v[k], x))
        else:
            ok(close(v[k], x, 1e-6), '%s values %s %r vs %r' % (c['id'], k, v[k], x))


# ---------------------------------------------------------------- Mann-Whitney (+ unpaired t)
def mw_case(c, key_small, key_big):
    v = c['values']
    small, big = col(c, 0), col(c, 1)
    if len(small) > len(big):
        small, big = big, small
    ok(v[key_small] == small and v[key_big] == big, c['id'] + ' table vs values')
    nS, nB = len(small), len(big); N = nS + nB
    x = np.r_[small, big]; r = stats.rankdata(x); T = r[:nS].sum(); mu = nS * (N + 1) / 2
    _, cnt = np.unique(x, return_counts=True); ts = int(((cnt - 1) * cnt * (cnt + 1)).sum())
    sig = np.sqrt(nS * nB * (N + 1) / 12 - nS * nB / (12 * N * (N - 1)) * ts)
    z = (abs(T - mu) - .5) / sig
    # SciPy's asymptotic Mann-Whitney (continuity and tie corrected) must give the same z
    p = stats.mannwhitneyu(small, big, method='asymptotic', use_continuity=True).pvalue
    ok(close(stats.norm.isf(p / 2), z, 1e-6), c['id'] + ' z vs SciPy mannwhitneyu')
    # exact permutation P over the average ranks, DP over doubled ranks
    r2 = np.round(r * 2).astype(int); dp = [defaultdict(int) for _ in range(nS + 1)]; dp[0][0] = 1
    for val in r2:
        for k in range(nS - 1, -1, -1):
            for s_, cc in list(dp[k].items()):
                dp[k + 1][s_ + val] += cc
    tot = sum(dp[nS].values()); T2, mu2 = int(r2[:nS].sum()), nS * (N + 1)
    exactP = sum(cc for s_, cc in dp[nS].items() if abs(s_ - mu2) >= abs(T2 - mu2)) / tot
    exp = {'nS': nS, 'nB': nB, 'N': N, 'T': T, 'muT': mu, 'tieSum': ts, 'varianceNoTies': nS * nB * (N + 1) / 12, 'sigmaTNoTies': np.sqrt(nS * nB * (N + 1) / 12),
           'sigmaT': sig, 'zT': z, 'critical': 1.96, 'exactP': exactP, 'reject': bool(z > 1.96), 'Prange': bracket(z)}
    chk_vals(c, exp)
    ok(close(c['answer'], z, 1e-5), c['id'] + ' answer')
    W = stepwork(c)
    ok(shown(T, W, 2) and shown(sig, W, 4) and shown(z, W, 5) and '12N(N-1)' in ' '.join(g for s in c['steps'] for g in s['general']), c['id'] + ' work lines show T, sigma_T, z_T and 12N(N-1)')
    ok(bracket(z).replace(' ', '') in W and bracket(z) in c['conclusion'], c['id'] + ' P range in work and conclusion')
    return dict(T=T, mu=mu, sig=sig, z=z, N=N, nS=nS, nB=nB, small=small, big=big)


e = mw_case(cases['m3n-b01'], 'musicians', 'nonMusicians')
x1, x2 = np.array(e['small'], float), np.array(e['big'], float)
tt = stats.ttest_ind(x1, x2, equal_var=True)
sp2 = ((len(x1) - 1) * x1.var(ddof=1) + (len(x2) - 1) * x2.var(ddof=1)) / (len(x1) + len(x2) - 2)
chk_vals(cases['m3n-b01'], {'mean1': x1.mean(), 'mean2': x2.mean(), 'var1': x1.var(ddof=1), 'var2': x2.var(ddof=1), 's2pooled': sp2, 'spooled': np.sqrt(sp2), 't': tt.statistic, 'df': 23,
                            'tCritical': T23['0.05'], 'tReject': bool(abs(tt.statistic) > T23['0.05'])})
ok(T23['0.50'] < abs(tt.statistic) < T23['0.20'] and cases['m3n-b01']['values']['tPrange'] == '0.20 < P < 0.50', 'b01 t bracket')
ok(shown(abs(tt.statistic), stepwork(cases['m3n-b01']), 4), 'b01 t shown')
e['t'] = tt.statistic; e['m1'], e['m2'], e['sp'] = x1.mean(), x2.mean(), np.sqrt(sp2); e['v1'], e['v2'], e['sp2'] = x1.var(ddof=1), x2.var(ddof=1), sp2
EXP['m3n-b01'] = e
EXP['m3n-b02'] = mw_case(cases['m3n-b02'], 'phoneOutside', 'phoneInBedroom')

# ---------------------------------------------------------------- Wilcoxon signed-rank
c = cases['m3n-b03']; v = c['values']
before, after = [r[1] for r in c['table']['rows']], [r[2] for r in c['table']['rows']]
ok(v['before'] == before and v['after'] == after, 'b03 table vs values')
d = np.array(after, float) - np.array(before, float); dn = d[d != 0]; n = len(dn)
r = stats.rankdata(np.abs(dn)); Wst = float((np.sign(dn) * r).sum())
_, cnt = np.unique(np.abs(dn), return_counts=True); ts = int(((cnt - 1) * cnt * (cnt + 1)).sum())
sigW = np.sqrt(n * (n + 1) * (2 * n + 1) / 6 - ts / 12); zW = (abs(Wst) - .5) / sigW
# SciPy works on W+ (mean n(n+1)/4, sd sigma_W/2), so without its continuity correction its z equals |W|/sigma_W
pw = stats.wilcoxon(after, before, zero_method='wilcox', correction=False, method='approx').pvalue
ok(close(stats.norm.isf(pw / 2), abs(Wst) / sigW, 1e-6), 'b03 z vs SciPy wilcoxon')
chk_vals(c, {'differences': list(d), 'n': n, 'W': Wst, 'tieSum': ts, 'varianceNoTies': n * (n + 1) * (2 * n + 1) / 6, 'sigmaW': sigW, 'zW': zW, 'critical': 1.96,
             'exactNormalP': 2 * stats.norm.sf(zW), 'pairedT': stats.ttest_rel(after, before).statistic, 'reject': bool(zW > 1.96), 'Prange': bracket(zW)})
ok(close(c['answer'], zW, 1e-5) and shown(zW, stepwork(c), 5) and shown(sigW, stepwork(c), 4), 'b03 answer and work')
EXP['m3n-b03'] = dict(W=Wst, sig=sigW, z=zW, ts=ts, n=n)

# ---------------------------------------------------------------- Kruskal-Wallis with ties
c = cases['m3n-b04']; v = c['values']
G = [col(c, j) for j in range(3)]
ok(v['groups'] == G, 'b04 table vs values')
x = np.concatenate([np.array(g, float) for g in G]); N = len(x); rr = stats.rankdata(x)
idx = np.cumsum([0] + [len(g) for g in G]); Rt = [rr[idx[i]:idx[i + 1]].sum() for i in range(3)]
mr = [Rt[i] / len(G[i]) for i in range(3)]; Dk = sum(len(G[i]) * (mr[i] - (N + 1) / 2) ** 2 for i in range(3)); H = 12 * Dk / (N * (N + 1))
_, cnt = np.unique(x, return_counts=True); ts = int(((cnt - 1) * cnt * (cnt + 1)).sum()); CF = 1 - ts / (N * (N * N - 1))
Hk = stats.kruskal(*G).statistic
ok(close(Hk, H / CF, 1e-9), 'b04 H vs SciPy kruskal')
pr = '0.005 < P < 0.01' if CHI[2]['0.010'] < Hk < CHI[2]['0.005'] else '?'
chk_vals(c, {'n': [len(g) for g in G], 'N': N, 'Rt': Rt, 'meanRanks': mr, 'Rbar': (N + 1) / 2, 'D': Dk, 'H': H, 'tieSum': ts, 'CF': CF, 'Hcorrected': Hk, 'nu': 2, 'critical': CHI[2]['0.050'], 'Prange': pr})
ok(close(c['answer'], Hk, 1e-5) and shown(Hk, stepwork(c), 4) and shown(CF, stepwork(c), 5), 'b04 answer and work')
ok(c['lookup']['value'] == CHI[2]['0.050'] and all(abs(c['lookup']['otherColumns'][k] - CHI[2][k]) < 1e-9 for k in ('0.025', '0.010', '0.005')), 'b04 lookup')
EXP['m3n-b04'] = dict(H=Hk)


# ---------------------------------------------------------------- Friedman
def fried_case(c, k, n):
    v = c['values']; M = [r[1:] for r in c['table']['rows']]
    ok(v['matrix'] == M and len(M) == n and all(len(r) == k for r in M), c['id'] + ' table vs values')
    A = np.array(M, float); R = np.array([stats.rankdata(r) for r in A]); Rt = R.sum(0)
    chi = 12 / (n * k * (k + 1)) * (Rt ** 2).sum() - 3 * n * (k + 1)
    ts = 0
    for row in A:
        _, cnt = np.unique(row, return_counts=True); ts += int(((cnt - 1) * cnt * (cnt + 1)).sum())
    CF = 1 - ts / (n * k * (k * k - 1)); cc = chi / CF
    ok(close(stats.friedmanchisquare(*A.T).statistic, cc, 1e-9), c['id'] + ' chi_r vs SciPy friedmanchisquare')
    (c05, p05), (c01, p01) = FRIED[(k, n)]
    prange = 'P < %.3f' % p01 if cc > c01 else ('%.3f < P < %.3f' % (p01, p05) if cc >= c05 else 'P > %.3f' % p05)
    chk_vals(c, {'n': n, 'k': k, 'Rt': list(Rt), 'sumRt2': (Rt ** 2).sum(), 'chi2r': chi, 'tieSum': ts, 'CF': CF, 'chi2rCorrected': cc, 'Prange': prange})
    lk = c['lookup']
    ok(lk['value'] == c05 and lk['pValue'] == p05 and lk['printed'] == [[c05, p05], [c01, p01]], c['id'] + ' Friedman lookup')
    st = [s for s in c['steps'] if 'tableLookup' in s][0]['tableLookup']
    ok(st['value'] == c05 and st['printed'] == [[c05, p05], [c01, p01]], c['id'] + ' Friedman step lookup')
    ok(close(c['answer'], cc, 1e-5) and shown(cc, stepwork(c), 4), c['id'] + ' answer and work')
    ok(prange.replace('0.010 <', '0.010 <') in c['conclusion'] or prange in c['conclusion'], c['id'] + ' P range in conclusion')
    return dict(chi=chi, cc=cc, CF=CF, ts=ts, n=n, k=k, prange=prange)


EXP['m3n-b05'] = fried_case(cases['m3n-b05'], 4, 6)
ok(cases['m3n-b05']['values']['uncorrectedPrange'] == '0.010 < P < 0.043' and 7.60 <= EXP['m3n-b05']['chi'] < 10.20, 'b05 uncorrected range')
ok(EXP['m3n-b05']['ts'] > 0, 'b05 has ties within subjects')
EXP['m3n-b06'] = fried_case(cases['m3n-b06'], 3, 10)

# ---------------------------------------------------------------- Kaplan-Meier and median
c = cases['m3n-b07']; v = c['values']
times = [r[1] for r in c['table']['rows']]
ok(v['times'] == times, 'b07 table vs values')
obs = [(float(s.rstrip('+')), not s.endswith('+')) for s in times]
evt = sorted({t for t, e_ in obs if e_}); S = 1.0; ns, ds, Ss, Fs = [], [], [], []
for t in evt:
    nr = sum(1 for u, _ in obs if u >= t); dd = sum(1 for u, e_ in obs if u == t and e_)
    S *= 1 - dd / nr; ns.append(nr); ds.append(dd); Ss.append(S); Fs.append(1 - dd / nr)
med = next(t for t, s_ in zip(evt, Ss) if s_ <= 0.5)
chk_vals(c, {'t': evt, 'n': ns, 'd': ds, 'F': Fs, 'S': Ss, 'median': med})
ok(c['answer'] == med, 'b07 answer')
W = stepwork(c)
ok(all(shown(s_, W, 5) for s_ in Ss) and all(('n=%d,' % a) in W for a in ns), 'b07 survival table lines')
EXP['m3n-b07'] = dict(med=med, evt=evt, S=Ss)

# ---------------------------------------------------------------- log-rank
c = cases['m3n-b08']; v = c['values']
A, B = col(c, 0), col(c, 1)
ok(v['wildType'] == A and v['knockout'] == B, 'b08 table vs values')
a = [(float(s.rstrip('+')), not s.endswith('+')) for s in A]; b = [(float(s.rstrip('+')), not s.endswith('+')) for s in B]
U = V = Ex = 0.0
for t in sorted({u for u, e_ in a + b if e_}):
    n1 = sum(u >= t for u, _ in a); n2 = sum(u >= t for u, _ in b)
    d1 = sum(u == t and e_ for u, e_ in a); d2 = sum(u == t and e_ for u, e_ in b)
    nt, dt = n1 + n2, d1 + d2; Ex += n1 * dt / nt; U += d1 - n1 * dt / nt
    V += n1 * n2 * dt * (nt - dt) / (nt ** 2 * (nt - 1))
zL = (abs(U) - .5) / np.sqrt(V)
chk_vals(c, {'UL': U, 's2UL': V, 'sUL': np.sqrt(V), 'z': zL, 'expectedWildType': Ex, 'critical': 1.96, 'Prange': bracket(zL)})
ok(close(c['answer'], zL, 1e-5) and shown(zL, stepwork(c), 4) and shown(U, stepwork(c), 4) and zL < 1.96, 'b08 answer and work')
EXP['m3n-b08'] = dict(U=U, V=V, z=zL, E=Ex)

# ---------------------------------------------------------------- confusion matrix
c = cases['m3n-b09']; v = c['values']; rows = c['table']['rows']
TN, FP, FN, TP = rows[0][1], rows[0][2], rows[1][1], rows[1][2]
ok(rows[0][3] == TN + FP and rows[1][3] == FN + TP and rows[2][1:] == [TN + FN, FP + TP, TN + FP + FN + TP], 'b09 totals')
nn = TN + FP + FN + TP
chk_vals(c, {'TN': TN, 'FP': FP, 'FN': FN, 'TP': TP, 'n': nn, 'accuracy': (TP + TN) / nn, 'errorRate': (FP + FN) / nn, 'sensitivity': TP / (TP + FN), 'specificity': TN / (TN + FP)})
ok(close(c['answer'], TP / (TP + FN), 1e-5), 'b09 answer')
EXP['m3n-b09'] = dict(acc=(TP + TN) / nn, sens=TP / (TP + FN), spec=TN / (TN + FP), ppv=TP / (TP + FP))

# ---------------------------------------------------------------- Normal lookups
for c in D['cases']:
    for lk in [c['lookup']] + [s['tableLookup'] for s in c['steps'] if 'tableLookup' in s]:
        if lk and lk.get('row') == '∞':
            ok(lk['page'] == 2 and abs(lk['value'] - INF[lk['column']]) < 1e-9, c['id'] + ' infinity lookup')
        if lk and lk.get('row') == '23':
            ok(lk['page'] == 1 and lk['value'] == T23[lk['column']], c['id'] + ' t row 23 lookup')
    for s in c['steps']:
        for m in re.finditer(r't_\{([\d.]+)\}\(\\infty\)=([\d.]+)', ' '.join(s['work'])):
            ok(abs(INF[m.group(1)] - float(m.group(2))) < 1e-9, c['id'] + ' infinity value in work ' + m.group(0))
        for m in re.finditer(r'\\chi\^2_\{([\d.]+)\}\((\d+)\)=([\d.]+)', ' '.join(s['work'])):
            col_ = '%.3f' % float(m.group(1))
            ok(abs(CHI[int(m.group(2))][col_] - float(m.group(3))) < 1e-9, c['id'] + ' chi value in work ' + m.group(0))

# ---------------------------------------------------------------- quiz questions
def opt_num(o):
    m = re.search(r'-?\d+(?:\.\d+)?', o)
    return float(m.group(0)) if m else None


def has(q, val, d):
    return any(shown(val, o, d) for o in q['options'])


Q = {q['id']: q for q in D['questions']}
for i, q in enumerate(D['questions']):
    cid = 'm3n-b%02d' % (i + 1)
    ok(q['case'] == cid and q['topic'] == cases[cid]['topic'] and q['module'] == cases[cid]['module'], q['id'] + ' case/topic/module')
    ok(len(q['options']) == 4 and len(set(q['options'])) == 4 and q['correct'] in range(4), q['id'] + ' four distinct options, one correct')
    ok(1 <= len(re.findall(r'[.!?](\s|$)', q['why'])) <= 3, q['id'] + ' why has 1 to 3 sentences')
ok(len({q['correct'] for q in D['questions']}) >= 3, 'correct index varies')

e = EXP['m3n-b01']; q = Q['m3n-qb01']; dm = e['m1'] - e['m2']
ok(shown(abs(e['t']), q['options'][q['correct']], 4), 'qb01 correct')
for wv in (dm / e['sp'], dm / np.sqrt(e['v1'] + e['v2']), dm / (e['sp2'] * np.sqrt(1 / 11 + 1 / 14))):
    ok(has(q, abs(wv), 4), 'qb01 distractor %.4f' % abs(wv))
e = EXP['m3n-b02']; q = Q['m3n-qb02']
ok(shown(e['z'], q['options'][q['correct']], 5), 'qb02 correct')
for wv in (abs(e['T'] - e['mu']) / e['sig'], (abs(e['T'] - e['mu']) - .5) / np.sqrt(e['nS'] * e['nB'] * (e['N'] + 1) / 12), (abs(e['T'] - e['nB'] * (e['N'] + 1) / 2) - .5) / e['sig']):
    ok(has(q, wv, 5), 'qb02 distractor %.5f' % wv)
e = EXP['m3n-b03']; q = Q['m3n-qb03']
ok(shown(e['z'], q['options'][q['correct']], 5), 'qb03 correct')
for wv in ((abs(e['W']) - .5) / np.sqrt(12 * 13 * 25 / 6 - e['ts'] / 12), (abs(e['W']) - .5) / np.sqrt(11 * 12 * 23 / 6), abs(e['W']) / e['sig']):
    ok(has(q, wv, 5), 'qb03 distractor %.5f' % wv)
q = Q['m3n-qb04']; H = EXP['m3n-b04']['H']
ok('0.005 < P < 0.01' in q['options'][q['correct']] and '\\nu=2' in q['options'][q['correct']] and CHI[2]['0.010'] < H < CHI[2]['0.005'], 'qb04 correct')
ok(CHI[3]['0.025'] < H < CHI[3]['0.010'] and '0.01 < P < 0.025' in q['options'][1] and H < CHI[19]['0.050'], 'qb04 distractors')
e = EXP['m3n-b05']; q = Q['m3n-qb05']
ok(shown(e['cc'], q['options'][q['correct']], 4), 'qb05 correct')
for wv in (e['chi'] * e['CF'], e['chi'] / (1 - e['ts'] / (24 * (24 ** 2 - 1))), e['chi']):
    ok(has(q, wv, 4), 'qb05 distractor %.4f' % wv)
e = EXP['m3n-b06']; q = Q['m3n-qb06']
ok('0.012 < P < 0.046' in q['options'][q['correct']] and e['prange'] == '0.012 < P < 0.046', 'qb06 correct')
ok(CHI[2]['0.025'] < e['cc'] < CHI[2]['0.010'] and e['cc'] < CHI[9]['0.050'], 'qb06 distractors from chi-square rows')
e = EXP['m3n-b07']; q = Q['m3n-qb07']; im = e['evt'].index(e['med'])
ok(opt_num(q['options'][q['correct']]) == e['med'], 'qb07 correct')
ok(has(q, e['evt'][im - 1], 0) and has(q, (e['evt'][im - 1] + e['med']) / 2, 1), 'qb07 distractors')
raw = sorted(float(s.rstrip('+')) for s in cases['m3n-b07']['values']['times'])
ok(raw[len(raw) // 2] == e['evt'][im - 1], 'qb07 middle listed time')
e = EXP['m3n-b08']; q = Q['m3n-qb08']
ok(shown(e['z'], q['options'][q['correct']], 4), 'qb08 correct')
for wv in (abs(e['U']) / np.sqrt(e['V']), (abs(e['U']) - .5) / e['V'], (abs(e['U']) - .5) / np.sqrt(e['E'])):
    ok(has(q, wv, 4), 'qb08 distractor %.4f' % wv)
e = EXP['m3n-b09']; q = Q['m3n-qb09']
ok(shown(e['sens'], q['options'][q['correct']], 5), 'qb09 correct')
ok(has(q, e['acc'], 3) and has(q, e['spec'], 5) and has(q, e['ppv'], 5), 'qb09 distractors')

# ---------------------------------------------------------------- wording rules
BANNED = [r'\byou\b', r'\byour\b', r'\bwe\b', r'\bus\b', r"\blet'?s\b", r'\bprofessor\b', r'\blecture', r'\bslides?\b', r'\bclass\b', r'\bsession\b', r'\bpdf\b', r'\.pdf', r'\bpage\b', r'\bfiles?\b',
          r'\bsimply\b', r'\bjust\b', r'note that', r'recall that', r'it is important', r'\bthus\b', r'\bhence\b', r'make sure', r'be careful', r"don'?t forget"]
IMPERATIVE = re.compile(r'(?:^|[.!?]\s+)(Start|Open|Use|Rank|Compute|Remember|Note|Look|Find|Read|Check|Compare|Add|Divide|Subtract|Multiply|Take|Write|Draw)\b')


def prose(where, s, colon=True, imperative=True):
    low = s.lower()
    for b in BANNED:
        ok(not re.search(b, low), '%s banned %s :: %s' % (where, b, s[:80]))
    ok(not re.search(r'\bpictures?\b(?!\s+(a|an|the|\d))', low) and 'pictured' not in low, where + ' picture as a noun')
    if imperative:
        ok(not IMPERATIVE.search(re.sub(r'\\\(.*?\\\)', 'x', s)), where + ' imperative sentence :: ' + s[:80])
    if colon:
        ok(not re.search(r'[:;]', re.sub(r'\\\(.*?\\\)', '', s)), where + ' colon or semicolon')


for c in D['cases']:
    for i, s in enumerate(c['steps']):
        prose('%s step %d words' % (c['id'], i), s['words'])
        prose('%s step %d title' % (c['id'], i), s['title'], colon=False, imperative=False)  # step names, as in the existing packs
    prose(c['id'] + ' conclusion', c['conclusion'])
    if c['hypotheses']:
        prose(c['id'] + ' nullWords', c['hypotheses']['nullWords']); prose(c['id'] + ' alternativeWords', c['hypotheses']['alternativeWords'])
    for k in ('context', 'title'):
        ok(not re.search(r'\bpictures?\b(?!\s+(a|an|the))', c[k].lower()), c['id'] + ' picture in ' + k)
        ok(not re.search(r'professor|lecture|slide|session|\.pdf', c[k].lower()), c['id'] + ' meta reference in ' + k)
for q in D['questions']:
    prose(q['id'] + ' why', q['why'], colon=False)
    prose(q['id'] + ' stem', q['stem'], colon=False)

if bad:
    print('\n'.join('FAIL ' + b for b in bad)); print('%d problems' % len(bad)); sys.exit(1)
print('part_b.json OK: 9 cases and 9 questions recomputed, printed cutoffs and wording checked')
