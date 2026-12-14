"""Check authoring/m3/final4/{id}.json against FINAL4_SPEC.md.
Usage: python3 authoring/m3/final4/check_final4.py [id ...]
"""
import json, re, sys, math, pathlib, subprocess
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ids = [a for a in sys.argv[1:] if not a.startswith('--')] or [p.stem for p in sorted(HERE.glob('*.json'))]
COUNTS = {'heavy': ('ci slr paired mw friedman', (6, 8), (4, 5), (10, 12)), 'medium': ('mlr mcnemar wilcoxon kw survival', (4, 6), (3, 4), (7, 9)),
          'light': ('rmanova ml', (3, 4), (3, 3), (5, 6)), 'select': ('select', (6, 8), (3, 3), (12, 15))}
MATH = re.compile(r'\\\(.*?\\\)')
REL = re.compile(r'=|<|>|\\le|\\ge|\\approx|\\pm|±|≈|\\frac|\\sqrt|\\sum')
BAN = [(r"\b(you|your|we|us|our|let's)\b", 'reader address'), (r'\b(make sure|be careful|don\'t forget|keep in mind|remember to|note that)\b', 'study advice'),
       (r'\b(thus|hence)\b', 'banned connective'), (r'\bpictur(e|es|ed)\b(?!\s+(a|an|the|\d))', '"picture" as a noun'),
       (r"\b(professor|lecture|lectures|slides?|textbook|review session|D'Argenio|Session \d+|Table \d+-\d+|\.pdf|PDF page)\b", 'reference to the course setting'),
       (r'[;:]', 'colon or semicolon'), (r'\s[–—]\s|—|–|\s-\s', 'dash as punctuation')]
QBAN = re.compile(r"\b(Given:|slides?|Session \d+|Table \d+-\d+|lecture|textbook|\.pdf|PDF page|Supplemental)\b", re.I)
P = []; TEX = []
def teach(where, x):
    if isinstance(x, list):
        for i, b in enumerate(x): teach(f'{where}[{i}]', b)
        return
    if isinstance(x, dict):
        for m in x.get('math', []): TEX.append(m)
        x = x.get('text', '')
    if not isinstance(x, str) or not x.strip(): P.append(f'{where}: empty'); return
    for m in MATH.findall(x):
        TEX.append(m[2:-2])
        if REL.search(m): P.append(f'{where}: equation inside a sentence: {m[:50]}')
    plain = MATH.sub('X', x)
    for pat, why in BAN:
        if re.search(pat, plain, 0 if why == 'colon or semicolon' else re.I): P.append(f'{where}: {why}: {x[:80]}')
    for s in re.split(r'(?<=[.!?])\s+', plain):
        if len(s.split()) > 32: P.append(f'{where}: sentence over 32 words')
def question(where, q):
    if not isinstance(q, str) or len(q.split()) < 6: P.append(f'{where}: question too short or missing'); return
    if QBAN.search(q): P.append(f'{where}: source wording in question: {QBAN.search(q).group(0)}')
    for m in MATH.findall(q): TEX.append(m[2:-2])
def steps(where, st):
    if not st: P.append(f'{where}: no steps'); return
    for i, s in enumerate(st):
        for k in ('title', 'general', 'work', 'words'):
            if k not in s: P.append(f'{where}[{i}]: missing {k}')
        TEX.extend(s.get('general', [])); TEX.extend(s.get('work', []))
        teach(f'{where}[{i}].words', s.get('words', ''))
SAFE = {'math': math, 'abs': abs, 'round': round, 'sum': sum, 'min': min, 'max': max, 'sorted': sorted, 'len': len}
NUM = re.compile(r'(?<![\w.])-?\d+(?:\.\d+)?')
def case_check(w, c, qtext):
    if not isinstance(c, dict): P.append(f'{w}: missing case'); return
    for k in ('title', 'context', 'tasks', 'steps', 'conclusion'):
        if not c.get(k): P.append(f'{w}.case: missing {k}')
    if not (c.get('table') or c.get('rOutput')): P.append(f'{w}.case: no data table or R output')
    t = c.get('table')
    if t and (not t.get('headers') or not t.get('rows')): P.append(f'{w}.case: table needs headers and rows')
    question(w + '.case.context', c.get('context'))
    for i, x in enumerate(c.get('tasks') or []): question(f'{w}.case.tasks[{i}]', x)
    for i, s in enumerate(c.get('steps') or []):
        for k in ('title', 'general', 'work', 'words'):
            if k not in s: P.append(f'{w}.case.steps[{i}]: missing {k}')
        TEX.extend(s.get('general', [])); TEX.extend(s.get('work', []))
        teach(f'{w}.case.steps[{i}].words', s.get('words', ''))
        st = s.get('table')
        if st and (not st.get('headers') or not st.get('rows')): P.append(f'{w}.case.steps[{i}]: step table needs headers and rows')
    if len(c.get('steps') or []) < 3: P.append(f'{w}.case: fewer than 3 steps')
    teach(w + '.case.conclusion', c.get('conclusion', ''))
    h = c.get('hypotheses')
    if h:
        TEX.extend([h.get('null', ''), h.get('alternative', '')]); teach(w + '.case.nullWords', h.get('nullWords', '')); teach(w + '.case.alternativeWords', h.get('alternativeWords', ''))
    data = json.dumps(t, ensure_ascii=False) + json.dumps(c.get('rOutput'), ensure_ascii=False) + c.get('context', '') + ' '.join(c.get('tasks') or [])
    have = {x.replace('−', '-') for x in NUM.findall(data)} | {x.lstrip('0') for x in NUM.findall(data)}
    lost = sorted({x for x in NUM.findall(qtext or '') if x not in have and x.lstrip('0') not in have and not re.fullmatch(r'-?\d', x)})
    if lost: P.append(f'{w}.case: numbers in the question missing from the case data: {lost[:6]}')
V2 = '--v2' in sys.argv
ids = [i for i in ids if not i.startswith('--')]
for uid in ids:
    try: u = json.loads((HERE / f'{uid}.json').read_text())
    except Exception as e: P.append(f'{uid}: cannot read ({e})'); continue
    band = next(b for b, (names, *_) in COUNTS.items() if uid in names.split())
    _, (v0, v1), (o0, o1), (a0, a1) = COUNTS[band]
    if not v0 <= len(u.get('variations', [])) <= v1: P.append(f'{uid}: {len(u.get("variations", []))} variations, needs {v0} to {v1}')
    if not o0 <= len(u.get('objectives', [])) <= o1: P.append(f'{uid}: {len(u.get("objectives", []))} objectives, needs {o0} to {o1}')
    if not a0 <= len(u.get('ask', [])) <= a1: P.append(f'{uid}: {len(u.get("ask", []))} ask items, needs {a0} to {a1}')
    for i, v in enumerate(u.get('variations', [])):
        w = f'{uid}.variations[{i}]'
        teach(w + '.name', v.get('name', '')); teach(w + '.changes', v.get('changes', ''))
        if uid != 'select' or v.get('solve'): steps(w + '.solve', v.get('solve'))
        ex = v.get('example') or {}
        question(w + '.example.question', ex.get('question'))
        steps(w + '.example.steps', ex.get('steps'))
        teach(w + '.example.answer', ex.get('answer', ''))
        if V2 and uid != 'select': case_check(w + '.example', ex.get('case'), ex.get('question'))
        ver = ex.get('verify') or []
        if uid != 'select' and not ver: P.append(f'{w}: example has no verify entries')
        for j, vv in enumerate(ver):
            try:
                got = eval(vv['expr'], {'__builtins__': {}}, SAFE)
                if abs(float(got) - float(vv['equals'])) > float(vv.get('tol', 0.001)) * max(1, abs(float(vv['equals']))): P.append(f'{w}.verify[{j}]: {vv["expr"]} gives {got}, not {vv["equals"]}')
            except Exception as e: P.append(f'{w}.verify[{j}]: cannot evaluate ({e})')
    for i, o in enumerate(u.get('objectives', [])):
        w = f'{uid}.objectives[{i}]'
        teach(w + '.objective', o.get('objective', '')); teach(w + '.why', o.get('why', ''))
        if not 2 <= len(o.get('questions', [])) <= 4: P.append(f'{w}: needs 2 to 4 questions')
        for j, q in enumerate(o.get('questions', [])):
            question(f'{w}.questions[{j}].q', q.get('q')); teach(f'{w}.questions[{j}].a', q.get('a'))
            if V2 and len(NUM.findall(q.get('q') or '')) >= 3: case_check(f'{w}.questions[{j}]', q.get('case'), q.get('q'))
    for i, a in enumerate(u.get('ask', [])):
        w = f'{uid}.ask[{i}]'
        if a.get('kind') not in ('concept', 'variation', 'calculation', 'read-output', 'choose'): P.append(f'{w}: bad kind')
        question(w + '.q', a.get('q')); teach(w + '.a', a.get('a'))
        if a.get('steps'): steps(w + '.steps', a['steps'])
        if V2 and a.get('kind') in ('calculation', 'variation', 'read-output'): case_check(w, a.get('case'), a.get('q'))
if TEX:
    js = "const k=require(%s);const t=%s;let bad=[];for(const s of t){try{k.renderToString(s,{throwOnError:true})}catch(e){bad.push(s.slice(0,60)+' :: '+e.message.slice(0,80))}}console.log(JSON.stringify(bad))" % (json.dumps(str(ROOT / 'vendor' / 'katex' / 'katex.min.js')), json.dumps(TEX))
    r = subprocess.run(['node', '-e', js], capture_output=True, text=True)
    try: P += [f'KaTeX: {b}' for b in json.loads(r.stdout or '[]')]
    except Exception: P.append('KaTeX check failed: ' + r.stderr[:200])
print('\n'.join(P) if P else f'OK: {len(ids)} unit(s), {len(TEX)} formulas render')
sys.exit(1 if P else 0)
