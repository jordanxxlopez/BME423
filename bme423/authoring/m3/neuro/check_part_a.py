"""Independent check of authoring/m3/neuro/part_a.json.

Recomputes every `values` entry, every answer and every quiz option from the raw data in each
case (table rows, or rData for the R-output case) with NumPy/SciPy/statsmodels, refits the
regression to confirm the printed R output, checks every cutoff against the printed class
tables, re-evaluates the arithmetic of every work line, and checks ids, keys, topics, the
one-correct-option rule and the wording rules. Exits 0 only if everything agrees.
Run: /Users/jordanlopez/fsl/bin/python3 authoring/m3/neuro/check_part_a.py
"""
import json, math, os, re, sys
import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
D = json.load(open(os.path.join(HERE, 'part_a.json'), encoding='utf-8'))
REFDIR = os.path.join(ROOT, 'authoring', 'module2', 'neuro', 'ref')
errors, counts = [], {'work': 0, 'options': 0}


def err(*a): errors.append(' '.join(str(x) for x in a))
def need(cond, *a):
    if not cond: err(*a)
def close(a, b, rel=1e-9, ab=1e-9): return abs(a - b) <= max(ab, rel * max(abs(a), abs(b)))


# ---------------------------------------------------------------- printed class tables
T_ROWS = set(range(1, 41)) | {42, 44, 46} | set(range(48, 81, 2)) | {90, 100, 120, 140, 160, 180, 200}
T_COLS = ['0.50', '0.20', '0.10', '0.05', '0.02', '0.01', '0.005', '0.002', '0.001']
T_INF = {'0.05': 1.96, '0.01': 2.5758}           # infinity row as recorded in statistical-table-reference.json
F_TABLE = {(2, 10): (4.10, 7.56), (3, 26): (2.98, 4.64)}  # (lightface 0.05, boldface 0.01), rows used by the existing packs
CHI1 = {'0.10': 2.706, '0.05': 3.841, '0.025': 5.024, '0.01': 6.635, '0.005': 7.879}


def printed_t(alpha, df):
    if df == 'inf': return T_INF[f'{float(alpha):.2f}']
    need(int(df) in T_ROWS, f't row {df} is not printed')
    return round(float(stats.t.ppf(1 - float(alpha) / 2, int(df))), 3)


ref_json = json.load(open(os.path.join(ROOT, 'statistical-table-reference.json'), encoding='utf-8'))
for row, cols in ref_json['t']['rows'].items():
    for col, val in cols.items():
        if row != 'infinity': need(abs(printed_t(col, int(row)) - val) < 1e-9, 'printed t helper disagrees with reference json', row, col)
        else: need(T_INF[col] == val, 'infinity row', col)
for (dn, dd), (f05, f01) in F_TABLE.items():
    need(abs(stats.f.ppf(.95, dn, dd) - f05) < 0.006 and abs(stats.f.ppf(.99, dn, dd) - f01) < 0.006, 'F table', dn, dd)
for a, v in CHI1.items():
    need(abs(stats.chi2.ppf(1 - float(a), 1) - v) < 0.0006, 'chi-square table', a)


def check_work_cutoffs(cid, steps):
    """Every cutoff written in a work line must be the printed one."""
    for s in steps:
        for w in s.get('work', []):
            for a, df, v in re.findall(r't_\{([0-9.]+)\}\((\d+)\)=([0-9.]+)', w):
                need(abs(printed_t(a, int(df)) - float(v)) < 1e-9, cid, f'work cutoff t_{a}({df})={v}')
            for a, v in re.findall(r't_\{([0-9.]+)\}\(\\infty\)=([0-9.]+)', w):
                need(abs(T_INF[f'{float(a):.2f}'] - float(v)) < 1e-9, cid, 'infinity cutoff', v)
            for a, n1, n2, v in re.findall(r'F_\{([0-9.]+)\}\((\d+),(\d+)\)=([0-9.]+)', w):
                need(abs(F_TABLE[(int(n1), int(n2))][0 if a == '0.05' else 1] - float(v)) < 1e-9, cid, f'F cutoff {w}')
            for a, v in re.findall(r'\\chi\^2_\{([0-9.]+)\}\(1\)=([0-9.]+)', w):
                need(abs(CHI1[a] - float(v)) < 1e-9, cid, f'chi cutoff {w}')


def check_tlookup(cid, lk, df, col='0.05', approx=False):
    need(lk['path'] == 'sources/tables/t_table.pdf' and lk['column'] == col, cid, 'lookup path/column', lk)
    if approx:
        need(lk['row'] == 'infinity' and lk['page'] == 2 and lk['approximation'] is True and lk['actualDf'] == df and lk['value'] == T_INF[col], cid, 'infinity lookup', lk)
        need(abs(stats.t.ppf(1 - float(col) / 2, df) - lk['value']) < 0.005, cid, 'infinity row too far from exact t')
    else:
        need(lk['row'] == str(df) and lk['actualDf'] == df and lk['approximation'] is False and lk['page'] == (1 if df <= 46 else 2), cid, 't lookup row', lk)
        need(abs(lk['value'] - printed_t(col, df)) < 1e-9, cid, 't lookup value', lk)


# ---------------------------------------------------------------- generic work-line arithmetic
def _replace_cmd(s, cmd, fn):
    while True:
        i = s.find(cmd + '{')
        if i < 0: return s
        j, depth, k = i + len(cmd), 0, i + len(cmd)
        args = []
        while len(args) < (2 if cmd == '\\frac' else 1):
            if k >= len(s) or s[k] != '{': return None
            depth, start = 0, k
            while True:
                if s[k] == '{': depth += 1
                elif s[k] == '}':
                    depth -= 1
                    if depth == 0: break
                k += 1
                if k >= len(s): return None
            args.append(s[start + 1:k]); k += 1
        s = s[:i] + fn(*args) + s[k:]


def to_py(seg):
    s = seg.replace('\\left', '').replace('\\right', '').replace('\\cdot', '*').replace('\\times', '*')
    s = s.replace('\\,', '').replace('\\ ', '').replace(' ', '').replace('\\frac12', '(1/2)')
    s = _replace_cmd(s, '\\frac', lambda a, b: f'(({a})/({b}))')
    if s is None: return None
    s = _replace_cmd(s, '\\sqrt', lambda a: f'sqrt({a})')
    if s is None: return None
    s = re.sub(r'\^\{([^{}]+)\}', r'**(\1)', s).replace('^', '**')
    s = re.sub(r'\|([^|]+)\|', r'abs(\1)', s)
    s = s.replace('[', '(').replace(']', ')').replace('{', '(').replace('}', ')')
    if not s or re.search(r'[^0-9.+\-*/()a-z]', s) or re.sub(r'sqrt|abs', '', s).strip('0123456789.+-*/()') != '' and re.search(r'[a-z]', re.sub(r'sqrt|abs', '', s)):
        return None
    s = re.sub(r'\)(?=[\d(a-z])', ')*', s)
    s = re.sub(r'(\d)(?=\(|sqrt|abs)', r'\1*', s)
    if not re.search(r'\d', s): return None
    try:
        return float(eval(s, {'__builtins__': {}}, {'sqrt': math.sqrt, 'abs': abs}))
    except Exception:
        return None


def decimals(seg):
    m = re.fullmatch(r'-?\d+(?:\.(\d+))?', seg.strip())
    return (len(m.group(1)) if m.group(1) else 0) if m else None


def check_line(cid, line):
    pm = re.fullmatch(r'(.+)\\pm(.+)=\[(.+),\\ (.+)\]', line)
    if pm:
        c, h = to_py(pm.group(1)), to_py(pm.group(2)); lo, hi = float(pm.group(3)), float(pm.group(4))
        need(c is not None and h is not None and close(c - h, lo, 1e-4, 1e-5) and close(c + h, hi, 1e-4, 1e-5), cid, 'pm line', line)
        counts['work'] += 1
        return
    for part in re.split(r',\\quad|\\quad|,\\ |<|>|\\Rightarrow|\\approx', line):
        segs = part.split('=')
        for x, y in zip(segs, segs[1:]):
            a, b = to_py(x), to_py(y)
            if a is None or b is None: continue
            dec = decimals(y)
            tol = max(1e-4 * abs(b), 0.6 * 10 ** (-dec) if dec is not None else 1e-9, 1e-9)
            counts['work'] += 1
            need(abs(a - b) <= tol, cid, 'work arithmetic', line, f'({a} vs {b})')


# ---------------------------------------------------------------- per-topic recomputation
def cmp_values(cid, got, exp):
    need(set(got) == set(exp), cid, 'values keys differ', set(got) ^ set(exp))
    for k, e in exp.items():
        gv = got.get(k)
        if isinstance(e, bool): need(gv is e, cid, 'values', k, gv, e)
        elif isinstance(e, str): need(gv == e, cid, 'values', k, gv, e)
        elif isinstance(e, (list, tuple, np.ndarray)):
            fe = np.array(e, float).ravel(); fg = np.array(gv, float).ravel() if gv is not None else None
            need(fg is not None and fg.shape == fe.shape and np.allclose(fg, fe, rtol=1e-9, atol=1e-9), cid, 'values', k, gv, list(fe))
        else: need(gv is not None and close(float(gv), float(e)), cid, 'values', k, gv, e)


def two_means(c):
    (g1, n1, x1, s1), (g2, n2, x2, s2) = c['table']['rows']
    df = n1 + n2 - 2
    sp = ((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / df
    se = math.sqrt(sp / n1 + sp / n2); d = x1 - x2
    approx = df > 200
    tc = 1.96 if approx else printed_t('0.05', df)
    check_tlookup(c['id'], c['lookup'], df, '0.05', approx)
    st = [s for s in c['steps'] if 'tableLookup' in s]
    need(len(st) == 1 and st[0]['tableLookup'] == c['lookup'], c['id'], 'step tableLookup differs from case lookup')
    L, U = d - tc * se, d + tc * se
    exp = dict(n1=n1, n2=n2, x1=x1, x2=x2, s1=s1, s2=s2, confidence=0.95, df=df, variance=sp, se=se, critical=tc, difference=d,
               margin=tc * se, lower=L, upper=U, reject=not (L <= 0 <= U))
    cmp_values(c['id'], c['values'], exp)
    if approx:
        alt = c.get('alternativeTableAnswer')
        need(alt and alt['row'] == '200' and alt['critical'] == printed_t('0.05', 200) and close(alt['lower'], d - 1.972 * se), c['id'], 'alternativeTableAnswer')
    need(close(c['answer'], L), c['id'], 'answer')
    word = 'does not contain 0' if exp['reject'] else 'contains 0'
    need(word in c['conclusion'], c['id'], 'conclusion must read the interval as', word)
    return exp


def slope(c):
    rows = c['table']['rows']; x = np.array([r[1] for r in rows], float); y = np.array([r[2] for r in rows], float); n = len(x)
    res = stats.linregress(x, y)
    b, a = res.slope, res.intercept
    syx = math.sqrt(((y - (a + b * x)) ** 2).sum() / (n - 2))
    sb = syx / math.sqrt(((x - x.mean()) ** 2).sum())
    sa = syx * math.sqrt(1 / n + x.mean() ** 2 / ((x - x.mean()) ** 2).sum())
    need(close(sb, res.stderr, 1e-9) and close(sa, res.intercept_stderr, 1e-9), c['id'], 'SE formulas disagree with SciPy')
    df = n - 2; t = b / sb; c05, c001 = printed_t('0.05', df), printed_t('0.001', df)
    exp = dict(n=n, b=b, sb=sb, a=a, sa=sa, df=df, t=t, critical=c05, critical001=c001, slopeLower=b - c05 * sb, slopeUpper=b + c05 * sb,
               interceptLower=a - c05 * sa, interceptUpper=a + c05 * sa, reject=bool(abs(t) > c05), tRaw=t)
    cmp_values(c['id'], c['values'], exp)
    check_tlookup(c['id'], c['lookup'], df)
    lks = [s['classTable'] for s in c['steps'] if 'classTable' in s]
    need(lks and lks[0] == c['lookup'], c['id'], 'first classTable differs from lookup')
    for lk in lks: check_tlookup(c['id'], lk, df, lk['column'])
    # the summations printed in the context must be the true ones
    sums = {'Σx': x.sum(), 'Σx²': (x * x).sum(), 'Σ(x − x̄)²': ((x - x.mean()) ** 2).sum(), 'Σy': y.sum(), 'Σy²': (y * y).sum(),
            'Σ(y − ȳ)²': ((y - y.mean()) ** 2).sum(), 'Σxy': (x * y).sum(), 'Σ(x − x̄)(y − ȳ)': ((x - x.mean()) * (y - y.mean())).sum()}
    for k, v in sums.items():
        m = re.search(re.escape(k) + r' = (−?\d+(?:\.\d+)?)', c['context'])
        need(m and close(float(m.group(1).replace('−', '-')), v, 1e-6, 1e-6), c['id'], 'summation', k, m and m.group(1), v)
    need(close(c['answer'], t), c['id'], 'answer')
    need(('is statistically significant' in c['conclusion']) == exp['reject'], c['id'], 'conclusion decision')
    return exp


def pr_range(t, df):
    cols = ['0.05', '0.02', '0.01', '0.005', '0.002', '0.001']
    passed = [a for a in cols if abs(t) > (printed_t(a, df) if df != 'inf' else float(stats.norm.ppf(1 - float(a) / 2)))]
    if not passed: return 'P>0.05'
    last = passed[-1]
    return 'P<0.001' if last == '0.001' else f'{cols[cols.index(last) + 1]}<P<{last}'


def paired(c):
    rows = c['table']['rows']; a = np.array([r[1] for r in rows], float); b = np.array([r[2] for r in rows], float)
    d = np.round(b - a, 10); n = len(d); res = stats.ttest_rel(b, a)
    dbar = d.mean(); ss = float(((d - dbar) ** 2).sum()); var = ss / (n - 1); sd = math.sqrt(var); se = sd / math.sqrt(n)
    need(close(dbar / se, res.statistic, 1e-9), c['id'], 't disagrees with SciPy ttest_rel')
    df = n - 1
    exp = dict(n=n, differences=list(d), dbar=dbar, sumSqDev=ss, varianceD=var, sd=sd, se=se, t=dbar / se, df=df, critical=printed_t('0.05', df),
               exactP=float(res.pvalue), reject=bool(abs(dbar / se) > printed_t('0.05', df)))
    cmp_values(c['id'], c['values'], exp)
    check_tlookup(c['id'], c['lookup'], df)
    need(close(c['answer'], dbar / se), c['id'], 'answer')
    # the subtraction list and the difference list in the work lines
    w = c['steps'][1]['work']
    need(w[0] == 'd_i=(' + ','.join(f'{int(bi) if bi == int(bi) else bi}-{int(ai) if ai == int(ai) else ai}' for ai, bi in zip(a, b)) + ')', c['id'], 'subtraction list', w[0])
    got = [float(v) for v in re.match(r'd_i=\((.+)\),', w[1]).group(1).split(',')]
    need(np.allclose(got, d), c['id'], 'difference list')
    pr = pr_range(dbar / se, df)
    need(c['steps'][-1]['work'][-1] == pr and pr.replace('<', ' < ') in c['conclusion'], c['id'], 'P range', pr)
    return dict(exp, prange=pr)


def mcnemar(c):
    (_, a, b), (_, cc, d) = c['table']['rows']
    N = a + b + cc + d; E = (b + cc) / 2
    chi2 = (abs(b - E) - .5) ** 2 / E + (abs(cc - E) - .5) ** 2 / E
    try:
        from statsmodels.stats.contingency_tables import mcnemar as sm_mc
        need(close(sm_mc([[a, b], [cc, d]], exact=False, correction=True).statistic, chi2, 1e-9), c['id'], 'statsmodels McNemar disagrees')
    except ImportError:
        pass
    ind = stats.chi2_contingency([[a, b], [cc, d]], correction=True)
    rng = '0.025<P<0.05' if CHI1['0.05'] < chi2 < CHI1['0.025'] else None
    exp = dict(a=a, b=b, c=cc, d=d, N=N, E=E, chi2=chi2, df=1, critical=3.841, reject=bool(chi2 > 3.841), pRange=rng,
               exactP=float(stats.chi2.sf(chi2, 1)), independentChi2=float(ind[0]), independentExpected=ind[3].tolist())
    cmp_values(c['id'], c['values'], exp)
    need(c['lookup'] == {"path": "sources/tables/Chi_Squared_Table2.pdf", "page": 1, "row": "1", "column": "0.050", "value": 3.841, "actualDf": 1, "approximation": False}, c['id'], 'chi lookup')
    need(close(c['answer'], chi2), c['id'], 'answer')
    return exp


def r_rows(lines):
    out = []
    for ln in lines:
        m = re.match(r'^(\(Intercept\)|[A-Za-z.]+)\s+(-?[\d.]+)\s+([\d.]+)\s+(-?[\d.]+)\s+(<?[\d.e-]+)', ln)
        if m: out.append(m.groups())
    return out


def printed_ok(cid, txt, true, where):
    if 'e' in txt:
        mant, ex = txt.split('e'); dec = len(mant.split('.')[1]) if '.' in mant else 0
        need(abs(float(txt) - true) <= 0.5000001 * 10 ** (-dec) * 10 ** int(ex), cid, 'R print', where, txt, true)
        return
    dec = len(txt.split('.')[1]) if '.' in txt else 0
    need(abs(float(txt) - true) <= 0.5000001 * 10 ** (-dec), cid, 'R print', where, txt, true)


def r_sig(x):
    """R prints 5 significant digits for estimates (summary default digits)."""
    return x


def mlr(c):
    import statsmodels.api as sm
    data = {k: np.array(v, float) for k, v in c['rData'].items()}
    lines = c['rOutput']; txt = '\n'.join(lines)
    calls = re.findall(r'lm\(formula = (\w+) ~ ([\w +]+), data = (\w+)\)', txt)
    need(len(calls) == 2, c['id'], 'expected two lm() summaries')
    blocks = txt.split('Call:')[1:]
    fits = []
    for (yv, xs, _), blk in zip(calls, blocks):
        names = [s.strip() for s in xs.split('+')]
        X = sm.add_constant(np.column_stack([data[nm] for nm in names]))
        res = sm.OLS(data[yv], X).fit(); fits.append((names, res))
        rows = r_rows(blk.split('\n'))
        need([r[0] for r in rows] == ['(Intercept)'] + names, c['id'], 'R coefficient rows', rows)
        for i, r in enumerate(rows):
            printed_ok(c['id'], r[1], res.params[i], r[0] + ' est'); printed_ok(c['id'], r[2], res.bse[i], r[0] + ' se')
            printed_ok(c['id'], r[3], res.tvalues[i], r[0] + ' t'); printed_ok(c['id'], r[4], res.pvalues[i], r[0] + ' p')
        m = re.search(r'Residual standard error: ([\d.]+) on (\d+) degrees', blk)
        printed_ok(c['id'], m.group(1), math.sqrt(res.mse_resid), 'rse'); need(int(m.group(2)) == int(res.df_resid), c['id'], 'R df')
        m = re.search(r'Multiple R-squared:\s+([\d.]+),\tAdjusted R-squared:\s+([\d.]+)', blk)
        printed_ok(c['id'], m.group(1), res.rsquared, 'R2'); printed_ok(c['id'], m.group(2), res.rsquared_adj, 'adjR2')
        m = re.search(r'F-statistic:\s+([\d.]+) on (\d+) and (\d+) DF,  p-value: ([\d.e-]+)', blk)
        printed_ok(c['id'], m.group(1), res.fvalue, 'F'); printed_ok(c['id'], m.group(4), res.f_pvalue, 'F p')
        q = np.percentile(res.resid, [0, 25, 50, 75, 100])
        bl = blk.split('\n'); i = bl.index('Residuals:')
        for s_, t_ in zip(bl[i + 2].split(), q): printed_ok(c['id'], s_, t_, 'residual quantile')
    # the case table must repeat the first summary
    first = r_rows(blocks[0].split('\n'))
    for r, trow in zip(first, c['table']['rows']):
        need(trow[0] == r[0] and all(abs(float(trow[j]) - float(r[j])) < 1e-12 for j in range(1, 5)), c['id'], 'table row differs from R output', trow, r)
    # values from the printed numbers
    n = len(data['SRT']); k = 3
    R2 = float(re.search(r'Multiple R-squared:\s+([\d.]+)', blocks[0]).group(1))
    F = (R2 / k) / ((1 - R2) / (n - k - 1)); dfr = n - k - 1
    tc = printed_t('0.05', dfr)
    co = {r[0]: (float(r[1]), float(r[2])) for r in first}
    co2 = {r[0]: float(r[1]) for r in r_rows(blocks[1].split('\n'))}
    pred = co2['(Intercept)'] + co2['PTA'] * 35 + co2['Span'] * 5
    exp = dict(n=n, k=k, R2=R2, F=F, dfMod=k, dfRes=dfr, Fcritical=F_TABLE[(k, dfr)][0], tAge=co['Age'][0] / co['Age'][1], tPTA=co['PTA'][0] / co['PTA'][1],
               tSpan=co['Span'][0] / co['Span'][1], tcritical=tc, ciAge=[co['Age'][0] - tc * co['Age'][1], co['Age'][0] + tc * co['Age'][1]],
               ciPTA=[co['PTA'][0] - tc * co['PTA'][1], co['PTA'][0] + tc * co['PTA'][1]], ciSpan=[co['Span'][0] - tc * co['Span'][1], co['Span'][0] + tc * co['Span'][1]],
               refitB0=co2['(Intercept)'], refitPTA=co2['PTA'], refitSpan=co2['Span'], prediction=pred, reject=bool(F > F_TABLE[(k, dfr)][0]))
    cmp_values(c['id'], c['values'], exp)
    need(close(c['answer'], pred), c['id'], 'answer')
    need(abs(F - float(re.search(r'F-statistic:\s+([\d.]+)', blocks[0]).group(1))) < 0.01, c['id'], 'F from R2 vs printed F')
    need(c['lookup'] == {"path": "sources/tables/F_table.pdf", "page": 1, "row": f"ν_d={dfr}", "column": f"ν_n={k} (lightface, P<.05)", "value": F_TABLE[(k, dfr)][0], "actualDf": dfr, "approximation": False}, c['id'], 'F lookup')
    tl = [s['classTable'] for s in c['steps'] if 'classTable' in s and 't_table' in s['classTable']['path']]
    for lk in tl: check_tlookup(c['id'], lk, dfr)
    # stated significance must match the printed table ranges
    need(abs(exp['tAge']) < tc and printed_t('0.001', dfr) < abs(exp['tPTA']) and printed_t('0.02', dfr) < abs(exp['tSpan']) < printed_t('0.01', dfr), c['id'], 'stated P ranges')
    need(all(lo < 0 < hi for lo, hi in [exp['ciAge']]) and exp['ciPTA'][0] > 0 and exp['ciSpan'][1] < 0, c['id'], 'interval reading')
    return dict(exp, co=co)


def rm_anova(c):
    X = np.array([r[1:] for r in c['table']['rows']], float); n, m = X.shape
    S, T, G = X.mean(1), X.mean(0), X.mean()
    subSS = ((X - S[:, None]) ** 2).sum(1); ssw = subSS.sum(); sst = n * ((T - G) ** 2).sum(); ssr = ssw - sst
    ssb = m * ((S - G) ** 2).sum(); sstot = ((X - G) ** 2).sum()
    need(close(ssb + ssw, sstot, 1e-9), c['id'], 'SS partition')
    dft, dfr = m - 1, (n - 1) * (m - 1); F = (sst / dft) / (ssr / dfr)
    # cross-check with statsmodels AnovaRM when available
    try:
        import pandas as pd
        from statsmodels.stats.anova import AnovaRM
        long = pd.DataFrame([(s, t, X[s, t]) for s in range(n) for t in range(m)], columns=['s', 't', 'y'])
        need(close(AnovaRM(long, 'y', 's', within=['t']).fit().anova_table['F Value'].iloc[0], F, 1e-9), c['id'], 'AnovaRM disagrees')
    except ImportError:
        pass
    f05, f01 = F_TABLE[(dft, dfr)]
    exp = dict(n=n, m=m, subjectMeans=list(S), treatmentMeans=list(T), grandMean=G, subjectSS=list(subSS), ssWithin=ssw, ssTreat=sst, ssRes=ssr,
               ssBetween=ssb, ssTotal=sstot, dfTreat=dft, dfRes=dfr, msTreat=sst / dft, msRes=ssr / dfr, F=F, exactP=float(stats.f.sf(F, dft, dfr)),
               critical=f05, critical01=f01, reject=bool(F > f05), pRange='0.01<P<0.05' if f05 < F < f01 else ('P<0.01' if F > f01 else 'P>0.05'))
    cmp_values(c['id'], c['values'], exp)
    need(c['lookup'] == {"path": "sources/tables/F_table.pdf", "page": 1, "row": str(dfr), "column": f"{dft} (0.05 lightface)", "value": f05, "actualDf": [dft, dfr], "approximation": False}, c['id'], 'F lookup')
    need(close(c['answer'], F), c['id'], 'answer')
    return dict(exp, X=X)


CHECK = {'twoMeans': two_means, 's18slope': slope, 's20paired': paired, 's21mcnemar': mcnemar, 's19mlrtest': mlr, 's21rmAnova': rm_anova}
MODULE = {'twoMeans': 17, 's18slope': 18, 's19mlrtest': 19, 's20paired': 20, 's21mcnemar': 21, 's21rmAnova': 21}
WANT = {'twoMeans': 2, 's18slope': 2, 's20paired': 2, 's21mcnemar': 1, 's19mlrtest': 1, 's21rmAnova': 1}

# ---------------------------------------------------------------- reference shapes
REF = {}
for t, s in MODULE.items():
    r = json.load(open(os.path.join(REFDIR, f'session{s}.json'), encoding='utf-8'))
    need(t in {mm['id'] for mm in r['methods']}, 'topic is not a method id of session', s, t)
    rc = [c for c in r['cases'] if c['topic'] == t]
    REF[t] = (set().union(*[set(c.keys()) for c in rc]), set(rc[0]['values']), min(len(c['steps']) for c in rc),
              {k for c in rc for st in c['steps'] for k in st if k in ('tableLookup', 'classTable')})
EXTRA_OK = {'alternativeTableAnswer', 'rOutput', 'rCode', 'rData'}

# ---------------------------------------------------------------- cases
ids = [c['id'] for c in D['cases']]
need(ids == [f'm3n-a{i:02d}' for i in range(1, len(ids) + 1)], 'case ids', ids)
need(len(D['cases']) == 9, 'need 9 cases')
from collections import Counter
need(Counter(c['topic'] for c in D['cases']) == Counter(WANT), 'topic counts', Counter(c['topic'] for c in D['cases']))
R = {}
for c in D['cases']:
    cid, t = c['id'], c['topic']
    need(c['module'] == MODULE[t], cid, 'module')
    keys, vkeys, nsteps, lkkey = REF[t]
    need(set(c.keys()) - EXTRA_OK <= keys and keys - {'alternativeTableAnswer'} <= set(c.keys()), cid, 'case keys', set(c.keys()) ^ keys)
    if t != 's19mlrtest': need(set(c['values']) == vkeys, cid, 'values keys differ from ref', set(c['values']) ^ vkeys)
    need(len(c['steps']) >= nsteps, cid, 'fewer steps than ref', len(c['steps']), nsteps)
    for st in c['steps']:
        for k in ('tableLookup', 'classTable'):
            if k in st: need(k in lkkey, cid, 'step lookup key', k, 'ref uses', lkkey)
    need(c['source'] == 'Original neuroscience practice example', cid, 'source')
    need(0.001 <= c['tolerance'] <= max(0.0011, 0.0055 * abs(c['answer'])), cid, 'tolerance', c['tolerance'])
    R[cid] = CHECK[t](c)
    check_work_cutoffs(cid, c['steps'])
    for st in c['steps']:
        for w in st['work']: check_line(cid, w)
    nums = [float(x) for st in c['steps'] for w in st['work'] for x in re.findall(r'-?\d+\.?\d*', w)]
    need(any(close(x, c['answer'], 2e-3, 1e-3) for x in nums), cid, 'answer does not appear in the work lines')
need(sum(1 for c in D['cases'] if c['topic'] == 'twoMeans' and not c['values']['reject']) >= 1, 'one twoMeans interval must contain 0')
pr = {R[c['id']]['prange'] for c in D['cases'] if c['topic'] == 's20paired'}
need(len(pr) == 2, 'paired P ranges must come from different columns', pr)

# ---------------------------------------------------------------- quiz options recomputed
def fmt_ok(txt, val):
    dec = len(txt.split('.')[1]) if '.' in txt else 0
    return abs(float(txt) - val) <= max(0.5000001 * 10 ** (-dec), 1e-12) or (abs(val) > 0 and abs(float(txt) - val) / abs(val) < 5e-6)


def nums_of(o): return [float(x) for x in re.findall(r'-?\d+\.?\d*', o.replace('−', '-'))]


def expect_options(q):
    c = next(cc for cc in D['cases'] if cc['id'] == q['case']); r = R[c['id']]
    if q['id'] == 'm3n-qa01':
        d, sp, se = r['difference'], r['variance'], r['se']
        return [[d - 1.96 * math.sqrt(sp)], [r['lower']], [d - T_INF['0.01'] * se], [d - 1.96 * se ** 2]], 1
    if q['id'] == 'm3n-qa02':
        d, sp, se, tc = r['difference'], r['variance'], r['se'], r['critical']
        return [[d - tc * math.sqrt(sp), d + tc * math.sqrt(sp), 0], [r['lower'], r['upper'], 0], [r['lower'], r['upper'], 0], [d - 1.96 * se, d + 1.96 * se, 0]], 2
    if q['id'] == 'm3n-qa03':
        x = np.array([row[1] for row in c['table']['rows']], float); y = np.array([row[2] for row in c['table']['rows']], float); n = len(x)
        b = r['b']; syx = math.sqrt(((y - (r['a'] + b * x)) ** 2).sum() / (n - 2)); sx = x.std(ddof=1)
        return [[b / (syx / sx)], [b / (syx / (math.sqrt(n - 2) * sx))], [b / syx], [r['t']]], 3
    if q['id'] == 'm3n-qa04':
        b, sb = r['b'], r['sb']
        return [[b - cv * sb, b + cv * sb] for cv in (1.96, printed_t('0.05', 11), printed_t('0.05', 10), printed_t('0.01', 10))], 2
    if q['id'] == 'm3n-qa05':
        a = np.array([row[1] for row in c['table']['rows']], float); b = np.array([row[2] for row in c['table']['rows']], float); n = len(a)
        return [[r['dbar'] / r['sd']], [stats.ttest_ind(b, a).statistic], [r['t']], [r['dbar'] / (math.sqrt(r['sumSqDev'] / n) / math.sqrt(n))]], 2
    if q['id'] == 'm3n-qa06':
        t = r['t']
        exp = [pr_range(t, 10), pr_range(t, 'inf'), 'P>0.05', pr_range(t, r['df'])]
        return exp, 3
    if q['id'] == 'm3n-qa07':
        a, b, cc, d = (r[k] for k in 'abcd')
        return [[r['chi2']], [(b - cc) ** 2 / (b + cc)], [r['independentChi2']], [2 * (abs(a - (a + d) / 2) - .5) ** 2 / ((a + d) / 2)]], 0
    if q['id'] == 'm3n-qa08':
        bS, sS = r['co']['Span']
        return [[bS - cv * sS, bS + cv * sS] for cv in (printed_t('0.01', 26), 1, printed_t('0.05', 26), 1.96)], 2
    if q['id'] == 'm3n-qa09':
        X = r['X']; n, m = X.shape
        return [[r['msTreat'] / (r['ssWithin'] / r['dfRes'])], [r['msTreat'] / (r['ssRes'] / (n * m - m))], [r['F']],
                [r['msTreat'] / ((r['ssTotal'] - r['ssTreat']) / (n * m - m))]], 2
    err(q['id'], 'no option recipe'); return None, None


qids = [q['id'] for q in D['questions']]
need(qids == [f'm3n-qa{i:02d}' for i in range(1, len(D['cases']) + 1)], 'question ids', qids)
for q in D['questions']:
    c = next((cc for cc in D['cases'] if cc['id'] == q['case']), None)
    need(c is not None, q['id'], 'case missing');
    if c is None: continue
    need(q['case'] == 'm3n-a' + q['id'][-2:], q['id'], 'question is not tied to the matching case')
    need(q['topic'] == c['topic'] and q['module'] == c['module'], q['id'], 'topic/module')
    need(len(q['options']) == 4 and len(set(q['options'])) == 4, q['id'], 'four distinct options')
    need(q['correct'] in (0, 1, 2, 3), q['id'], 'correct index')
    exp, right = expect_options(q)
    need(q['correct'] == right, q['id'], 'correct index differs from recomputation')
    for o, e in zip(q['options'], exp):
        counts['options'] += 1
        if isinstance(e, str):
            need(o.replace('\\(', '').replace('\\)', '').replace(' ', '') == e, q['id'], 'option', o, e)
        else:
            got = nums_of(o.replace('\\(', ' ').replace('\\)', ' '))
            need(len(got) >= len([x for x in e if x != 0]) and all(fmt_ok(re.findall(r'-?\d+\.?\d*', o.replace('−', '-'))[i], e[i]) for i in range(len(e)) if e[i] != 0), q['id'], 'option value', o, e)
    vals = [tuple(nums_of(o)) for o in q['options']]
    need(len(set(vals)) == 4 or all(isinstance(e, str) for e in exp) or q['id'] == 'm3n-qa02', q['id'], 'options must differ in value')
    for e in q.get('equations', []): check_line(q['id'], e)
    check_work_cutoffs(q['id'], [{'work': q.get('equations', [])}])

# ---------------------------------------------------------------- wording
BANNED = [r'\byou\b', r'\byour\b', r'\byourself\b', r'\bwe\b', r'\bour\b', r"\blet'?s\b", r'\bus\b', r'pictur', r'professor', r'lecture', r'\bslides?\b',
          r'\bpdf\b', r'\.pdf', r'\bPDF\b', r'\bpages?\b', r'\bfiles?\b', r'\bsession\b', r'\bin class\b', r'\bsimply\b', r'\bjust\b(?! above| below)',
          r'\bnote that\b', r'\brecall that\b', r'it is important to']
IMPERATIVE = {'Open', 'Use', 'Keep', 'Multiply', 'Subtract', 'Add', 'Divide', 'Square', 'Start', 'Weight', 'Average', 'Compare', 'Find', 'Take', 'Reject',
              'Look', 'Read', 'Check', 'Note', 'Recall', 'Remember', 'Compute', 'Calculate', 'Plug', 'Substitute', 'Go', 'Do', "Don't", 'Write', 'Put',
              'Apply', 'Consider', 'Count', 'Remove', 'Drop', 'Make', 'State', 'Form', 'Set', 'Imagine', 'Picture', 'Notice', 'See', 'Fail'}


def prose_check(where, s, colons=True):
    plain = re.sub(r'\\\(.+?\\\)', ' MATH ', s)
    for b in BANNED:
        need(not re.search(b, plain, re.I), where, 'banned wording', b, '::', s[:90])
    for sent in re.split(r'(?<=[.!?])\s+', plain.strip()):
        w0 = re.match(r"[A-Za-z']+", sent)
        need(not (w0 and w0.group(0) in IMPERATIVE), where, 'instruction to the reader', '::', sent[:80])
    if colons: need(not re.search(r'[:;]', plain), where, 'colon or semicolon in solution prose', '::', s[:90])


for c in D['cases']:
    for i, st in enumerate(c['steps']): prose_check(f"{c['id']} step{i}", st['words'])
    prose_check(c['id'] + ' conclusion', c['conclusion'])
    for k in ('nullWords', 'alternativeWords'): prose_check(c['id'] + ' ' + k, c['hypotheses'][k])
    need(re.match(r'The null hypothesis is that', c['hypotheses']['nullWords']), c['id'], 'null hypothesis in words about this problem')
    q_text = ' '.join([c['context'], c['title']] + c['tasks'] + [str(h) for h in c['table']['headers']])
    need(not re.search(r'pictur', q_text, re.I), c['id'], 'picture in question text')
    need(not re.search(r'normally distributed', q_text), c['id'], 'Normally must be capitalized')
    need(not re.search(r'\b(paired t|McNemar|ANOVA|t test|confidence interval for the slope)\b', c['context']), c['id'], 'test named in the story')
    need(not re.search(r'professor|lecture|slide|\bpdf\b|\bpage\b', q_text, re.I), c['id'], 'source mention in question text')
for q in D['questions']:
    prose_check(q['id'] + ' why', q['why'])
    for o in q['options']: need(not re.search(r'pictur|\byou\b|\bwe\b', o, re.I), q['id'], 'option wording')
    need(not re.search(r'pictur|\byou\b|\bwe\b|professor|lecture|slide', q['stem'], re.I), q['id'], 'stem wording')
    need(1 <= len(re.findall(r'[.!?](\s|$)', re.sub(r'\\\(.+?\\\)', 'M', q['why']))) <= 3, q['id'], 'why must be 1 to 3 sentences')
need(not re.search(r'pictur', json.dumps(D, ensure_ascii=False), re.I), 'the word picture appears somewhere in the file')

if errors:
    print('\n'.join(errors)); print(f'{len(errors)} problems'); sys.exit(1)
print(f"part_a OK: {len(D['cases'])} cases, {len(D['questions'])} questions, {counts['work']} work-line equalities re-evaluated, {counts['options']} options recomputed")
