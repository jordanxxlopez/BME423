"""Check script for authoring/memorize_examples/session25.json (run with NumPy/SciPy). Exits 0 when every number checks."""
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


# ---- Session 25 specific checks: every number from the raw inputs ----
import itertools, collections
import numpy as np
from scipy import stats
HERE = pathlib.Path(__file__).resolve().parent
exs = {e['title']: e for e in load(HERE / 'session25.json')['examples']}
if set(exs) != {'Kruskal-Wallis test', 'Friedman test'}: fail('problem types changed')
for e in exs.values():
    check_example_arithmetic(e)

# Kruskal-Wallis, mood scores in three exercise groups (Session 25 pages 16 to 18)
ex = exs['Kruskal-Wallis test']
g = [np.array([float(r[c]) for r in ex['table']['rows']]) for c in range(3)]
if [list(x) for x in g] != [[23, 26, 29, 37, 44, 49, 51, 58], [22, 27, 30, 39, 46, 48, 52, 65], [38, 50, 56, 57, 59, 60, 62, 66]]:
    fail('mood table changed')
allv = np.concatenate(g); N = len(allv); k = 3
if len(set(allv)) != N: fail('mood data have ties')
rk = stats.rankdata(allv); parts = [rk[0:8], rk[8:16], rk[16:24]]
txt = ' '.join(all_work(ex))
for name, p in zip(['no exercise', 'jog 20', 'jog 60'], parts):
    if f'\\text{{{name}}}\\ \\ ' + ',\\ '.join(f'{v:g}' for v in sorted(p)) not in txt: fail(f'{name} ranks wrong')
R = [p.sum() for p in parts]; Rbar_t = [r / 8 for r in R]; Rbar = (N + 1) / 2
for r in R: shows(ex, r, 0, 'rank sum')
for r in Rbar_t: shows(ex, r, 2 if r % 1 else 0, 'mean rank')
shows(ex, Rbar, 1, 'overall mean rank')
D = sum(8 * (r - Rbar) ** 2 for r in Rbar_t); H = 12 * D / (N * (N + 1))
shows(ex, D, 0, 'D'); shows(ex, H, 2, 'H')
h_sp = stats.kruskal(*g)
if abs(h_sp.statistic - H) > 1e-9: fail('H differs from scipy kruskal')
printed('chi2 0.05 df 2', 5.991, stats.chi2.ppf(0.95, 2), 3)
printed('chi2 0.025 df 2', 7.378, stats.chi2.ppf(0.975, 2), 3)
if not (0.025 < h_sp.pvalue < 0.05): fail('KW P not in 0.025 to 0.05')

# Friedman, the same study within subjects (Session 25 pages 19 to 21)
ex = exs['Friedman test']
X = np.array([[float(v) for v in r[1:]] for r in ex['table']['rows']])
if X.tolist() != [[25, 37, 61], [42, 41, 64], [19, 65, 62], [23, 28, 47], [44, 42, 55], [16, 25, 32], [39, 61, 58], [27, 43, 65]]:
    fail('within-subject mood table changed')
n, k = X.shape
if any(len(set(row)) < k for row in X): fail('within-subject ties present')
RK = np.array([stats.rankdata(row) for row in X])
txt = ' '.join(all_work(ex))
for name, col in zip(['no exercise', 'jog 20', 'jog 60'], RK.T):
    if f'\\text{{{name} ranks}}\\ \\ ' + ',\\ '.join(f'{v:g}' for v in col) not in txt: fail(f'{name} within-subject ranks wrong')
Rt = RK.sum(axis=0)
for r in Rt: shows(ex, r, 0, 'rank sum')
shows(ex, n * (k + 1) / 2, 0, 'expected rank sum'); shows(ex, (Rt ** 2).sum(), 0, 'sum of squares')
chi = 12 / (n * k * (k + 1)) * (Rt ** 2).sum() - 3 * n * (k + 1)
shows(ex, chi, 0, 'chi_r^2')
f_sp = stats.friedmanchisquare(*X.T)
if abs(f_sp.statistic - chi) > 1e-9: fail('chi_r^2 differs from scipy friedman')

# exact Friedman distribution for k 3 by enumeration, to check the printed table rows used
def friedman_exact(n, k):
    perms = list(itertools.permutations(range(1, k + 1)))
    d = collections.Counter({tuple([0] * k): 1})
    for _ in range(n):
        nd = collections.Counter()
        for s, c in d.items():
            for p in perms:
                nd[tuple(a + b for a, b in zip(s, p))] += c
        d = nd
    tot = sum(d.values())
    return lambda v: sum(c for s, c in d.items() if 12 / (n * k * (k + 1)) * sum(r * r for r in s) - 3 * n * (k + 1) >= v - 1e-9) / tot
P8 = friedman_exact(8, 3)
printed('Friedman k3 n8 6.25 P', 0.047, P8(6.25), 3)
printed('Friedman k3 n8 9.00 P', 0.010, P8(9.00), 3)
if not (chi >= 9.00): fail('Friedman decision wrong')
finish(25)
