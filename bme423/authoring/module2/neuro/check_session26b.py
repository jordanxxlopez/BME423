"""Independent check of authoring/module2/neuro/session26b.json (survival analysis, Session 26).

Recomputes every answer and every `values` entry from the raw times of each case with NumPy/SciPy (survival
times from calendar entry and exit, numbers at risk with censored subjects leaving after their censoring time,
tied event times, F_i, the Kaplan-Meier product-limit estimate, medians including curves that reach exactly 0.5
or never reach 0.5, standard errors, 95% limits truncated at 0 and 1, the confidence interval for the median,
log-rank f_i, e_i, U_L, the contributions to s²_UL, z with the one-half correction, and the survfit/survdiff
numbers by Greenwood's formula, plain limits with z = 1.959964 and chi-square = (O − E)²/V), checks every table
cell and the arithmetic of every work line, checks the cutoffs against a transcription of the infinity row of
the class t table (verified against SciPy), the ids, key sets, symbols, step titles and general lines against the
lecture case of the same layout, the wording rules, and recomputes the keyed option and the named-mistake
distractors of every numeric quiz question (exactly one option carries the right value).
Run: /Users/jordanlopez/fsl/bin/python3 authoring/module2/neuro/check_session26b.py
Exits 0 when everything passes.
"""
FILE = 'session26b.json'
REFPATH = 'ref/session26.json'
SRC = 'Original neuroscience practice example'
PREFIX = r'n26-'
QPREFIX = 'm2-n26-qb'
BANNED_SETTING = []
import json, os, re, sys, math
import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, FILE), encoding='utf-8'))
REF = json.load(open(os.path.join(HERE, REFPATH), encoding='utf-8'))
errors = []
NWORK = [0]


def need(cond, msg):
    if not cond:
        errors.append(msg)


def close(a, b, ab=1e-9):
    return abs(float(a) - float(b)) <= ab


METHODS = {m['id'] for m in REF['methods']}
REFC = {c['id']: c for c in REF['cases']}
CASEKEYS = set(REFC['s26-plutonian-km'].keys())
need(all(set(c.keys()) == CASEKEYS for c in REF['cases']), 'ref case key sets differ')
TEMPLATE_REF = {'design': 's26-plutonian-timeline', 'km': 's26-plutonian-km', 'lung': 's26-hw4-lung', 'gait': 's26-orig-gait-km',
                'ci': 's26-plutonian-ci', 'logrank': 's26-orig-mice-logrank', 'routput': 's26-marrow-routput'}

# ---------------------------------------------------------------- printed class t table, page 2, infinity row (two-tailed P)
TINF = {'0.50': 0.6745, '0.20': 1.2816, '0.10': 1.6449, '0.05': 1.9600, '0.02': 2.3263, '0.01': 2.5758, '0.005': 2.8070, '0.002': 3.0902, '0.001': 3.2905}
for col, val in TINF.items():
    need(abs(stats.norm.isf(float(col) / 2) - val) < 6e-5, f't table infinity row transcription, column {col}')
LOOKUP = {"path": "sources/tables/t_table.pdf", "page": 2, "row": "∞", "column": "0.05", "value": 1.96, "actualDf": None, "approximation": False}
need(REFC['s26-orig-mice-logrank']['lookup'] == LOOKUP and REFC['s26-plutonian-ci']['lookup'] == LOOKUP, 'lookup form differs from the lecture cases')
CHI1 = stats.chi2.isf(0.05, 1)


# ---------------------------------------------------------------- independent survival computations
def parse(times):
    T = np.array([float(str(t).rstrip('+')) for t in times]); E = np.array([0 if str(t).endswith('+') else 1 for t in times])
    return T, E


def tstr(t):
    return str(int(t)) if float(t) == int(t) else f'{t:g}'


def km(times, z=1.96):
    T, E = parse(times)
    out = []; S = 1.0; acc = 0.0
    for t in np.unique(T[E == 1]):
        n = int((T >= t).sum()); d = int(((T == t) & (E == 1)).sum())
        S = S * (n - d) / n; acc += d / (n * (n - d)); se = S * math.sqrt(acc)
        out.append(dict(t=float(t), n=n, d=d, F=(n - d) / n, S=S, term=d / (n * (n - d)), cum=acc, se=se, rlo=S - z * se, rhi=S + z * se,
                        lo=max(0.0, S - z * se), hi=min(1.0, S + z * se)))
    return out


def med(rows):
    for r in rows:
        if r['S'] <= 0.5 + 1e-12:
            return r['t']
    return None


def med_ci(rows):
    lo = [r['t'] for r in rows if r['lo'] <= 0.5]; hi = [r['t'] for r in rows if r['hi'] <= 0.5]
    return [lo[0] if lo else None, hi[0] if hi else None]


def logrank(g1, g2):
    T1, E1 = parse(g1); T2, E2 = parse(g2)
    tt = np.unique(np.concatenate([T1[E1 == 1], T2[E2 == 1]]))
    rows = []
    for t in tt:
        n1 = int((T1 >= t).sum()); n2 = int((T2 >= t).sum()); d1 = int(((T1 == t) & (E1 == 1)).sum()); d2 = int(((T2 == t) & (E2 == 1)).sum())
        n, d = n1 + n2, d1 + d2
        need(n > 1, f'log-rank row with a single subject at risk at {t}')
        rows.append(dict(t=float(t), d1=d1, n1=n1, d2=d2, n2=n2, d=d, n=n, f=d / n, e=n1 * d / n, de=d1 - n1 * d / n, v=n1 * n2 * d * (n - d) / (n * n * (n - 1))))
    U = sum(r['de'] for r in rows); V = sum(r['v'] for r in rows); E = sum(r['e'] for r in rows)
    return dict(rows=rows, U=U, V=V, s=math.sqrt(V), z=(abs(U) - 0.5) / math.sqrt(V), E1=E, O1=int(E1.sum()), O2=int(E2.sum()), E2=sum(r['d'] for r in rows) - E)


def p_range(z):
    cols = list(TINF)
    if z < TINF['0.50']:
        return 'P > 0.50'
    if z > TINF['0.001']:
        return 'P < 0.001'
    for a, b in zip(cols, cols[1:]):
        if TINF[a] < z < TINF[b]:
            return f'{b} < P < {a}'
    raise ValueError(z)


def joinand(xs):
    xs = [str(x) for x in xs]
    return xs[0] if len(xs) == 1 else (' and '.join(xs) if len(xs) == 2 else ', '.join(xs[:-1]) + ' and ' + xs[-1])


def r3(x, k=3):
    return f'{x:.{k}f}'


def surv_table(times, ids, rows, extra):
    T, E = parse(times); out = []
    by = {r['t']: (i + 1, r) for i, r in enumerate(rows)}
    for t in sorted(set(T.tolist())):
        ev = [ids[i] for i in range(len(T)) if T[i] == t and E[i]]; ce = [ids[i] for i in range(len(T)) if T[i] == t and not E[i]]
        if ev:
            i, r = by[t]; out.append([joinand(ev), tstr(t), i, r['n'], r['d']] + extra(r))
        if ce:
            out.append([joinand(ce), tstr(t) + '+'] + ['—'] * (3 + len(extra(rows[0]))))
    return out


def cmp(cid, what, got, exp, tol=1e-9):
    if isinstance(exp, (list, tuple)):
        need(isinstance(got, (list, tuple)) and len(got) == len(exp), f'{cid}: {what} length {got} vs {exp}')
        if isinstance(got, (list, tuple)):
            for i, (g, e) in enumerate(zip(got, exp)):
                cmp(cid, f'{what}[{i}]', g, e, tol)
    elif exp is None or isinstance(exp, str):
        need(got == exp, f'{cid}: {what} {got!r} != {exp!r}')
    else:
        need(isinstance(got, (int, float)) and not isinstance(got, bool) and abs(got - exp) <= tol, f'{cid}: {what} {got} != {exp}')


# ---------------------------------------------------------------- LaTeX arithmetic evaluator for work lines
def brace(s, i):
    """s[i] == '{' ; return index of the matching brace"""
    dpt = 0
    for j in range(i, len(s)):
        if s[j] == '{': dpt += 1
        elif s[j] == '}':
            dpt -= 1
            if dpt == 0: return j
    raise ValueError(s)


def to_py(s):
    s = s.replace('\\left', '').replace('\\right', '').replace('\\ ', '').replace('\\quad', '').replace('\\cdot', '*').replace('\\times', '*')
    out = ''; i = 0
    while i < len(s):
        if s.startswith('\\frac', i):
            a0 = i + 5; a1 = brace(s, a0); b0 = a1 + 1; b1 = brace(s, b0)
            out += f'(({to_py(s[a0 + 1:a1])})/({to_py(s[b0 + 1:b1])}))'; i = b1 + 1
        elif s.startswith('\\sqrt', i):
            a0 = i + 5; a1 = brace(s, a0)
            out += f'(({to_py(s[a0 + 1:a1])})**0.5)'; i = a1 + 1
        else:
            out += s[i]; i += 1
    out = re.sub(r'\^(\d)', r'**\1', out)
    out = re.sub(r'(\d|\))\(', r'\1*(', out)
    return out


def numeric(s):
    try:
        p = to_py(s).strip()
    except ValueError:
        return None
    if not p or not re.fullmatch(r'[0-9+\-*/(). ]*', p) or not re.search(r'\d', p):
        return None
    try:
        r = eval(p, {'__builtins__': {}}, {})
    except Exception:
        return None
    return float(r) if isinstance(r, (int, float)) else None


def split_top(s, sep):
    out, depth, cur, i = [], 0, '', 0
    while i < len(s):
        ch = s[i]
        if ch in '({': depth += 1
        elif ch in ')}': depth -= 1
        if depth == 0 and s.startswith(sep, i):
            out.append(cur); cur = ''; i += len(sep); continue
        cur += ch; i += 1
    return out + [cur]


NUMRE = r'-?\d+(?:\.\d+)?'


def decs(lit):
    return len(lit.split('.')[1]) if '.' in lit else 0


def check_work_line(cid, line):
    head = line.split('\\Rightarrow')[0]
    head = re.sub(r'\\quad\(\\text\{[^}]*\}[^)]*\)$', '', head)
    head = re.sub(r'\\quad\([^()]*\)$', '', head)
    # plus-minus intervals
    for a, z, s, lo, hi in re.findall(rf'({NUMRE})\\pm({NUMRE})\(({NUMRE})\)=\(({NUMRE}),\\ ({NUMRE})\)', head):
        NWORK[0] += 1
        t = 1.5 * 10 ** -decs(lo) + 1e-12
        need(abs(float(a) - float(z) * float(s) - float(lo)) <= t + 0.0005 and abs(float(a) + float(z) * float(s) - float(hi)) <= t + 0.0005, f'{cid}: interval arithmetic {line}')
    for seg0 in split_top(head, ',\\quad '):
        for seg in split_top(seg0, ',\\ '):
            if ':\\ ' in seg:
                seg = seg.split(':\\ ')[-1]
            if '\\pm' in seg or '<' in seg or '>' in seg or '\\le' in seg:
                continue
            parts = split_top(seg, '=')
            lits = re.findall(NUMRE + r'$', parts[-1].strip())
            vals = [(p, numeric(p)) for p in parts]
            vals = [(p, v) for p, v in vals if v is not None]
            if len(vals) > 1:
                last_lit = parts[-1].strip()
                d = decs(last_lit) if re.fullmatch(NUMRE, last_lit) else 4
                ref = vals[-1][1]
                for p, v in vals[:-1]:
                    nops = len(re.findall(r'(?<=[0-9)])[+\-]', p))
                    t = 10 ** -d * (1.5 + 0.5 * nops) if d > 0 else 1e-9
                    NWORK[0] += 1
                    need(abs(v - ref) <= t, f'{cid}: work arithmetic {p} = {v} vs {ref} in {line}')
    # inequality chains between plain numbers
    h2 = head.replace('\\le', '<=')
    for chain in re.findall(rf'(?<![\w.{{^_]){NUMRE}(?:(?:<=|[<>]){NUMRE})+(?![\w.])', h2):
        nums = [float(x) for x in re.findall(NUMRE, chain)]; ops = re.findall(r'<=|[<>]', chain)
        NWORK[0] += 1
        need(all((a <= b) if o == '<=' else (a < b) if o == '<' else (a > b) for a, b, o in zip(nums, nums[1:], ops)), f'{cid}: inequality {chain} in {line}')


def last_num(cid, line, true, k=None, what=''):
    lit = re.findall(NUMRE, line)[-1]
    k = decs(lit) if k is None else k
    NWORK[0] += 1
    need(lit == f'{true:.{k}f}' or (k == 0 and abs(float(lit) - true) < 1e-9), f'{cid}: printed {what} {lit} should be {true:.{max(k, 1)}f} in {line}')


# ---------------------------------------------------------------- text rules
def check_text(c):
    cid = c['id']
    hyp = c['hypotheses']
    strict = [c['conclusion']] + [s['words'] for s in c['steps']] + ([hyp['nullWords'], hyp['alternativeWords']] if hyp else [])
    for tx in strict:
        need(':' not in tx and ';' not in tx, f'{cid}: colon or semicolon in "{tx[:80]}"')
        need(not re.search(r'\bsimply\b|\bjust\b|\bnote that\b|\brecall that\b|it is important to', tx, re.I), f'{cid}: filler in "{tx[:70]}"')
        need(not re.search(r"\byou\b|\byour\b|\bwe\b|\bour\b|\blet's\b|\bus\b", tx, re.I), f'{cid}: reader address in "{tx[:70]}"')
        need(not re.search(r'\.pdf|PDF|page \d|table 11-|file', tx, re.I), f'{cid}: file or page mention in "{tx[:70]}"')
    for tx in strict + [c['context'], c['title'], c['unit']] + c['tasks'] + [str(h) for h in c['table']['headers']] + [s['title'] for s in c['steps']]:
        need(not re.search(r'\bpictur', tx, re.I) and not re.search(r'professor|lecture|slide|session \d|in class', tx, re.I), f'{cid}: banned word in "{tx[:70]}"')
        need(not re.search(r'normally distributed', tx), f'{cid}: Normally needs a capital N in "{tx[:70]}"')
        for bad in BANNED_SETTING:
            need(not re.search(bad, tx, re.I), f'{cid}: setting word {bad} in "{tx[:70]}"')
    if hyp:
        nw = hyp['nullWords']
        need(('The null hypothesis is that ' + nw[0].lower() + nw[1:]) in ' '.join(s['words'] for s in c['steps']), f'{cid}: null in words not stated in a step')
        need(not re.fullmatch(r'.*μ.*', nw), f'{cid}: null hypothesis in words must be words')


def template_of(c):
    if c['topic'] == 's26median':
        return 'gait' if 'se' in c['values'] else 'lung'
    return {'s26design': 'design', 's26km': 'km', 's26ci': 'ci', 's26logrank': 'logrank', 's26routput': 'routput'}[c['topic']]


def check_steps_common(c, tp, titles):
    cid = c['id']; ref = REFC[TEMPLATE_REF[tp]]
    got = [s['title'] for s in c['steps']]
    need(got == titles, f'{cid}: step titles {got} != {titles}')
    need(len(c['steps']) >= len(ref['steps']), f'{cid}: fewer steps than the lecture case')
    for i, s in enumerate(c['steps']):
        need(set(s.keys()) - {'tableLookup'} == {'title', 'general', 'work', 'words'} and s['general'] and s['work'] and s['words'], f'{cid}: step {i} keys or empty part')
        for w in s['work']:
            check_work_line(cid, w)
    need(c['symbols'] == ref['symbols'], f'{cid}: symbols differ from the lecture case')
    vk = set(ref['values'].keys())
    return ref


def times_in_context(cid, c, times):
    need(joinand(times) in c['context'] or ', '.join(times) in c['context'], f'{cid}: raw times not listed in the context in subject order')


def ans_t(c):
    m = re.search(r't = (\d+(?:\.\d+)?)', c['answerName']) or re.search(r'Ŝ\((\d+(?:\.\d+)?)\)', c['answerName'])
    return float(m[1])


# ---------------------------------------------------------------- templates
def check_design(c):
    cid = c['id']; v = c['values']; rows_t = c['table']['rows']
    ppl = v['plutonians']
    need([r[0] for r in rows_t] == [p[0] for p in ppl] and [r[1] for r in rows_t] == [p[1] for p in ppl], f'{cid}: table ids or entries')
    times = [tstr(p[2] - p[1]) + ('' if p[3] else '+') for p in ppl]
    need([r[2] for r in rows_t] == [tstr(p[2]) + ('' if p[3] else '+') for p in ppl], f'{cid}: exit column')
    need([r[4] for r in rows_t] == times and v['times'] == times, f'{cid}: time since entry column')
    need(all((p[3] == 1) == (r[3] in ('lead failure',) or not re.search(r'lost|end|censor|still|working|moved|withdr', r[3])) for p, r in zip(ppl, rows_t)), f'{cid}: outcome text vs event flag')
    rows = km(times); ids = [p[0] for p in ppl]
    cmp(cid, 'n', v['n'], [r['n'] for r in rows]); cmp(cid, 'd', v['d'], [r['d'] for r in rows])
    need(v['survivalTable'] == surv_table(times, ids, rows, lambda r: []), f'{cid}: survivalTable')
    need(set(v) == set(REFC['s26-plutonian-timeline']['values']), f'{cid}: values keys')
    t0 = ans_t(c); j = [r['t'] for r in rows].index(t0)
    need(c['answerName'] == f'Number at risk n_{j + 1} at t = {tstr(t0)}' and c['answer'] == rows[j]['n'] and c['tolerance'] == 0.001, f'{cid}: answer')
    need(c['lookup'] is None and c['hypotheses'] is None, f'{cid}: lookup/hypotheses')
    ev = 'Number at risk and deaths in each interval' if 'deaths' in c['steps'][0]['work'][0] else 'Number at risk and events in each interval'
    ref = check_steps_common(c, 'design', ['Identify the design', 'Convert calendar time to time since entering the study', 'Order the times and number the intervals', ev])
    for i in (1, 2, 3):
        need(c['steps'][i]['general'] == ref['steps'][i]['general'], f'{cid}: general lines of step {i}')
    need(re.fullmatch(r'T=\\text\{time from entering the study to [a-z ]+\}', c['steps'][0]['general'][0]) is not None, f'{cid}: step 1 general')
    evs = [p[0] for p in ppl if p[3]]; cen = [p[0] for p in ppl if not p[3]]
    need(c['steps'][0]['work'][0].endswith(': ' + ', '.join(evs) + '}') and c['steps'][0]['work'][1] == '\\text{censored: ' + ', '.join(cen) + '}', f'{cid}: event and censored lists')
    conv = ',\\quad '.join(c['steps'][1]['work'])
    for p in ppl:
        need(f"{p[0]}:\\ {tstr(p[2])}-{tstr(p[1])}={tstr(p[2] - p[1])}" + ('' if p[3] else '^{+}') in conv, f'{cid}: conversion of {p[0]}')
    T, E = parse(times)
    order = sorted(range(len(T)), key=lambda i: (T[i], -E[i]))
    lst = c['steps'][2]['work'][0]
    flat = re.findall(r'(\d+)(\^\{\+\})?\\ \(([A-Z, ]+)\)', lst)
    seq = [(float(t), '' if pl else 'e', x.strip()) for t, pl, xs in flat for x in xs.split(',')]
    need([(s[0], s[2]) for s in seq] == [(T[i], ids[i]) for i in order] and all((s[1] == 'e') == bool(E[ids.index(s[2])]) for s in seq), f'{cid}: ordered listing')
    need(c['steps'][2]['work'][1] == f"i=1,\\dots,{len(rows)}\\ \\text{{at}}\\ t=" + ','.join(tstr(r['t']) for r in rows), f'{cid}: interval line')
    for i, (w, r) in enumerate(zip(c['steps'][3]['work'], rows), 1):
        m = re.match(r'n_\{?(\d+)\}?=(?:.*=)?(\d+),\\ d_\{(\d+)\}=(\d+)', w)
        need(m is not None and int(m[1]) == i and int(m[2]) == r['n'] and int(m[3]) == i and int(m[4]) == r['d'], f'{cid}: n/d line {w}')
    need(len(c['steps'][3]['work']) == len(rows), f'{cid}: one n line per interval')
    need(joinand([str(r['n']) for r in rows]) in c['conclusion'] and f"n_{j + 1} = {rows[j]['n']}" in c['conclusion'], f'{cid}: conclusion numbers')
    return dict(kind='design', rows=rows, times=times, n=rows[j]['n'], j=j)


def check_kmlike(c, tp):
    cid = c['id']; v = c['values']; times = v['times']
    ids = [str(i + 1) for i in range(len(times))]
    rows = km(times); m = med(rows)
    times_in_context(cid, c, times)
    k = 5 if tp == 'lung' else 3
    if tp == 'km':
        extra = lambda r: [round(r['F'], 3), round(r['S'], 3)]
    elif tp == 'lung':
        extra = lambda r: [round(r['F'], 5), round(r['S'], 5)]
    else:
        extra = lambda r: [round(r['F'], 3), round(r['S'], 3), round(r['se'], 3), r3(r['lo']) + ('*' if r['rlo'] < 0 else ''), r3(r['hi']) + ('*' if r['rhi'] > 1 else '')]
    need(c['table']['rows'] == surv_table(times, ids, rows, extra), f'{cid}: survival table rows')
    ref = REFC[TEMPLATE_REF[tp]]
    need(len(c['table']['headers']) == len(ref['table']['headers']), f'{cid}: header count')
    need(set(v) == set(ref['values']), f'{cid}: values keys {set(v) ^ set(ref["values"])}')
    cmp(cid, 'S', v['S'], [r['S'] for r in rows]); cmp(cid, 'median', v['median'], m)
    if tp == 'km':
        cmp(cid, 'F', v['F'], [r['F'] for r in rows])
        t0 = ans_t(c); j = [r['t'] for r in rows].index(t0)
        need(c['answerName'] == f'Cumulative survival Ŝ({tstr(t0)})' and abs(c['answer'] - rows[j]['S']) < 1e-6 and c['tolerance'] == 0.001, f'{cid}: answer')
        need(c['lookup'] is None, f'{cid}: lookup')
        titles = ['Name the procedure', 'Fraction surviving each interval and cumulative survival', 'Kaplan-Meier curve', 'Median survival time']
    else:
        need(m is not None and c['answer'] == m and c['tolerance'] == 0.5 and c['answerName'] == f'Median time to event ({c["unit"]})', f'{cid}: answer')
        if tp == 'lung':
            cmp(cid, 'n', v['n'], [r['n'] for r in rows]); cmp(cid, 'd', v['d'], [r['d'] for r in rows])
            need(c['lookup'] is None, f'{cid}: lookup')
            titles = ['Name the procedure and order the times', 'Number without the event at the beginning of each interval', 'Fraction without the event and cumulative fraction',
                      'Kaplan-Meier curve', 'Median time to event']
        else:
            cmp(cid, 'se', v['se'], [r['se'] for r in rows]); cmp(cid, 'medianCI', v['medianCI'], med_ci(rows))
            need(c['lookup'] == LOOKUP, f'{cid}: lookup')
            titles = ['Name the procedure and order the times', 'Numbers at risk', 'Fraction without the event and cumulative fraction', 'Median time to event',
                      'Read the critical value', 'Standard errors and 95% confidence intervals', '95% confidence interval for the median']
    check_steps_common(c, tp, titles)
    for i, s in enumerate(c['steps']):
        need(s['general'] == ref['steps'][i]['general'], f'{cid}: general lines of step {s["title"]}')
    need(c['hypotheses'] is None, f'{cid}: hypotheses')
    # ordered listing
    T, E = parse(times)
    exp_order = ',\\ '.join(tstr(T[i]) + ('' if E[i] else '^{+}') for i in sorted(range(len(T)), key=lambda i: (T[i], -E[i])))
    need(c['steps'][0]['work'][0] == exp_order, f'{cid}: ordered times line')
    # fraction / cumulative lines
    fl = [s for s in c['steps'] if s['title'].startswith('Fraction')][0]['work']
    need(len(fl) == len(rows), f'{cid}: one fraction line per interval')
    for i, (w, r) in enumerate(zip(fl, rows), 1):
        mm = re.search(r'i=(\d+):\\ t=(\d+).*?\\frac\{(\d+)-(\d+)\}\{(\d+)\}=(' + NUMRE + r'),\\ \\hat S=(' + NUMRE + r')\\times(' + NUMRE + r')=(' + NUMRE + r')$', w)
        need(mm is not None, f'{cid}: fraction line form {w}')
        if mm:
            need(int(mm[1]) == i and float(mm[2]) == r['t'] and int(mm[3]) == r['n'] and int(mm[4]) == r['d'] and int(mm[5]) == r['n'], f'{cid}: fraction line n/d {w}')
            need(mm[6] == r3(r['F'], k) and mm[9] == r3(r['S'], k) and mm[8] == r3(rows[i - 2]['S'] if i > 1 else 1.0, k), f'{cid}: fraction line values {w}')
    if tp in ('lung', 'gait'):
        nl = c['steps'][1]['work']
        need(len(nl) == len(rows), f'{cid}: one n line per interval')
        for i, (w, r) in enumerate(zip(nl, rows), 1):
            mm = re.match(r'n_\{?(\d+)\}?=(?:[0-9\-]+=)?(\d+)', w)
            need(mm is not None and int(mm[1]) == i and int(mm[2]) == r['n'], f'{cid}: n line {w}')
    if tp in ('km', 'lung'):
        cl = [s for s in c['steps'] if s['title'] == 'Kaplan-Meier curve'][0]['work'][0]
        nums = re.findall(NUMRE, cl.split('),')[1] if '),' in cl else cl)
        need([float(x) for x in re.findall(r'(?<=,\\ )' + NUMRE, cl)][:len(rows)] == [round(r['S'], 3) for r in rows], f'{cid}: curve line {cl}')
    ml = [s for s in c['steps'] if s['title'].startswith('Median')][0]['work']
    if m is None:
        need('not reached' in ml[-1] and ml[0] == f"\\hat S({tstr(rows[-1]['t'])})={r3(rows[-1]['S'], k)}>0.5", f'{cid}: median lines')
        need('not reached' in c['conclusion'], f'{cid}: conclusion median')
    else:
        need(re.search(rf"t_{{\\text{{median}}}}={tstr(m)}(\\ |$)", ml[-1]) is not None and f"\\hat S({tstr(m)})={r3([r['S'] for r in rows if r['t'] == m][0], k)}\\le0.5" in ml[-1], f'{cid}: median line {ml}')
        need(f"{tstr(m)} {c['unit']}" in c['conclusion'], f'{cid}: conclusion median')
    if tp == 'gait':
        se_l = c['steps'][5]['work']
        for w, r in zip(se_l, rows):
            mm = re.match(rf"t=(\d+):\\ s=({NUMRE})\\sqrt\{{({NUMRE})\}}=({NUMRE}),\\ ({NUMRE})\\pm1.96\(({NUMRE})\)=\(({NUMRE}),\\ ({NUMRE})\)$", w)
            need(mm is not None and float(mm[1]) == r['t'] and mm[2] == r3(r['S']) and mm[3] == r3(r['cum'], 4) and mm[4] == r3(r['se']) and mm[6] == r3(r['se'])
                 and mm[7] == r3(r['rlo']) and mm[8] == r3(r['rhi']), f'{cid}: se/CI line {w}')
        tr = [f"t={tstr(r['t'])}:\\ \\text{{upper}}\\to1.000" for r in rows if r['rhi'] > 1] + [f"t={tstr(r['t'])}:\\ \\text{{lower}}\\to0.000" for r in rows if r['rlo'] < 0]
        need(len(se_l) == len(rows) + (1 if tr else 0) and (not tr or sorted(se_l[-1].split(',\\quad ')) == sorted(tr)), f'{cid}: truncation line')
        check_crit_step(c, c['steps'][4])
        check_medci(c, c['steps'][6]['work'], rows)
    return dict(kind=tp, rows=rows, times=times, median=m)


def check_crit_step(c, s):
    need(s['work'] == ['z_{0.05}=1.9600'] and s.get('tableLookup') == LOOKUP and '1.9600' in s['words'] and 'infinity row' in s['words'], f'{c["id"]}: critical value step')


def check_medci(c, w, rows):
    cid = c['id']; lo, hi = med_ci(rows)
    need(lo is not None, f'{cid}: lower limit of the median CI must exist')
    seq = []
    for r in rows:
        seq.append(r3(r['lo']))
        if r['lo'] <= 0.5: break
    need(w[0] == '\\text{lower CI}: ' + ',\\ '.join(seq[:-1] + [seq[-1] + '\\le0.5\\Rightarrow' + tstr(lo)]), f'{cid}: lower CI line {w[0]}')
    seq = []
    for r in rows:
        seq.append(r3(r['hi']))
        if r['hi'] <= 0.5: break
    if hi is not None:
        need(w[1] == '\\text{upper CI}: ' + ',\\ '.join(seq[:-1] + [seq[-1] + '\\le0.5\\Rightarrow' + tstr(hi)]) and w[2] == f"95\\%\\ \\text{{CI for the median}}=[{tstr(lo)},\\ {tstr(hi)}]", f'{cid}: upper CI lines')
        need(f'[{tstr(lo)}, {tstr(hi)}]' in c['conclusion'], f'{cid}: conclusion median CI')
    else:
        need(w[1].endswith('>0.5\\Rightarrow\\text{not reached}') and 'not reached' in w[2] and 'not reached' in c['conclusion'], f'{cid}: open upper CI lines')


def check_ci(c):
    cid = c['id']; v = c['values']; times = v['times']; rows = km(times)
    times_in_context(cid, c, times)
    need(joinand([r3(r['S']) for r in rows]) + ' at ' + joinand([tstr(r['t']) for r in rows]) in c['context'], f'{cid}: KM estimates in the context')
    exp_rows = [[tstr(r['t']), r['n'], i, r['d'], round(r['F'], 3), round(r['S'], 3), round(r['term'], 3), round(r['se'], 3),
                 r3(r['lo']) + ('*' if r['rlo'] < 0 else ''), r3(r['hi']) + ('*' if r['rhi'] > 1 else '')] for i, r in enumerate(rows, 1)]
    need(c['table']['rows'] == exp_rows, f'{cid}: table rows')
    ref = REFC['s26-plutonian-ci']
    need(set(v) == set(ref['values']), f'{cid}: values keys')
    cmp(cid, 'se', v['se'], [r['se'] for r in rows]); cmp(cid, 'lower', v['lower'], [r['lo'] for r in rows]); cmp(cid, 'upper', v['upper'], [r['hi'] for r in rows])
    cmp(cid, 'medianCI', v['medianCI'], med_ci(rows)); cmp(cid, 'z', v['z'], 1.96)
    t0 = ans_t(c); j = [r['t'] for r in rows].index(t0)
    need(c['answerName'] == f'Standard error s at t = {tstr(t0)}' and abs(c['answer'] - rows[j]['se']) < 1e-6 and c['tolerance'] == 0.001, f'{cid}: answer')
    need(c['lookup'] == LOOKUP and c['hypotheses'] is None, f'{cid}: lookup')
    check_steps_common(c, 'ci', ['Name the procedure', f'Standard error at t = {tstr(t0)}', 'Standard error at every death time', 'Read the critical value',
                                 '95% confidence interval at every death time', '95% confidence interval for the median survival time'])
    for i in (0, 2, 4, 5):
        need(c['steps'][i]['general'] == ref['steps'][i]['general'], f'{cid}: general lines of step {i}')
    g = c['steps'][1]['general'][0]
    need(g == f"s_{{\\hat S(t={tstr(t0)})}}=\\hat S({tstr(t0)})\\sqrt{{" + '+'.join(f"\\frac{{d_{i}}}{{n_{i}(n_{i}-d_{i})}}" for i in range(1, j + 2)) + '}', f'{cid}: step 2 general')
    w = c['steps'][1]['work']
    need(numeric(split_top(w[0], '=')[-1]) is not None and abs(numeric(split_top(w[0], '=')[-1]) - float(r3(rows[j]['S'])) * math.sqrt(rows[j]['cum'])) < 1e-9, f'{cid}: step 2 first line')
    last_num(cid, w[1], rows[j]['se'], 3, 'standard error')
    for w_, r in zip(c['steps'][2]['work'], rows):
        mm = re.match(rf"t=(\d+):\\ s=({NUMRE})\\sqrt\{{(.*)\}}=({NUMRE})\\sqrt\{{({NUMRE})\}}=({NUMRE})$", w_)
        need(mm is not None and float(mm[1]) == r['t'] and mm[2] == r3(r['S']) and mm[5] == r3(r['cum'], 4) and mm[6] == r3(r['se']), f'{cid}: se line {w_}')
    need(len(c['steps'][2]['work']) == len(rows), f'{cid}: se lines count')
    check_crit_step(c, c['steps'][3])
    for w_, r in zip(c['steps'][4]['work'], rows):
        e = f"t={tstr(r['t'])}:\\ {r3(r['S'])}\\pm1.96({r3(r['se'])})=({r3(r['rlo'])},\\ {r3(r['rhi'])})"
        if r['rlo'] < 0 or r['rhi'] > 1:
            e += f"\\to({r3(r['lo'])},\\ {r3(r['hi'])})"
        need(w_ == e, f'{cid}: CI line {w_} != {e}')
    need(med(rows) is not None, f'{cid}: median must exist')
    check_medci(c, c['steps'][5]['work'], rows)
    need(f"is {r3(rows[j]['se'])}" in c['conclusion'] and f"{r3(rows[j]['lo'])} to {r3(rows[j]['hi'])}" in c['conclusion'], f'{cid}: conclusion values')
    return dict(kind='ci', rows=rows, times=times, j=j)


def group_keys(c, n):
    keys = [k for k in c['values'] if isinstance(c['values'][k], list) and c['values'][k] and isinstance(c['values'][k][0], str)]
    need(len(keys) == 2, f'{c["id"]}: two group time lists expected in values')
    return keys


def check_logrank(c):
    cid = c['id']; v = c['values']
    k1, k2 = group_keys(c, 2)
    L = logrank(v[k1], v[k2]); rows = L['rows']
    need(', '.join(v[k1]) in c['context'] and ', '.join(v[k2]) in c['context'], f'{cid}: group times in the context')
    exp_rows = [[tstr(r['t']), r['d1'], r['n1'], r['d2'], r['n2'], r['d'], r['n'], round(r['f'], 3), round(r['e'], 3), round(r['de'], 3), round(r['v'], 3)] for r in rows]
    need(c['table']['rows'] == exp_rows, f'{cid}: table rows')
    ref = REFC['s26-orig-mice-logrank']
    need(len(c['table']['headers']) == len(ref['table']['headers']), f'{cid}: header count')
    ek = 'expected' + k1[0].upper() + k1[1:]
    need(set(v) == {k1, k2, 'UL', 's2UL', 'sUL', 'z', ek, 'critical', 'Prange'}, f'{cid}: values keys follow s26-orig-mice-logrank')
    pr = p_range(L['z']); rej = L['z'] > TINF['0.05']
    cmp(cid, 'UL', v['UL'], L['U']); cmp(cid, 's2UL', v['s2UL'], L['V']); cmp(cid, 'sUL', v['sUL'], L['s']); cmp(cid, 'z', v['z'], L['z']); cmp(cid, ek, v[ek], L['E1'])
    cmp(cid, 'critical', v['critical'], 1.96); cmp(cid, 'Prange', v['Prange'], pr)
    need(c['answerName'] == 'Log-rank z' and abs(c['answer'] - L['z']) < 1e-5 and abs(c['tolerance'] - round(max(0.005 * L['z'], 0.001), 4)) < 1e-12, f'{cid}: answer')
    need(c['lookup'] == LOOKUP, f'{cid}: lookup')
    g1 = re.search(r'S_\{\\text\{([^}]*)\}\}\(t\)=', c['hypotheses']['null'])[1]; g2 = re.search(r'=S_\{\\text\{([^}]*)\}\}\(t\)', c['hypotheses']['null'])[1]
    need(c['hypotheses']['alternative'] == f"H_A:S_{{\\text{{{g1}}}}}(t)\\ne S_{{\\text{{{g2}}}}}(t)", f'{cid}: alternative')
    sub = lambda s: s.replace('\\text{control}', '\\text{' + g1 + '}').replace('\\text{drug}', '\\text{' + g2 + '}')
    titles = [s['title'] for s in c['steps']]
    need(titles[0] == 'State the procedure and hypotheses' and titles[1].startswith('Numbers at risk at each ') and titles[2].startswith('Fraction ')
         and titles[3].startswith('Sum the observed minus expected ') and titles[4:] == ['Standard error of U_L', 'Compute the log-rank z', 'Read the critical value', 'Decision and P range'],
         f'{cid}: step titles {titles}')
    check_steps_common(c, 'logrank', titles)
    for i, s in enumerate(c['steps']):
        exp = [c['hypotheses']['null']] if i == 0 else [sub(x) for x in ref['steps'][i]['general']]
        need(s['general'] == exp, f'{cid}: general lines of step {i}')
    need(c['steps'][0]['work'] == [f"n_{{\\text{{{g1}}}}}={len(v[k1])},\\ n_{{\\text{{{g2}}}}}={len(v[k2])},\\ \\alpha=0.05"], f'{cid}: step 1 work')
    for w, r in zip(c['steps'][1]['work'], rows):
        need(w == f"t={tstr(r['t'])}:\\ n_{{\\text{{total}}}}={r['n1']}+{r['n2']}={r['n']},\\ d_{{\\text{{total}}}}={r['d1']}+{r['d2']}={r['d']}", f'{cid}: pooling line {w}')
    for w, r in zip(c['steps'][2]['work'], rows):
        need(w == f"t={tstr(r['t'])}:\\ n_{{\\text{{{g1}}}}}={r['n1']},\\ n_{{\\text{{{g2}}}}}={r['n2']},\\ f={r['d']}/{r['n']}={r3(r['f'])},\\ e={r['n1']}({r3(r['f'], 4)})={r3(r['e'])},\\ d-e={r['d1']}-{r3(r['e'])}={r3(r['de'])}", f'{cid}: expected line {w}')
    need(len(c['steps'][1]['work']) == len(rows) == len(c['steps'][2]['work']), f'{cid}: one line per event time')
    w = c['steps'][3]['work']
    terms = [float(x) for x in re.findall(NUMRE, w[0].split('=')[1])]
    need(np.allclose(terms, [round(r['de'], 3) for r in rows]), f'{cid}: U_L terms')
    last_num(cid, w[0], L['U'], 3, 'U_L')
    need(w[1] == f"\\sum d_{{\\text{{{g1}}},i}}={L['O1']},\\quad\\sum e_i={r3(L['E1'])}", f'{cid}: observed and expected sums')
    vw = c['steps'][4]['work']
    for w_, r in zip(vw, rows):
        need(w_ == f"t={tstr(r['t'])}:\\ \\frac{{{r['n1']}\\cdot{r['n2']}\\cdot{r['d']}({r['n']}-{r['d']})}}{{{r['n']}^2({r['n']}-1)}}={r3(r['v'])}", f'{cid}: variance line {w_}')
    need(vw[-1] == f"s^2_{{U_L}}={r3(L['V'])},\\quad s_{{U_L}}=\\sqrt{{{r3(L['V'])}}}={r3(L['s'])}", f'{cid}: s_UL line')
    need(c['steps'][5]['work'] == [f"z=\\frac{{{r3(abs(L['U']))}-0.500}}{{{r3(L['s'])}}}={r3(L['z'])}"], f'{cid}: z line')
    check_crit_step(c, c['steps'][6])
    dw = c['steps'][7]['work']
    need(dw[0] == f"z={r3(L['z'])}{'>' if rej else '<'}1.9600\\Rightarrow\\text{{{'reject' if rej else 'do not reject'} }}H_0", f'{cid}: decision line')
    need(dw[1].replace(' ', '').endswith(pr.replace(' ', '')), f'{cid}: P line {dw[1]} vs {pr}')
    m = re.fullmatch(rf't_\{{(0\.\d+)\}}\(\\infty\)=({NUMRE})<({NUMRE})<t_\{{(0\.\d+)\}}\(\\infty\)=({NUMRE})\\Rightarrow(0\.\d+)<P<(0\.\d+)', dw[1])
    if m:
        need(TINF[m[1]] == float(m[2]) and TINF[m[4]] == float(m[5]) and m[6] == m[4] and m[7] == m[1], f'{cid}: printed infinity-row values in {dw[1]}')
    else:
        need(dw[1] in (f"z={r3(L['z'])}<t_{{0.50}}(\\infty)=0.6745\\Rightarrow P>0.50", f"z={r3(L['z'])}>t_{{0.001}}(\\infty)=3.2905\\Rightarrow P<0.001"), f'{cid}: P line {dw[1]}')
    need(f'({pr})' in c['conclusion'] and (('rejected (' in c['conclusion'] and 'not rejected' not in c['conclusion']) == rej), f'{cid}: conclusion decision')
    need(('There is a difference' in c['conclusion']) == rej and ('no evidence of a difference' in c['conclusion']) == (not rej), f'{cid}: conclusion wording')
    need(f"U_L = {r3(L['U'])}, s_UL = {r3(L['s'])} and z = {r3(L['z'])}" in c['conclusion'], f'{cid}: conclusion numbers')
    return dict(kind='logrank', L=L, reject=rej, Prange=pr, g=(g1, g2), keys=(k1, k2))


def rprinted(x, exact, cid, what):
    """a value printed by R equals the exact value rounded to some number of decimals that shows at least 3 significant digits"""
    ok = False
    for d in range(0, 6):
        if abs(round(exact, d) - x) < 1e-12:
            sig = d + (int(math.floor(math.log10(abs(exact)))) + 1 if exact != 0 else 1)
            if sig >= 3 or (exact in (0.0, 1.0) and d >= 3) or (d >= 1 and abs(exact * 10 ** d - round(exact * 10 ** d)) < 1e-9):
                ok = True
    need(ok, f'{cid}: R printed {what} {x} does not match {exact}')


def check_routput(c):
    cid = c['id']; v = c['values']
    k1, k2 = group_keys(c, 2)
    ref = REFC['s26-marrow-routput']
    need(set(v) == {k1, k2, 'median', k2 + 'Last', 'survdiff', 'summaryPrinted'}, f'{cid}: values keys follow s26-marrow-routput')
    z = stats.norm.isf(0.025)
    rows1 = km(v[k1], z); rows2 = km(v[k2], z); L = logrank(v[k1], v[k2])
    SP = v['summaryPrinted']
    need(len(SP) == len(rows1) and len(c['table']['rows']) == len(rows1), f'{cid}: one summary row per event time')
    for P, r, tr in zip(SP, rows1, c['table']['rows']):
        need(P[0] == r['t'] and P[1] == r['n'] and P[2] == r['d'], f'{cid}: summary time/n.risk/n.event {P}')
        rprinted(P[3], r['S'], cid, 'survival'); rprinted(P[4], r['se'], cid, 'std.err'); rprinted(P[5], r['lo'], cid, 'lower'); rprinted(P[6], r['hi'], cid, 'upper')
        need(tr[0] == tstr(P[0]) and tr[1:] == P[1:], f'{cid}: table row {tr} vs summaryPrinted {P}')
    need(c['table']['headers'] == ref['table']['headers'], f'{cid}: headers')
    sd = v['survdiff']
    O = [L['O1'], L['O2']]; E = [L['E1'], L['E2']]
    chi = L['U'] ** 2 / L['V']; p = stats.chi2.sf(chi, 1)
    need(sd['N'] == [len(v[k1]), len(v[k2])] and sd['Observed'] == O and sd['df'] == 1, f'{cid}: survdiff N/Observed')
    for i in range(2):
        rprinted(sd['Expected'][i], E[i], cid, 'Expected'); rprinted(sd['OE2E'][i], (O[i] - E[i]) ** 2 / E[i], cid, '(O-E)^2/E'); rprinted(sd['OE2V'][i], chi, cid, '(O-E)^2/V')
    need(abs(sd['Chisq'] - round(chi, 1)) < 1e-9, f'{cid}: Chisq {sd["Chisq"]} vs {chi}')
    need(abs(sd['p'] - float(f'{p:.1g}')) < 1e-12 or abs(sd['p'] - float(f'{p:.2g}')) < 1e-12, f'{cid}: printed p {sd["p"]} vs {p}')
    m = med(rows1)
    cmp(cid, 'median', v['median'], m); cmp(cid, k2 + 'Last', v[k2 + 'Last'], rows2[-1]['S'])
    need(m is not None and c['answer'] == m and c['tolerance'] == 0.5, f'{cid}: answer')
    need(c['lookup'] is None, f'{cid}: lookup')
    for x in (sd['N'][0], sd['N'][1]):
        need(f'N = {sd["N"][0]} and {sd["N"][1]}' in c['context'], f'{cid}: N in context')
    need(f'Chisq = ' in c['context'] and f"p = " in c['context'] and f"Observed {O[0]} and {O[1]}" in c['context'], f'{cid}: survdiff in context')
    l2 = rows2[-1]
    need(f"time {tstr(l2['t'])}, n.risk {l2['n']}, n.event {l2['d']}" in c['context'], f'{cid}: group 2 last row in context')
    g1 = re.search(r'S_\{\\text\{([^}]*)\}\}\(t\)=', c['hypotheses']['null'])[1]
    titles = [s['title'] for s in c['steps']]
    need(titles[:2] == ['Match the output columns to the survival table', 'Plain confidence limits'] and titles[2].startswith('Median survival time of the ')
         and titles[3] == 'State the log-rank hypotheses' and titles[4].startswith('Read observed and expected ') and titles[5:] == ['Relate the chi-square to U_L and s_UL', 'Decision and conclusion'], f'{cid}: titles')
    check_steps_common(c, 'routput', titles)
    for i, s in enumerate(c['steps']):
        exp = [c['hypotheses']['null']] if i == 3 else ref['steps'][i]['general']
        need(s['general'] == exp, f'{cid}: general lines of step {i}')
    w = c['steps'][5]['work']
    cd = len(repr(sd['OE2V'][0]).split('.')[1]) if '.' in repr(sd['OE2V'][0]) else 0
    need(w[0] == f"\\left(\\frac{{{r3(L['U'])}}}{{{r3(L['s'])}}}\\right)^2={chi:.{cd}f}" and abs(round(chi, cd) - sd['OE2V'][0]) < 1e-12, f'{cid}: chi-square relation {w[0]}')
    need(w[1] == f"\\chi^2={sd['Chisq']},\\ \\nu=1", f'{cid}: chi-square line {w[1]}')
    rej = chi > CHI1
    need((p < 0.05) == rej, f'{cid}: exact p and chi-square disagree')
    need(c['steps'][6]['work'][0].endswith('\\text{reject }H_0' if rej else '\\text{do not reject }H_0'), f'{cid}: decision line')
    need(('reject' in c['steps'][6]['work'][0]) and (('<0.05' in c['steps'][6]['work'][0]) == rej), f'{cid}: decision comparison')
    mw = c['steps'][2]['work']
    for line in mw:
        for tt, sv in re.findall(r'\\hat S\((\d+)\)=([0-9.]+)', line):
            rr = [r for r in rows1 if r['t'] == float(tt)]
            need(len(rr) == 1 and abs(float(sv) - round(rr[0]['S'], len(sv.split('.')[1]))) < 1e-9, f'{cid}: median work value {tt} {sv}')
    need(re.search(rf"t_{{\\text{{median}}}}={tstr(m)}\\ ", mw[-1]) is not None, f'{cid}: median line')
    ow = c['steps'][4]['work']
    need(ow[0] == f"O_1={O[0]},\\ E_1={sd['Expected'][0]}" and ow[1] == f"O_2={O[1]},\\ E_2={sd['Expected'][1]}", f'{cid}: observed/expected lines {ow[:2]}')
    need(abs(sum(O) - sum(sd['Expected'])) < 0.011, f'{cid}: observed and expected totals')
    zc = (abs(L['U']) - 0.5) / L['s']
    need(f"z^2={zc:.3f}^2={zc ** 2:.{cd}f}" in c['steps'][5]['words'], f'{cid}: z squared in the words')
    return dict(kind='routput', L=L, reject=rej, chi=chi, p=p, zc=zc, rows1=rows1, rows2=rows2, median=m, sd=sd, keys=(k1, k2))


# ---------------------------------------------------------------- run over cases
R = {}; ids = set()
for c in D['cases']:
    cid = c['id']
    need(re.fullmatch(PREFIX + r'[a-z0-9-]+', cid) is not None and cid not in ids, f'{cid}: id'); ids.add(cid)
    need(set(c.keys()) == CASEKEYS, f'{cid}: case keys differ from the lecture cases {set(c.keys()) ^ CASEKEYS}')
    need(c['topic'] in METHODS and c['module'] == 26 and c['source'] == SRC, f'{cid}: topic/module/source')
    check_text(c)
    tp = template_of(c)
    R[cid] = dict(design=check_design, km=lambda c: check_kmlike(c, 'km'), lung=lambda c: check_kmlike(c, 'lung'), gait=lambda c: check_kmlike(c, 'gait'),
                  ci=check_ci, logrank=check_logrank, routput=check_routput)[tp](c)
    # every "Ŝ(t)=value" quoted in a work line equals the recomputed estimate to its printed decimals
    rr = R[cid].get('rows') if R[cid] else None
    rr = R[cid].get('rows1', rr) if R[cid] else rr
    if rr:
        for s_ in c['steps']:
            for line in s_['work']:
                for tt, sv in re.findall(r'\\hat S\((\d+(?:\.\d+)?)\)=([0-9]+\.[0-9]+)', line):
                    hit = [r for r in rr if abs(r['t'] - float(tt)) < 1e-9]
                    need(len(hit) == 1 and abs(float(sv) - round(hit[0]['S'], len(sv.split('.')[1]))) < 1e-9, f'{cid}: quoted estimate Ŝ({tt})={sv}')

from collections import Counter
cnt = Counter(c['topic'] for c in D['cases'])
need(len(D['cases']) == 10 and cnt == Counter({'s26design': 1, 's26km': 2, 's26median': 2, 's26ci': 2, 's26logrank': 2, 's26routput': 1}), f'method spread {cnt}')
need(len({c['title'] for c in D['cases']}) == 10, 'titles unique')
kinds = Counter(x['kind'] for x in R.values())
need(kinds['lung'] == 1 and kinds['gait'] == 1, 'one median case in each lecture layout (survival table only, and with confidence limits)')
tests = [x for x in R.values() if x['kind'] in ('logrank', 'routput')]
need(any(x['reject'] for x in tests) and any(not x['reject'] for x in tests), 'log-rank outcomes should be mixed')
need(any(r['d'] > 1 for x in R.values() if x['kind'] in ('km', 'lung', 'gait') for r in x['rows']), 'tied event times required')
need(sum(NWORK) >= 200, f'too few work-line checks {NWORK[0]}')

# ---------------------------------------------------------------- quiz questions
def opt_num(o):
    m = re.match(r'\\\((-?[0-9.]+)', o)
    return float(m[1]) if m else None


need(len(D['notes']) > 0, 'notes present')
qids = set()
for i, q in enumerate(D['questions'], 1):
    qid = q['id']
    need(qid == QPREFIX + '%02d' % i and qid not in qids, f'{qid}: id'); qids.add(qid)
    need(set(q) == {'id', 'module', 'topic', 'stem', 'options', 'correct', 'why', 'case', 'equations'}, f'{qid}: keys')
    need(q['module'] == 26 and q['topic'] in METHODS, f'{qid}: module/topic')
    need(len(q['options']) == 4 and len(set(q['options'])) == 4 and q['correct'] in (0, 1, 2, 3), f'{qid}: options')
    need(q['case'] is None or q['case'] in ids, f'{qid}: case')
    if q['case']:
        need(q['topic'] == [c['topic'] for c in D['cases'] if c['id'] == q['case']][0], f'{qid}: topic does not match its case')
    need(isinstance(q['equations'], list) and q['why'] and 1 <= len(re.findall(r'[.!?](\s|$)', q['why'])) <= 3, f'{qid}: why must be 1 to 3 sentences')
    need(not re.search(r'\bpictur|professor|lecture|slide|session \d', q['stem'] + q['why'] + ' '.join(q['options']), re.I), f'{qid}: banned word')
    need(not re.search(r"\byou\b|\bwe\b|let's", q['why'], re.I), f'{qid}: reader address in why')
need(len(D['questions']) == 10 and sum(1 for q in D['questions'] if q['case']) == 6, 'ten questions, six tied to cases')
need(len({q['correct'] for q in D['questions']}) == 4, 'correct index should vary over 0-3')
need({q['topic'] for q in D['questions']} == METHODS, 'quiz covers every method')
Q = {q['id']: q for q in D['questions']}


def keyed(qid, expected, wrongs=(), dec=None):
    """exactly one option equals the recomputed value (to the printed decimals), and it is the keyed one; named-mistake distractors are present"""
    q = Q[qid]; opts = q['options']
    def eq(o, v):
        x = opt_num(o)
        if x is None: return False
        lit = re.match(r'\\\((-?[0-9.]+)', o)[1]
        d = len(lit.split('.')[1]) if '.' in lit else 0
        return abs(x - round(v, d)) < 1e-9 if dec is None else abs(x - round(v, dec)) < 1e-9 and d == dec
    hits = [j for j, o in enumerate(opts) if eq(o, expected)]
    need(hits == [q['correct']], f'{qid}: keyed option should be the only one equal to {expected} (hits {hits}, correct {q["correct"]})')
    for w in wrongs:
        need(any(eq(o, w) for j, o in enumerate(opts) if j != q['correct']), f'{qid}: distractor {w} missing')


def keyed_text(qid, must):
    q = Q[qid]; o = q['options'][q['correct']]
    need(all(m in o for m in must), f'{qid}: keyed option {o!r} lacks {must}')
    need(sum(1 for x in q['options'] if all(m in x for m in must)) == 1, f'{qid}: more than one option fits {must}')
d = R['n26-ms-second-attack-design']; rows = d['rows']
n20 = [r['n'] for r in rows if r['t'] == 20][0]
keyed('m2-n26-qb01', n20, [10 - sum(r['d'] for r in rows if r['t'] < 20), n20 + 1, n20 - 1])
need(n20 == d['n'] and [c for c in D['cases'] if c['id'] == 'n26-ms-second-attack-design'][0]['answer'] == n20, 'qb01 matches the case answer')
k = R['n26-zebra-finch-song-km']; rows = k['rows']; T, E = parse(k['times'])
keep = [r['S'] for r in km(['35+' if x == '14+' else x for x in k['times']]) if r['t'] == 17][0]
keyed('m2-n26-qb02', [r['S'] for r in rows if r['t'] == 17][0], [(T > 17).sum() / len(T), keep, [r['S'] for r in rows if r['t'] == 12][0]])
g = R['n26-concussion-symptoms-median']; rows = g['rows']; j = [r['t'] for r in rows].index(g['median'])
need(abs(rows[j]['S'] - 0.5) < 1e-12, 'qb03 case must reach exactly 0.5')
keyed('m2-n26-qb03', g['median'], [rows[j + 1]['t'], rows[j - 1]['t'], (g['median'] + rows[j + 1]['t']) / 2])
need(f"exactly {r3(rows[j]['S'])} at {tstr(g['median'])} days" in Q['m2-n26-qb03']['stem'], 'qb03 stem')
p = R['n26-parkinson-first-fall-ci']; r = [x for x in p['rows'] if x['t'] == 7][0]
need(f"\\hat S(7)={r3(r['S'])}" in Q['m2-n26-qb04']['stem'] and f"s_{{\\hat S(7)}}={r3(r['se'])}" in Q['m2-n26-qb04']['stem'], 'qb04 stem')
keyed('m2-n26-qb04', r['S'] - TINF['0.05'] * r['se'], [r['S'] - TINF['0.10'] * r['se'], r['S'] - TINF['0.01'] * r['se'], r['S'] - 1.96 * r['se'] ** 2])
L = R['n26-kainate-seizure-logrank']['L']
keyed('m2-n26-qb05', L['U'], [L['E1'], abs(L['U']) - 0.5, L['V']])
w = R['n26-bipolar-episode-routput']; L = w['L']
need(f"(O−E)^2/V = {w['chi']:.2f}" in Q['m2-n26-qb06']['stem'] and abs(round(w['chi'], 2) - w['sd']['OE2V'][0]) < 1e-12, 'qb06 stem matches the printed survdiff column')
keyed('m2-n26-qb06', w['zc'], [math.sqrt(w['chi']), w['chi'], w['zc'] ** 2])
keyed_text('m2-n26-qb07', ['(0.778, 1.000)', 'cannot be larger than 1'])
keyed_text('m2-n26-qb08', ['without the one-half continuity correction'])
keyed_text('m2-n26-qb09', ["own entry"])
keyed_text('m2-n26-qb10', ['expected', 'curves are the same'])
need(any(x['kind'] == 'ci' and med_ci(x['rows'])[1] is None for x in R.values()), 'a case whose upper limit for the median is not reached is required')

if errors:
    print('\n'.join(errors)); print(f'{len(errors)} PROBLEMS'); sys.exit(1)
print(f'session26b OK: {len(D["cases"])} cases, {len(D["questions"])} questions, {NWORK[0]} work-line checks, all values recomputed, printed critical values verified')
