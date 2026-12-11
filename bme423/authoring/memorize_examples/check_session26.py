"""Check script for authoring/memorize_examples/session26.json (run with NumPy/SciPy). Exits 0 when every number checks."""
# ---- shared LaTeX arithmetic checker (copied into each check_session{N}.py) ----
import json, math, re, sys, pathlib

FAILS = []
NCHECK = [0]

def fail(msg):
    FAILS.append(msg)

def _match_brace(s, i):
    """s[i] == '{'; return index of matching '}'."""
    depth = 0
    for j in range(i, len(s)):
        if s[j] == '{':
            depth += 1
        elif s[j] == '}':
            depth -= 1
            if depth == 0:
                return j
    raise ValueError('unbalanced braces')

def _arg(s, i):
    """Read one TeX argument starting at s[i]: {...} or one character. Return (text, next index)."""
    while i < len(s) and s[i] == ' ':
        i += 1
    if s[i] == '{':
        j = _match_brace(s, i)
        return s[i + 1:j], j + 1
    return s[i], i + 1

def tex_to_py(s):
    s = s.replace('\\left', '').replace('\\right', '').replace('\\big', '').replace('\\Big', '')
    s = s.replace('\\,', '').replace('\\ ', '').replace('\\!', '').replace('~', '')
    s = s.replace('\\cdot', '*').replace('\\times', '*')
    out, i = '', 0
    while i < len(s):
        if s.startswith('\\frac', i) or s.startswith('\\dfrac', i):
            i += 5 if s.startswith('\\frac', i) else 6
            a, i = _arg(s, i)
            b, i = _arg(s, i)
            out += '((' + tex_to_py(a) + ')/(' + tex_to_py(b) + '))'
        elif s.startswith('\\sqrt', i):
            i += 5
            a, i = _arg(s, i)
            out += 'sqrt(' + tex_to_py(a) + ')'
        elif s[i] == '^':
            a, i = _arg(s, i + 1)
            out += '**(' + tex_to_py(a) + ')'
        elif s[i] == '{':
            j = _match_brace(s, i)
            out += '(' + tex_to_py(s[i + 1:j]) + ')'
            i = j + 1
        else:
            out += s[i]
            i += 1
    out = out.replace('[', '(').replace(']', ')')
    for _ in range(3):
        out = re.sub(r'\|([^|]+)\|', r'abs(\1)', out)
    out = re.sub(r'(\d|\))\s*\(', r'\1*(', out)
    out = out.replace('abs*(', 'abs(').replace('sqrt*(', 'sqrt(')
    return out

ALLOWED = re.compile(r'^(?:[\d\.\+\-\*/\(\)\s]|abs|sqrt)+$')
LIT = re.compile(r'^\s*-?\d+(?:\.\d+)?\s*$')

def value(seg):
    seg = seg.strip()
    if not seg:
        return None
    try:
        py = tex_to_py(seg)
    except Exception:
        return None
    if not ALLOWED.match(py) or not re.search(r'\d', py):
        return None
    try:
        return float(eval(py, {'__builtins__': {}}, {'sqrt': math.sqrt, 'abs': abs}))
    except Exception:
        return None

def ulp(seg):
    seg = seg.strip()
    if LIT.match(seg):
        return 10 ** -(len(seg.split('.')[1]) if '.' in seg else 0)
    return 0.0

REL = re.compile(r'(\\approx|\\le|\\ge|\\ne|=|<|>)')

def split_top(s, seps):
    """Split s on any of seps that sit outside braces."""
    parts, depth, cur, i = [], 0, '', 0
    while i < len(s):
        c = s[i]
        if c == '{':
            depth += 1
        elif c == '}':
            depth -= 1
        hit = next((p for p in seps if depth == 0 and s.startswith(p, i)), None)
        if hit:
            parts.append(cur); cur = ''; i += len(hit); continue
        cur += c; i += 1
    parts.append(cur)
    return parts

def check_chain(line, where):
    toks = []  # alternating segment, relation
    depth, cur, i = 0, '', 0
    while i < len(line):
        c = line[i]
        if c == '{': depth += 1
        elif c == '}': depth -= 1
        m = REL.match(line, i) if depth == 0 else None
        if m and not line.startswith('\\left', i):
            toks.append(cur); toks.append(m.group(1)); cur = ''; i = m.end(); continue
        cur += c; i += 1
    toks.append(cur)
    segs, rels = toks[0::2], toks[1::2]
    vals = [value(s) for s in segs]
    ulps = [ulp(s) for s in segs]
    # symbols joined by '=' to a number take that number
    for _ in range(2):
        for k, r in enumerate(rels):
            if r == '=':
                if vals[k] is None and vals[k + 1] is not None: vals[k] = vals[k + 1]; ulps[k] = ulps[k + 1]
                if vals[k + 1] is None and vals[k] is not None: vals[k + 1] = vals[k]; ulps[k + 1] = ulps[k]
    for k, r in enumerate(rels):
        a, b = vals[k], vals[k + 1]
        if a is None or b is None:
            continue
        NCHECK[0] += 1
        tol = max(ulps[k], ulps[k + 1], 2e-4 * max(abs(a), abs(b)), 1e-9)
        ok = {'=': abs(a - b) <= tol, '\\approx': abs(a - b) <= max(tol, 0.01 * abs(b)),
              '<': a < b, '>': a > b, '\\le': a <= b + 1e-12, '\\ge': a >= b - 1e-12, '\\ne': a != b}[r]
        if not ok:
            fail(f'{where}: "{segs[k].strip()}" {r} "{segs[k + 1].strip()}" is false ({a} vs {b}) in {line}')

def check_work_line(line, where):
    if '\\texttt' in line:
        return
    for part in line.split('\\Rightarrow'):
        for item in split_top(part, [',\\quad', ',\\qquad', '\\qquad', '\\quad', ',\\ ']):
            check_chain(item, where)

def load(path):
    return json.loads(pathlib.Path(path).read_text())

def all_work(ex):
    return [w for st in ex['steps'] for w in st.get('work', [])]

def check_example_arithmetic(ex):
    for k, st in enumerate(ex['steps']):
        for w in st.get('work', []):
            check_work_line(w, f'{ex["title"]} step {k + 1}')

def shows(ex, x, dec, label=''):
    """Assert the number x, rounded to dec places, is written in this example's work lines."""
    txt = ' '.join(all_work(ex)) + ' ' + ex.get('prompt', '')
    s = f'{x:.{dec}f}'
    if s.startswith('-0.') and float(s) == 0:
        s = s[1:]
    if s not in txt:
        fail(f'{ex["title"]}: expected {label or "value"} {s} in the work')

def printed(name, printed_value, exact, decimals):
    """A printed table value must equal the exact SciPy value within table rounding."""
    NCHECK[0] += 1
    if abs(printed_value - exact) > 0.5 * 10 ** -decimals + 1e-9:
        fail(f'table value {name}: printed {printed_value}, exact {exact:.6f}')

def finish(N):
    if FAILS:
        print('\n'.join(FAILS)); print(f'Session {N}: {len(FAILS)} problems'); sys.exit(1)
    print(f'Session {N}: all {NCHECK[0]} checks pass')
    sys.exit(0)
# ---- end shared checker ----


# ---- Session 26 specific checks: every number from the raw inputs ----
import numpy as np
from scipy import stats
HERE = pathlib.Path(__file__).resolve().parent
exs = {e['title']: e for e in load(HERE / 'session26.json')['examples']}
TITLES = {'Survival table and Kaplan-Meier curve', 'Standard error and 95% confidence interval of the survival',
          '95% confidence interval for the median survival time', 'Log-rank test', 'Reading R survival output'}
if set(exs) != TITLES: fail('problem types changed')
for e in exs.values():
    check_example_arithmetic(e)

def km(times, events):
    """Kaplan-Meier from raw (time, event) lists. Censored people at a death time count as at risk there."""
    times = np.asarray(times, float); events = np.asarray(events, int)
    out, S, acc = [], 1.0, 0.0
    for t in sorted(set(times[events == 1])):
        n = int((times >= t).sum()); d = int(((times == t) & (events == 1)).sum())
        S *= (n - d) / n; acc += d / (n * (n - d))
        out.append((t, n, d, (n - d) / n, S, d / (n * (n - d)), S * math.sqrt(acc) if n > d else float('nan')))
    return out

def parse(tok):
    tok = tok.strip()
    return (float(tok[:-1]), 0) if tok.endswith('+') else (float(tok), 1)

z05 = stats.norm.ppf(0.975); z02 = stats.norm.ppf(0.99)
printed('t inf 0.05', 1.9600, z05, 4); printed('t inf 0.02', 2.3263, z02, 4)

# 1. Homework 4 Problem 3
ex = exs['Survival table and Kaplan-Meier curve']
tv = [parse(r[1]) for r in ex['table']['rows']]
if [r[1] for r in ex['table']['rows']] != ['22', '39+', '44', '58', '44', '39', '65', '83+', '32', '39', '50', '28+', '22', '39']:
    fail('HW4 data changed')
K = km([a for a, b in tv], [b for a, b in tv])
if [(int(t), n, d) for t, n, d, *_ in K] != [(22, 14, 2), (32, 11, 1), (39, 10, 3), (44, 6, 2), (50, 4, 1), (58, 3, 1), (65, 2, 1)]:
    fail('HW4 n and d wrong')
for t, n, d, F, S, *_ in K:
    shows(ex, F, 5, f'F at {t}'); shows(ex, S, 5, f'S at {t}')
med = min(t for t, n, d, F, S, *_ in K if S <= 0.5)
if med != 44: fail('HW4 median wrong')

# 2 and 3. Plutonians: raw times rebuilt from the table rows
ex = exs['Standard error and 95% confidence interval of the survival']
pl = {'J': '2', 'H': '6', 'A': '7', 'C': '7', 'I': '7+', 'F': '8', 'G': '9', 'E': '11+', 'B': '12', 'D': '12+'}
tv = [parse(v) for v in pl.values()]
K = km([a for a, b in tv], [b for a, b in tv])
rows = {r[1]: r for r in ex['table']['rows'] if r[2]}
for t, n, d, F, S, term, se in K:
    r = rows[f'{t:g}']
    if (int(r[2]), int(r[3])) != (n, d): fail(f'Plutonian n, d at {t}')
    if abs(float(r[4]) - F) > 5e-4 or abs(float(r[5]) - S) > 5e-4: fail(f'Plutonian F or S at {t}')
t7 = K[2]
for x in [K[0][5], K[1][5], K[2][5]]: shows(ex, x, 5, 'term')
shows(ex, t7[6], 4, 'SE at 7')
lo, hi = t7[4] - z05 * t7[6], t7[4] + z05 * t7[6]
if abs(lo - 0.2964) > 2e-4 or abs(hi - 0.9036) > 2e-4: fail('CI at 7')
shows(ex, lo, 3, 'lower'); shows(ex, hi, 3, 'upper')

ex = exs['95% confidence interval for the median survival time']
txt = ' '.join(all_work(ex))
for t, n, d, F, S, term, se in K:
    shows(ex, se, 5, f'SE at {t}'); shows(ex, S - 1.96 * se, 4, f'lower {t}'); shows(ex, S + 1.96 * se, 4, f'upper {t}')
lower = [max(0, S - z05 * se) for *_, S, term, se in K]; upper = [min(1, S + z05 * se) for *_, S, term, se in K]
times = [t for t, *_ in K]
med = min(t for t, n, d, F, S, *_ in K if S <= 0.5)
lo_t = min(t for t, v in zip(times, lower) if v <= 0.5); hi_t = min(t for t, v in zip(times, upper) if v <= 0.5)
if (med, lo_t, hi_t) != (8, 7, 12): fail(f'median CI {med} {lo_t} {hi_t}')
if txt.count('upper set to') != 2 or txt.count('lower set to') != 1: fail('truncation marks wrong')

# 4. Log-rank, bone marrow data rebuilt from the raw table
ex = exs['Log-rank test']
A, B = [], []
for r in ex['table']['rows']:
    for (m, c), L in (((r[0], r[1]), A), ((r[2], r[3]), B)):
        if m:
            t, e = parse(m); L += [(t, e)] * int(c)
if len(A) != 33 or len(B) != 21: fail('group sizes')
tA = np.array([a for a, b in A]); eA = np.array([b for a, b in A]); tB = np.array([a for a, b in B]); eB = np.array([b for a, b in B])
U = V = 0.0; nrow = 0; txt = ' '.join(all_work(ex))
for t in sorted(set(tA[eA == 1]) | set(tB[eB == 1])):
    na = int((tA >= t).sum()); nb = int((tB >= t).sum())
    da = int(((tA == t) & (eA == 1)).sum()); db = int(((tB == t) & (eB == 1)).sum())
    d = da + db; n = na + nb; e = na * d / n; v = na * nb * d * (n - d) / (n * n * (n - 1))
    U += da - e; V += v; nrow += 1
    if f't={t:g}\\quad d_A={da},\\ n_A={na},\\quad d_B={db},\\ n_B={nb},\\quad d={d},\\ n={n}' not in txt: fail(f'log-rank row {t:g}')
    shows(ex, d / n, 4, f'f {t:g}'); shows(ex, e, 4, f'e {t:g}'); shows(ex, v, 4, f'v {t:g}')
if nrow != 18: fail('death times')
z = (abs(U) - 0.5) / math.sqrt(V)
shows(ex, U, 4, 'U_L'); shows(ex, V, 4, 'V'); shows(ex, math.sqrt(V), 4, 's'); shows(ex, z, 3, 'z')
if not (z02 > z > z05): fail('log-rank P range')
# cross-check against the chi-square form that R survdiff prints
if abs(U * U / V - 5.48) > 0.005: fail('chi-square does not match survdiff 5.48')
if abs(stats.chi2.sf(U * U / V, 1) - 0.02) > 0.005: fail('survdiff P')

# 5. R output: recompute the autologous curve from the same raw data
ex = exs['Reading R survival output']
K = km(tA, eA)
for r in ex['table']['rows'][:6]:
    t = float(r[0]); row = next(k for k in K if k[0] == t)
    if (row[1], row[2]) != (int(r[1]), int(r[2])): fail(f'R n.risk/n.event at {t:g}')
    if abs(row[4] - float(r[3])) > 5e-4: fail(f'R survival at {t:g}: {row[4]}')
    if abs(row[6] - float(r[4])) > 5e-4: fail(f'R std.err at {t:g}')
    if abs(row[4] - z05 * row[6] - float(r[5])) > 5e-5: fail(f'R lower at {t:g}')
    if abs(min(1, row[4] + z05 * row[6]) - float(r[6])) > 5e-4: fail(f'R upper at {t:g}')
if min(k[0] for k in K if k[4] <= 0.5) != 17: fail('R median')
obs = int(eA.sum()); exp_ = obs - U
if obs != 26 or abs(exp_ - 19.4) > 0.05 or abs((len(eB) and eB.sum()) - 8) > 0: fail('observed/expected')
shows(ex, U * U / V, 3, 'chi-square from U')
finish(26)
