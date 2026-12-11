"""Check MODULE III unit text files against UNIT_SPEC.md.
Usage: python3 authoring/m3/check_units.py [id ...]   (no ids: every file in authoring/m3/units)
"""
import json, re, sys, pathlib, subprocess
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STRICT = '--strict' in sys.argv
ids = [a for a in sys.argv[1:] if not a.startswith('--')] or [p.stem for p in sorted((HERE / 'units').glob('*.json'))]
MATH = re.compile(r'\\\(.*?\\\)')
BAN = [(r"\b(you|your|yours|we|us|our|let's|lets)\b", 'reader address'),
       (r'\b(make sure|be careful|don\'t forget|do not forget|keep in mind|remember to|note that)\b', 'study advice'),
       (r'\b(thus|hence)\b', 'banned connective'), (r'\bpictur(e|es|ed)\b(?!\s+(a|an|the|\d))', '"picture" as a noun'),
       (r'\b(professor|lecture|lectures|slide|slides|textbook|review session|D\'Argenio|instructor)\b', 'reference to the course setting'),
       (r'[;:]', 'colon or semicolon'), (r'\s[–—-]\s|—|–', 'dash as punctuation'), (r'->|→|⇒|=', 'arrow or = in prose')]
IMPER = re.compile(r'^(Use|Rank|Remember|Note|Find|Compute|Calculate|Compare|Look|Write|Read|Check|Take|Say|Try|Make|Add|Subtract|Divide|Multiply|Put|Start|Ask|Decide|Report|State|Show|List|Count|Sum|Square|Pick|Choose|Avoid|Do|Don\'t|Never|Always|Go|Be|Keep|Plot|Draw|Order|Sort|Identify|Apply|Set|Give)\b')
REQ = ['id', 'title', 'core', 'recognize', 'ideas', 'steps', 'formulas', 'table', 'traps', 'recall']
problems = []; tex_all = []

REL = re.compile(r'=|<|>|\\le|\\ge|\\approx|\\pm|±|≈|\\frac|\\sqrt|\\sum')
def prose(where, s):
    if isinstance(s, dict):
        for k in s:
            if k not in ('text', 'math'): problems.append(f'{where}: unknown key {k}')
        for m in s.get('math', []):
            if not isinstance(m, str) or not m.strip(): problems.append(f'{where}: empty math')
            else: tex_all.append(m)
        s = s.get('text', '')
    if not isinstance(s, str) or not s.strip(): problems.append(f'{where}: empty'); return
    if STRICT and not any(k in where for k in ('.steps[', '.formulas[', '.table.which')):
        for m in MATH.findall(s):
            if REL.search(m): problems.append(f'{where}: equation inside the sentence, move it to math: {m[:60]}')
    for m in MATH.findall(s): tex_all.append(m[2:-2])
    plain = MATH.sub('X', s)
    for pat, why in BAN:
        if re.search(pat, plain, re.I if why != 'colon or semicolon' else 0): problems.append(f'{where}: {why}: {s[:90]}')
    for sent in re.split(r'(?<=[.!?])\s+', plain):
        if len(sent.split()) > 32: problems.append(f'{where}: sentence over 32 words: {sent[:80]}')
        if IMPER.match(sent.strip()): problems.append(f'{where}: imperative sentence: {sent[:80]}')

for uid in ids:
    p = HERE / 'units' / f'{uid}.json'
    try: u = json.loads(p.read_text())
    except Exception as e: problems.append(f'{uid}: cannot read ({e})'); continue
    for k in REQ:
        if k not in u: problems.append(f'{uid}: missing {k}')
    if u.get('id') != uid: problems.append(f'{uid}: id mismatch')
    n = lambda k, lo, hi: (lo <= len(u.get(k) or []) <= hi) or problems.append(f'{uid}: {k} needs {lo} to {hi} items, has {len(u.get(k) or [])}')
    n('core', 3, 6); n('recognize', 2, 4); n('ideas', 2, 5); n('traps', 2, 5); n('recall', 4, 8)
    if len(u.get('steps') or []) < 3: problems.append(f'{uid}: steps needs at least 3')
    for i, s in enumerate(u.get('core', [])): prose(f'{uid}.core[{i}]', s)
    for i, s in enumerate(u.get('recognize', [])): prose(f'{uid}.recognize[{i}]', s)
    for i, b in enumerate(u.get('ideas', [])):
        prose(f'{uid}.ideas[{i}].heading', b.get('heading', ''))
        if not 2 <= len(b.get('points', [])) <= 5: problems.append(f'{uid}.ideas[{i}]: 2 to 5 points')
        for j, s in enumerate(b.get('points', [])): prose(f'{uid}.ideas[{i}].points[{j}]', s)
    for i, s in enumerate(u.get('steps', [])):
        if STRICT: pass
        prose(f'{uid}.steps[{i}].do', s.get('do', '')); prose(f'{uid}.steps[{i}].why', s.get('why', ''))
        if not str(s.get('why', '')).startswith('This is because'): problems.append(f'{uid}.steps[{i}].why must start with "This is because"')
    for i, f in enumerate(u.get('formulas', [])):
        tex_all.append(f.get('tex', '')); prose(f'{uid}.formulas[{i}].meaning', f.get('meaning', ''))
    if u.get('table') is not None:
        prose(f'{uid}.table.which', u['table'].get('which', '')); prose(f'{uid}.table.how', u['table'].get('how', ''))
    for i, s in enumerate(u.get('traps', [])): prose(f'{uid}.traps[{i}]', s)
    for i, r in enumerate(u.get('recall', [])): prose(f'{uid}.recall[{i}].q', r.get('q', '')); prose(f'{uid}.recall[{i}].a', r.get('a', ''))

# KaTeX: every formula must render
if tex_all:
    js = "const k=require(%s);const t=%s;let bad=[];for(const s of t){try{k.renderToString(s,{throwOnError:true})}catch(e){bad.push(s.slice(0,60)+' :: '+e.message.slice(0,80))}}console.log(JSON.stringify(bad))" % (json.dumps(str(ROOT / 'vendor' / 'katex' / 'katex.min.js')), json.dumps(tex_all))
    r = subprocess.run(['node', '-e', js], capture_output=True, text=True)
    try: problems += [f'KaTeX: {b}' for b in json.loads(r.stdout or '[]')]
    except Exception: problems.append('KaTeX check failed to run: ' + r.stderr[:200])
print('\n'.join(problems) if problems else f'OK: {len(ids)} unit(s), {len(tex_all)} formulas render')
sys.exit(1 if problems else 0)
