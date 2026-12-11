"""Independent check of authoring/module2/neuro/session25a.json (Kruskal-Wallis and Friedman, Session 25).

Recomputes every answer and every `values` entry from the raw table of each case with NumPy/SciPy (ranks with
averaged ties, rank sums, mean ranks, D, H, tie correction factors, chi_r^2), cross-checks each statistic with
scipy.stats.kruskal or scipy.stats.friedmanchisquare, checks every cutoff against a transcription of the printed
class tables (the chi-square transcription against SciPy, the Friedman table against the exact permutation
distribution), re-evaluates the arithmetic of the work lines, checks ids, key sets, symbols, step titles and
general lines against the lecture case of the same method, the wording rules, and recomputes the keyed option of
every numeric quiz question (exactly one option carries the right value).
Run: /Users/jordanlopez/fsl/bin/python3 authoring/module2/neuro/check_session25a.py
Exits 0 when everything passes.
"""
FILE = 'session25a.json'
REFPATH = 'ref/session25.json'
SRC = 'Original neuroscience practice example'
PREFIX = r'n25-'
QPREFIX = 'm2-n25-qa'
BANNED_SETTING = []
import json, os, re, sys, math, itertools
import numpy as np
from scipy import stats
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, FILE), encoding='utf-8'))
REF = json.load(open(os.path.join(HERE, REFPATH), encoding='utf-8'))
errors = []
NWORK = [0]


def need(cond, msg):
    if not cond:
        errors.append(msg)


def close(a, b, rel=1e-9, ab=1e-9):
    return abs(a - b) <= max(ab, rel * max(abs(a), abs(b)))


METHODS = {m['id'] for m in REF['methods']}
REFC = {c['id']: c for c in REF['cases']}
# key families of the lecture cases (values keys, symbols, step titles)
FAM = {'kw': REFC['s25-mood-kw'], 'kwties': REFC['s25-orig-pain-kwties'], 'fr': REFC['s25-fev1-friedman'],
       'frties': REFC['s25-orig-itch-friedties'], 'frchi': REFC['s25-orig-sleep-friedchi'], 'fr4': REFC['s25-orig-lactate-friedk4']}
CASEKEYS = set(REFC['s25-mood-kw'].keys())
need(all(set(c.keys()) == CASEKEYS for c in REF['cases']), 'ref case key sets differ')

# ---------------------------------------------------------------- printed class tables (transcribed)
CHI = {2: {'0.100': 4.605, '0.050': 5.991, '0.025': 7.378, '0.010': 9.210, '0.005': 10.597},
       3: {'0.100': 6.251, '0.050': 7.815, '0.025': 9.348, '0.010': 11.345, '0.005': 12.838},
       4: {'0.100': 7.779, '0.050': 9.488, '0.025': 11.143, '0.010': 13.277, '0.005': 14.860},
       5: {'0.100': 9.236, '0.050': 11.070, '0.025': 12.833, '0.010': 15.086, '0.005': 16.750}}
for nu, row in CHI.items():
    for col, val in row.items():
        need(abs(stats.chi2.isf(float(col), nu) - val) < 6e-4, f'chi-square table transcription row {nu} column {col}')
# Table 10-14 (k = 3 from sources/tables/Friedman_ChiSquared_Table.pdf, k = 4 P values from sources/session25.pdf page 11)
F3 = {3: [(6.00, .028)], 4: [(6.50, .042), (8.00, .005)], 5: [(5.20, .093), (6.40, .039), (8.40, .008)], 6: [(5.33, .072), (6.33, .052), (9.00, .008)],
      7: [(6.00, .051), (8.86, .008)], 8: [(6.25, .047), (9.00, .010)], 9: [(6.22, .048), (8.67, .010)], 10: [(6.20, .046), (8.60, .012)],
      11: [(6.54, .043), (8.91, .011)], 12: [(6.17, .050), (8.67, .011)], 13: [(6.00, .050), (8.67, .012)], 14: [(6.14, .049), (9.00, .010)],
      15: [(6.40, .047), (8.93, .010)]}
F4 = {2: [(6.00, .042)], 3: [(7.00, .054), (8.20, .017)], 4: [(7.50, .054), (9.30, .011)], 5: [(7.80, .049), (9.96, .009)],
      6: [(7.60, .043), (10.20, .010)], 7: [(7.63, .051), (10.37, .009)], 8: [(7.65, .049), (10.35, .010)]}
# printed P values that differ from the exact permutation P by more than table rounding (kept as printed, flagged in notes)
PRINTED_OFF = {(3, 12, 6.17): 0.0510, (4, 4, 7.50): 0.0517, (4, 5, 7.80): 0.0443, (4, 7, 10.37): 0.0102}


def exact_fried(n, k):
    perms = list(itertools.permutations(range(1, k + 1))); dist = {tuple([0] * k): 1}
    for _ in range(n):
        nd = defaultdict(int)
        for st, c in dist.items():
            for p in perms:
                nd[tuple(a + b for a, b in zip(st, p))] += c
        dist = nd
    tot = len(perms) ** n; out = defaultdict(float)
    for st, c in dist.items():
        out[round(12 / (n * k * (k + 1)) * sum(x * x for x in st) - 3 * n * (k + 1), 6)] += c / tot
    return out


EXACT_CACHE = {}


def check_printed_row(k, n):
    if (k, n) in EXACT_CACHE:
        return
    d = exact_fried(n, k); EXACT_CACHE[(k, n)] = d
    for v, p in (F3 if k == 3 else F4)[n]:
        ex = sum(q for c, q in d.items() if c >= v - 0.006)
        if (k, n, v) in PRINTED_OFF:
            need(abs(ex - PRINTED_OFF[(k, n, v)]) < 1e-4, f'printed-table discrepancy record k={k} n={n} {v}')
        else:
            need(abs(ex - p) < 0.0015, f'Friedman table k={k} n={n} {v} printed P={p} vs exact {ex:.4f}')


def cmp_values(cid, got, exp):
    need(set(got) == set(exp), f'{cid}: values keys differ {set(got) ^ set(exp)}')
    for k, e in exp.items():
        gv = got.get(k)
        if isinstance(e, str):
            need(gv == e, f'{cid}: values.{k} {gv!r} != {e!r}')
        elif isinstance(e, (list, tuple)):
            def flat(x):
                return [float(z) for y in x for z in (flat(y) if isinstance(y, (list, tuple)) else [y])]
            shape = lambda x: [shape(y) for y in x] if isinstance(x, (list, tuple)) else 0
            need(gv is not None and shape(gv) == shape(list(e)) and np.allclose(flat(gv), flat(e), rtol=1e-9, atol=1e-9), f'{cid}: values.{k} {gv} != {e}')
        else:
            need(gv is not None and close(float(gv), float(e)), f'{cid}: values.{k} {gv} != {e}')


# ---------------------------------------------------------------- work-line arithmetic
def to_py(s):
    s = s.replace('\\left', '').replace('\\right', '').replace('\\ ', '').replace('\\quad', '').replace('\\cdot', '*')
    for _ in range(6):
        s = re.sub(r'\\frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', s)
    s = re.sub(r'\^(\d)', r'**\1', s)
    s = re.sub(r'(\d|\))\(', r'\1*(', s)
    return s


def numeric(s):
    p = to_py(s).strip()
    if not p or not re.fullmatch(r'[0-9+\-*/(). ]*', p) or not re.search(r'\d', p):
        return None
    try:
        r = eval(p, {'__builtins__': {}}, {})
    except Exception:
        return None
    return r if isinstance(r, (int, float)) else None


def split_top(s, sep):
    out, depth, cur, i = [], 0, '', 0
    while i < len(s):
        ch = s[i]
        if ch in '({':
            depth += 1
        elif ch in ')}':
            depth -= 1
        if depth == 0 and s.startswith(sep, i):
            out.append(cur); cur = ''; i += len(sep); continue
        cur += ch; i += 1
    return out + [cur]


NUMRE = r'-?\d+(?:\.\d+)?'


def check_work_line(cid, line):
    head = line.split('\\Rightarrow')[0]
    head = re.sub(r'^\\text\{[^}]*\}\\ ', '', head)
    for part in split_top(head, ',\\quad '):
        for sub in split_top(part, ',\\ '):
            if ':\\ ' in sub:
                sub = sub.split(':\\ ')[-1]
            vals = [numeric(x) for x in split_top(sub, '=')]
            vals = [x for x in vals if x is not None]
            if len(vals) > 1:
                NWORK[0] += 1
                need(all(abs(a - vals[0]) <= max(1e-4, 5e-5 * abs(vals[0])) for a in vals[1:]), f'{cid}: work arithmetic {line} {vals}')
    # inequality and equality chains between plain numbers
    for chain in re.findall(rf'(?<![\w.{{^_]){NUMRE}(?:[<>]{NUMRE})+(?![\w.])', head):
        nums = [float(x) for x in re.findall(NUMRE, chain)]; ops = re.findall(r'[<>]', chain)
        NWORK[0] += 1
        need(all((a < b) if o == '<' else (a > b) for a, b, o in zip(nums, nums[1:], ops)), f'{cid}: inequality {chain} in {line}')
    for a, b in re.findall(rf'=({NUMRE})=({NUMRE})\\ \(P', head):
        NWORK[0] += 1; need(close(float(a), float(b), 0, 1e-9), f'{cid}: equality {line}')
    for a, o, b in re.findall(rf'=({NUMRE})([<>])\\chi\^2_\{{0\.05\}}\(\d\)=({NUMRE})', head):
        NWORK[0] += 1; need((float(a) > float(b)) == (o == '>'), f'{cid}: comparison {line}')
    for a, nu, v in re.findall(r'\\chi\^2_\{(0\.\d+)\}\((\d)\)=([0-9.]+)', line):
        NWORK[0] += 1; col = {'0.05': '0.050', '0.025': '0.025', '0.01': '0.010', '0.005': '0.005', '0.10': '0.100'}[a]
        need(close(CHI[int(nu)][col], float(v), 0, 1e-9), f'{cid}: printed chi-square value {line}')
    # the P bracket after \Rightarrow must agree with the bracketing numbers
    m = re.fullmatch(rf'({NUMRE})<({NUMRE})<({NUMRE})\\Rightarrow([0-9.]+)<P<([0-9.]+)', line)
    if m:
        lo_v, hi_v = float(m[1]), float(m[3]); pa, pb = float(m[4]), float(m[5])
        NWORK[0] += 1
        need(lo_v < float(m[2]) < hi_v and pa < pb, f'{cid}: P bracket {line}')


def check_text(c):
    cid = c['id']
    strict = [c['conclusion'], c['hypotheses']['nullWords'], c['hypotheses']['alternativeWords']] + [s['words'] for s in c['steps']]
    for tx in strict:
        need(':' not in tx and ';' not in tx, f'{cid}: colon or semicolon in "{tx[:70]}"')
        need(not re.search(r'\bsimply\b|\bjust\b|\bnote that\b|\brecall that\b|it is important to', tx, re.I), f'{cid}: filler in "{tx[:70]}"')
        need(not re.search(r"\byou\b|\byour\b|\bwe\b|\bour\b|\blet's\b|\bus\b", tx, re.I), f'{cid}: reader address in "{tx[:70]}"')
    for tx in strict + [c['context'], c['title'], c['unit']] + c['tasks'] + c['table']['headers'] + [s['title'] for s in c['steps']]:
        need(not re.search(r'\bpictur', tx, re.I) and not re.search(r'professor|lecture|slide|session \d|in class', tx, re.I), f'{cid}: banned word in "{tx[:70]}"')
        need(not re.search(r'normally distributed', tx), f'{cid}: Normally needs a capital N in "{tx[:70]}"')
        for bad in BANNED_SETTING:
            need(not re.search(bad, tx, re.I), f'{cid}: setting word {bad} in "{tx[:70]}"')
    need(c['hypotheses']['nullWords'].startswith('There is no difference'), f'{cid}: null in words')
    nw = c['hypotheses']['nullWords']; proc = c['steps'][1 if c['steps'][0]['title'] == 'Choose the statistical test' else 0]
    need(('The null hypothesis is that ' + nw[0].lower() + nw[1:]) in proc['words'], f'{cid}: null in words not stated in the procedure step')
    need(c['hypotheses']['null'] in c['steps'][1 if c['steps'][0]['title'] == 'Choose the statistical test' else 0]['general'], f'{cid}: hypotheses not in the procedure step')


def check_common_steps(c, fam_ref, choose):
    cid = c['id']
    titles = [s['title'] for s in c['steps']]
    ref_titles = [s['title'] for s in fam_ref['steps']]
    exp_titles = (['Choose the statistical test'] if choose else []) + ref_titles
    need(titles == exp_titles, f'{cid}: step titles {titles} != {exp_titles}')
    need(len(c['steps']) >= len(fam_ref['steps']), f'{cid}: fewer steps than the ref case')
    for i, s in enumerate(c['steps']):
        need(s['title'] and s['general'] and s['work'] and s['words'], f'{cid}: empty step part {i}')
        j = i - (1 if choose else 0)
        if j >= 1:
            # general lines are the formulas of the lecture case of the same step
            need(s['general'] == fam_ref['steps'][j]['general'] or s['title'].startswith('Critical value') or s['title'] == 'Correction factor for ties', f'{cid}: general lines of step {s["title"]} differ from the ref case')
        for w in s['work']:
            check_work_line(cid, w)


def fmt_(x):
    x = float(x)
    return str(int(round(x))) if abs(x - round(x)) < 1e-9 else f'{x:.4f}'.rstrip('0').rstrip('.')


def last_num(cid, line, true, tol=5.1e-5):
    v = float(re.findall(NUMRE, line)[-1])
    NWORK[0] += 1
    need(abs(v - true) <= tol, f'{cid}: printed result {v} should be {true} in {line}')


def step_of(c, title):
    return [s for s in c['steps'] if s['title'] == title][0]


# ---------------------------------------------------------------- Kruskal-Wallis
def chi_P(stat, nu, reject):
    c = CHI[nu]
    if reject:
        if stat > c['0.005']: return 'P < 0.005'
        if stat > c['0.010']: return '0.005 < P < 0.01'
        if stat > c['0.025']: return '0.01 < P < 0.025'
        return '0.025 < P < 0.05'
    return '0.05 < P < 0.10' if stat > c['0.100'] else 'P > 0.10'


def chi_lookup_ok(cid, lk, nu):
    c = CHI[nu]
    exp = {"path": "sources/tables/Chi_Squared_Table2.pdf", "page": 1, "row": str(nu), "column": "0.050", "value": c['0.050'], "actualDf": nu,
           "approximation": False, "otherColumns": {"0.025": c['0.025'], "0.010": c['0.010'], "0.005": c['0.005']}}
    need(lk == exp, f'{cid}: chi-square lookup {lk}')


def check_kw(c, choose):
    cid = c['id']; rows = c['table']['rows']; hdr = c['table']['headers']
    k = len(hdr) // 2
    need(all(hdr[2 * t + 1] == 'Rank' for t in range(k)), f'{cid}: headers')
    groups = [[r[2 * t] for r in rows if r[2 * t] != ''] for t in range(k)]
    rkcol = [[r[2 * t + 1] for r in rows if r[2 * t] != ''] for t in range(k)]
    n = [len(g) for g in groups]; N = sum(n)
    allv = np.concatenate([np.array(g, float) for g in groups]); r = stats.rankdata(allv)
    need(np.allclose(r, np.concatenate([np.array(x, float) for x in rkcol])), f'{cid}: rank columns of the table are wrong')
    Rt = []; i = 0
    for m in n:
        Rt.append(float(r[i:i + m].sum())); i += m
    mr = [R / m for R, m in zip(Rt, n)]; Rb = (N + 1) / 2
    D_ = sum(m * (q - Rb) ** 2 for m, q in zip(n, mr)); H = D_ / (N * (N + 1) / 12)
    H2 = 12 / (N * (N + 1)) * sum(R * R / m for R, m in zip(Rt, n)) - 3 * (N + 1)
    need(close(H, H2, 1e-10), f'{cid}: two forms of H disagree')
    taus = [t for t in Counter(allv.tolist()).values() if t > 1]; ts = sum((t - 1) * t * (t + 1) for t in taus)
    CF = 1 - ts / (N ** 3 - N); Hc = H / CF
    sp = stats.kruskal(*groups).statistic
    need(close(sp, Hc, 1e-9), f'{cid}: corrected H {Hc} vs scipy.stats.kruskal {sp}')
    nu = k - 1; crit = CHI[nu]['0.050']; reject = Hc > crit
    ties = ts > 0
    exp = dict(groups=groups, n=n, N=N, Rt=Rt, meanRanks=mr, Rbar=Rb, D=D_, H=H, tieSum=ts, CF=CF, Hcorrected=Hc, nu=nu, critical=crit, Prange=chi_P(Hc, nu, reject))
    cmp_values(cid, c['values'], exp)
    fam = FAM['kwties'] if ties else FAM['kw']
    need(set(c['values'].keys()) == set(FAM['kw']['values'].keys()), f'{cid}: values keys differ from the lecture case')
    need(c['symbols'] == fam['symbols'], f'{cid}: symbols differ from the lecture case')
    need(c['topic'] in (('s25choose',) if choose else ('s25kwties',) if ties else ('s25kw',)), f'{cid}: topic {c["topic"]} does not fit the data (ties={ties})')
    need(c['answerName'] == ('Corrected Kruskal-Wallis H' if ties else 'Kruskal-Wallis H') and abs(c['answer'] - Hc) < 6e-5, f'{cid}: answer')
    chi_lookup_ok(cid, c['lookup'], nu)
    need(c['steps'][-2].get('tableLookup') == c['lookup'], f'{cid}: step tableLookup')
    check_common_steps(c, FAM['kw'], choose)
    # rank listing in step 2
    rank_of = {float(v): float(x) for v, x in zip(allv, r)}
    st = c['steps'][2 if choose else 1]['work'][1]
    for vals, rk in re.findall(rf'((?:{NUMRE},)*{NUMRE})\\to({NUMRE})', st):
        vs = [float(x) for x in vals.split(',')]
        NWORK[0] += 1
        need(all(close(rank_of[v], float(rk)) for v in vs) and (len(vs) == 1 or len(vs) == Counter(allv.tolist())[vs[0]]), f'{cid}: rank listing {vals}->{rk}')
    last_num(cid, step_of(c, 'Sum of weighted squared differences D')['work'][0], D_)
    last_num(cid, step_of(c, 'Kruskal-Wallis statistic H')['work'][0], H)
    for t, w in enumerate(step_of(c, 'Rank sums and mean ranks')['work'][:k]):
        last_num(cid, w, mr[t]); need(f'R_{t + 1}={fmt_(Rt[t])},' in w, f'{cid}: rank sum line {w}')
    if ties:
        cfw = step_of(c, 'Correction factor for ties')['work']
        last_num(cid, cfw[1], CF, 5.1e-6); last_num(cid, cfw[2], Hc)
    if ties:
        tl = c['steps'][-3]['work'][0]
        need(sorted(int(t) for t in re.findall(r'\((\d+)-1\)', tl)) == sorted(taus) and int(tl.split('=')[-1]) == ts, f'{cid}: tie terms {tl}')
        need(c['steps'][-1]['work'][-1].startswith('\\text{uncorrected }H='), f'{cid}: uncorrected comparison line')
    last = c['steps'][-1]['work']
    need(('\\text{reject }H_0' in last[0]) == reject and ('do not reject' in last[0]) == (not reject), f'{cid}: decision line')
    need(last[1].replace(' ', '').endswith(exp['Prange'].replace(' ', '')), f'{cid}: P line {last[1]} vs {exp["Prange"]}')
    need((('rejected (' in c['conclusion']) and 'not rejected' not in c['conclusion']) == reject, f'{cid}: conclusion decision')
    need(f"({exp['Prange']})" in c['conclusion'], f'{cid}: conclusion P range')
    need(('There is a difference' in c['conclusion']) == reject and ('no evidence of a difference' in c['conclusion']) == (not reject), f'{cid}: conclusion wording')
    return dict(kind='kw', reject=reject, ties=ties, k=k, n=n, H=H, Hc=Hc, CF=CF, D=D_, N=N, Rt=Rt, mr=mr, Rb=Rb, groups=groups, ts=ts,
                changed=ties and ((H > crit) != reject))


# ---------------------------------------------------------------- Friedman
def fried_P(stat, printed, crit, cp):
    below = [(v, p) for v, p in printed if v <= stat + 1e-9]
    if stat < crit - 1e-9:
        return f'P > {cp:.3f}'
    v0, p0 = below[-1]; i = printed.index((v0, p0))
    if abs(stat - v0) < 1e-9:
        return f'P = {p0:.3f}'
    if i == len(printed) - 1:
        return f'P < {p0:.3f}'
    return f'{printed[i + 1][1]:.3f} < P < {p0:.3f}'


def check_fr(c, choose):
    cid = c['id']; rows = c['table']['rows']; hdr = c['table']['headers']
    k = (len(hdr) - 1) // 2
    need(all(hdr[2 * t + 2] == 'Rank' for t in range(k)) and [r[0] for r in rows] == list(range(1, len(rows) + 1)), f'{cid}: headers or subject numbers')
    M = np.array([[r[1 + 2 * t] for t in range(k)] for r in rows], float); n = len(M)
    R = np.array([stats.rankdata(x) for x in M])
    need(np.allclose(R, np.array([[r[2 + 2 * t] for t in range(k)] for r in rows], float)), f'{cid}: rank columns of the table are wrong')
    Rt = R.sum(0); S2 = float((Rt ** 2).sum()); chi = 12 / (n * k * (k + 1)) * S2 - 3 * n * (k + 1)
    S = float(((Rt - n * (k + 1) / 2) ** 2).sum()); need(close(chi, 12 * S / (n * k * (k + 1)), 1e-10), f'{cid}: two forms of chi_r^2 disagree')
    taus = [t for row in M for t in Counter(row.tolist()).values() if t > 1]; ts = sum((t - 1) * t * (t + 1) for t in taus)
    CF = 1 - ts / (n * k * (k * k - 1)); chic = chi / CF; ties = ts > 0
    sp = stats.friedmanchisquare(*M.T).statistic
    need(close(sp, chic, 1e-9), f'{cid}: corrected chi_r^2 {chic} vs scipy.stats.friedmanchisquare {sp}')
    use_table = (k == 3 and n <= 15) or (k == 4 and n <= 8)
    exp = dict(matrix=M.tolist(), n=n, k=k, Rt=Rt.tolist(), sumRt2=S2, chi2r=chi, tieSum=ts, CF=CF, chi2rCorrected=chic)
    if use_table:
        check_printed_row(k, n)
        printed = (F3 if k == 3 else F4)[n]
        crit, cp = [(v, p) for v, p in printed if p <= 0.05][0]
        reject = chic >= crit - 1e-9; exp['Prange'] = fried_P(chic, printed, crit, cp)
        fam = FAM['fr4'] if k == 4 else (FAM['frties'] if ties else FAM['fr'])
        lk = c['lookup']; slk = c['steps'][-2].get('tableLookup')
        base = {"row": f"n = {n}", "value": crit, "pValue": cp, "printed": [[v, p] for v, p in printed], "actualDf": None, "approximation": False}
        pvs = f'{cp:.3f}'.replace('0.', '.', 1)
        if k == 3:
            need(lk == dict(path="sources/tables/Friedman_ChiSquared_Table.pdf", page=1, column=f"k = 3 treatments, chi_r^2 with P = {pvs}", **base), f'{cid}: Friedman lookup')
            need(slk == lk, f'{cid}: step tableLookup')
        else:
            need(set(lk) == set(FAM['fr4']['lookup']) and lk['path'] == 'sources/session25.pdf' and lk['page'] == 11 and lk['column'] == f"k = 4 treatments, chi_r^2 with P = {pvs}"
                 and all(lk[x] == base[x] for x in base), f'{cid}: k = 4 lookup must follow s25-orig-lactate-friedk4')
            need(set(slk) == set(FAM['fr4']['steps'][-2]['tableLookup']) and slk['path'] == 'sources/tables/Friedman_ChiSquared_Table.pdf' and slk['pSource'] == {"path": "sources/session25.pdf", "page": 11}
                 and slk['column'] == f"k = 4 treatments, chi_r^2 (P column cropped; P = {pvs} from Session 25 page 11)" and all(slk[x] == base[x] for x in base), f'{cid}: k = 4 step tableLookup')
        line = c['steps'][-2]['work'][0]
        need(line == f"n={n},\\ k={k}:\\ " + ',\\ '.join(f"{v:.2f}\\ (P={str(f'{p:.3f}').replace('0.', '.', 1)})" for v, p in printed), f'{cid}: printed values line {line}')
        need(set(c['values']) == set(FAM['fr']['values']), f'{cid}: values keys differ from the lecture case')
    else:
        nu = k - 1; crit = CHI[nu]['0.050']; reject = chic > crit; exp['Prange'] = chi_P(chic, nu, reject); exp['nu'] = nu; exp['critical'] = crit
        fam = FAM['frchi']
        chi_lookup_ok(cid, c['lookup'], nu); need(c['steps'][-2].get('tableLookup') == c['lookup'], f'{cid}: step tableLookup')
        need(set(c['values']) == set(FAM['frchi']['values']), f'{cid}: values keys differ from the lecture case')
    cmp_values(cid, c['values'], exp)
    need(c['symbols'] == (FAM['frties'] if ties else FAM['fr'])['symbols'], f'{cid}: symbols differ from the lecture case')
    if choose:
        need(c['topic'] == 's25choose', f'{cid}: topic')
    else:
        need(c['topic'] == ('s25friedtable' if use_table and not ties else 's25friedchi'), f'{cid}: topic {c["topic"]} does not fit (table={use_table}, ties={ties})')
    need(c['answerName'] == ('Corrected Friedman statistic χ²_r' if ties else 'Friedman statistic χ²_r') and abs(c['answer'] - chic) < 6e-5, f'{cid}: answer')
    check_common_steps(c, fam, choose)
    # ranking lines of step 2
    for w in c['steps'][2 if choose else 1]['work']:
        s_ = int(re.search(r'\}(\d+):', w)[1]) - 1
        m = re.search(r'\(([^)]*)\)\\to\(([^)]*)\)', w)
        if m:
            NWORK[0] += 1
            need(np.allclose([float(x) for x in m[1].split(',')], M[s_]) and np.allclose([float(x) for x in m[2].split(',')], R[s_]), f'{cid}: ranking line {w}')
        else:
            pairs = re.findall(rf'({NUMRE})\\to({NUMRE})', w)
            NWORK[0] += 1
            need(np.allclose([float(a) for a, _ in pairs], M[s_]) and np.allclose([float(b) for _, b in pairs], R[s_]), f'{cid}: ranking line {w}')
    fw = step_of(c, 'Friedman statistic')['work']
    last_num(cid, fw[0], S2, 1e-9); last_num(cid, fw[1], chi)
    need(step_of(c, 'Rank sum for each treatment')['work'][0] == ',\\quad '.join(f'R_{t + 1}={fmt_(x)}' for t, x in enumerate(Rt)), f'{cid}: rank sum line')
    if ties:
        cfw = step_of(c, 'Correction factor for ties')['work']
        last_num(cid, cfw[1], CF, 5.1e-6); last_num(cid, cfw[2], chic)
    if ties:
        tl = c['steps'][-3]['work'][0]
        cnt = Counter(taus)
        expl = '+'.join((f"{cnt[t]}" if cnt[t] > 1 else '') + f"({t}-1)({t})({t}+1)" for t in sorted(cnt))
        need(tl == f"\\sum\\sum(\\tau_{{ij}}-1)\\tau_{{ij}}(\\tau_{{ij}}+1)={expl}={ts}", f'{cid}: tie line {tl}')
        need(c['steps'][-1]['work'][-1].startswith('\\text{uncorrected }'), f'{cid}: uncorrected comparison line')
    last = c['steps'][-1]['work']
    need(any('\\text{reject }H_0' in w for w in last) == reject and any('do not reject' in w for w in last) == (not reject), f'{cid}: decision line')
    pr = exp['Prange'].replace(' ', '')
    need(any(w.replace(' ', '').endswith(pr) for w in last), f'{cid}: P line {last} vs {exp["Prange"]}')
    need((('rejected (' in c['conclusion']) and 'not rejected' not in c['conclusion']) == reject, f'{cid}: conclusion decision')
    need(f"({exp['Prange']})" in c['conclusion'], f'{cid}: conclusion P range')
    need(('There is a difference' in c['conclusion']) == reject and ('no evidence of a difference' in c['conclusion']) == (not reject), f'{cid}: conclusion wording')
    ucrit_reject = (chi >= crit - 1e-9) if use_table else (chi > crit)
    return dict(kind='fr', reject=reject, ties=ties, k=k, n=n, chi=chi, chic=chic, CF=CF, Rt=Rt.tolist(), S2=S2, ts=ts, M=M, table=use_table,
                changed=ties and ucrit_reject != reject, Prange=exp['Prange'])


# ---------------------------------------------------------------- run over cases
R = {}; ids = set()
for c in D['cases']:
    cid = c['id']
    need(re.fullmatch(PREFIX + r'[a-z0-9-]+', cid) is not None and cid not in ids, f'{cid}: id'); ids.add(cid)
    need(set(c.keys()) == CASEKEYS, f'{cid}: case keys differ from the lecture cases {set(c.keys()) ^ CASEKEYS}')
    need(c['topic'] in METHODS and c['module'] == 25 and c['source'] == SRC, f'{cid}: topic/module/source')
    need(close(c['tolerance'], round(max(0.005 * abs(c['answer']), 0.001), 4), 0, 1e-12), f'{cid}: tolerance')
    choose = c['steps'][0]['title'] == 'Choose the statistical test'
    need(choose == (c['topic'] == 's25choose'), f'{cid}: only s25choose cases start with the choose step')
    check_text(c)
    R[cid] = check_fr(c, choose) if c['table']['headers'][0] in ('Subject', 'Patient', 'Listener', 'Student', 'Reader', 'Child', 'Singer', 'Person', 'Volunteer', 'Participant') else check_kw(c, choose)

cnt = Counter(c['topic'] for c in D['cases'])
need(all(cnt[m] == 2 for m in METHODS) and len(D['cases']) == 10, f'need two cases per method {cnt}')
need(len({c['title'] for c in D['cases']}) == 10, 'titles unique')
need(2 <= sum(1 for x in R.values() if not x['reject']) <= 4, 'outcome mix (about 1 in 4 should not reject)')
ch = [R[c['id']]['kind'] for c in D['cases'] if c['topic'] == 's25choose']
need(sorted(ch) == ['fr', 'kw'], 's25choose should hold one Kruskal-Wallis and one Friedman design')
need(any(x['kind'] == 'fr' and x['table'] and x['k'] == 4 for x in R.values()), 'a k = 4 Friedman table case is required')
need(any(x['kind'] == 'fr' and not x['table'] for x in R.values()), 'a chi-square approximation Friedman case is required')
need(any(x['kind'] == 'fr' and x['ties'] for x in R.values()), 'a Friedman case with ties within subjects is required')
need(any(x['kind'] == 'kw' and len(set(x['n'])) > 1 for x in R.values()), 'unequal Kruskal-Wallis groups are required')
need(sum(NWORK) >= 120, f'too few work lines evaluated {NWORK[0]}')

# ---------------------------------------------------------------- quiz questions
def fmt(x, d=4):
    x = float(x)
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x)))
    return f'{x:.{d}f}'.rstrip('0').rstrip('.')


def opt_nums(o):
    return [float(x) for x in re.findall(r'\\\((-?[0-9.]+)\\\)', o)]


need(len(D['notes']) > 0, 'notes present')
qids = set()
for i, q in enumerate(D['questions'], 1):
    qid = q['id']
    need(qid == QPREFIX + '%02d' % i and qid not in qids, f'{qid}: id'); qids.add(qid)
    need(q['module'] == 25 and q['topic'] in METHODS, f'{qid}: module/topic')
    need(len(q['options']) == 4 and len(set(q['options'])) == 4 and q['correct'] in (0, 1, 2, 3), f'{qid}: options')
    need(q['case'] is None or q['case'] in ids, f'{qid}: case')
    if q['case']:
        need(q['topic'] == [c['topic'] for c in D['cases'] if c['id'] == q['case']][0], f'{qid}: topic does not match its case')
    need(isinstance(q['equations'], list) and q['why'] and 1 <= len(re.findall(r'[.!?](\s|$)', q['why'])) <= 3, f'{qid}: why must be 1 to 3 sentences')
    need(not re.search(r'\bpictur|professor|lecture|slide|session \d', q['stem'] + q['why'] + ' '.join(q['options']), re.I), f'{qid}: banned word')
    need(not re.search(r"\byou\b|\bwe\b|let's", q['why'], re.I), f'{qid}: reader address in why')
need(len(D['questions']) == 10 and sum(1 for q in D['questions'] if q['case']) == 6, 'ten questions, six tied to cases')
need(len({q['correct'] for q in D['questions']}) == 4, 'correct index should vary over 0-3')
Q = {q['id']: q for q in D['questions']}


def keyed(qid, expected, numeric=True):
    q = Q[qid]; opts = q['options']
    if numeric:
        hits = [j for j, o in enumerate(opts) if opt_nums(o) and abs(opt_nums(o)[0] - expected) <= 6e-5 * max(1, abs(expected))]
        need(hits == [q['correct']], f'{qid}: keyed option should be the only one equal to {expected} (hits {hits}, correct {q["correct"]})')
    else:
        need(opts[q['correct']] == expected and opts.count(expected) == 1, f'{qid}: keyed option {opts[q["correct"]]!r} != {expected!r}')
a = R['n25-cochlear-strategy-choose']
keyed('m2-n25-qa01', a['H'])
need(f"D = {fmt(a['D'])}" in Q['m2-n25-qa01']['stem'], 'qa01 stem D')
for wrong in (a['D'] / (a['N'] * (a['N'] - 1) / 12), a['D'], sum((m - a['Rb']) ** 2 for m in a['mr']) / (a['N'] * (a['N'] + 1) / 12)):
    need(any(abs(opt_nums(o)[0] - wrong) < 6e-5 * max(1, wrong) for o in Q['m2-n25-qa01']['options']), f'qa01 distractor {wrong}')
b = R['n25-dbs-tapping-choose']
need(b['n'] == 5 and b['k'] == 3 and abs(b['chic'] - 6.4) < 1e-9 and b['Prange'] == 'P = 0.039', 'qa02 case facts')
keyed('m2-n25-qa02', 'P = 0.039', False)
s = R['n25-sleep-spindle-age-kw']
allv = sorted(x for g in s['groups'] for x in g)
need(all(f"{allv.index(x) + 1}" in Q['m2-n25-qa03']['stem'] for x in s['groups'][0]), 'qa03 stem ranks')
keyed('m2-n25-qa03', s['mr'][0])
m = R['n25-mouse-nest-genotype-kwties']
keyed('m2-n25-qa04', m['Hc'])
need(f"H is {fmt(m['H'])}" in Q['m2-n25-qa04']['stem'] and f"CF = {fmt(m['CF'], 5)}" in Q['m2-n25-qa04']['stem'], 'qa04 stem')
h = R['n25-hearing-aid-srt-friedman']
need(h['n'] == 11 and abs(h['chic'] - float(re.search(r'\\chi_r\^2=([0-9.]+)', Q['m2-n25-qa05']['stem'])[1])) < 6e-5, 'qa05 stem statistic')
keyed('m2-n25-qa05', h['Prange'], False)
need(chi_P(h['chic'], 2, h['chic'] > 5.991) in Q['m2-n25-qa05']['options'], 'qa05 chi-square distractor')
g = R['n25-migraine-acute-friedchi']
q6 = Q['m2-n25-qa06']['options'][Q['m2-n25-qa06']['correct']]
need(abs(opt_nums(q6)[0] - g['chic']) < 6e-5 and chi_P(g['chic'], 3, True) in q6 and 'reject' in q6 and 'do not' not in q6 and '\\nu=3' in q6, 'qa06 keyed option')
need(sum(1 for o in Q['m2-n25-qa06']['options'] if abs(opt_nums(o)[0] - g['chic']) < 6e-5 and chi_P(g['chic'], 3, True) in o) == 1, 'qa06 unique')
keyed('m2-n25-qa07', 'Friedman test', False)
keyed('m2-n25-qa08', '\\((N+1)/2\\)', False)
keyed('m2-n25-qa09', 'The chi-square table with \\(\\nu=3\\)', False)
keyed('m2-n25-qa10', 'H is divided by CF, which is less than 1, so H gets slightly larger', False)

if errors:
    print('\n'.join(errors)); print(f'{len(errors)} PROBLEMS'); sys.exit(1)
print(f'session25a OK: {len(D["cases"])} cases, {len(D["questions"])} questions, {NWORK[0]} work-line checks, all values recomputed, printed critical values verified')
