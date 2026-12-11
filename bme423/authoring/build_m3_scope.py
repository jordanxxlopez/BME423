"""MODULE III · Final exam, built in the Module II format. Writes m3-scope-data.js (const BME_MODULE_III).

Each unit (lecture order, Sessions 17 to 26, then select the test) becomes a collection with the same
shape as a Module II session pack: lesson cards with teaching paragraphs, equations, and worked cases
attached so the work appears inside the card in the order a full answer is written. Methods, cases and
quiz questions are copies of the checked Module II material, re-tagged to the unit and weighted by the
emphasis model (authoring/m3/emphasis.json). Course-style and neuroscience problems are copied the same
way, and the new final-exam neuroscience problems in authoring/m3/neuro join them.
Unit teaching text: authoring/m3/units/*.json (checked by authoring/m3/check_units.py).
Card images are copies of the final review pages, written to assets/session3NN/.
Run after build_m3.py:  python3 bme423/authoring/build_m3_scope.py
"""
import json, copy, random, shutil, pathlib, subprocess
ROOT = pathlib.Path(__file__).resolve().parents[1]
random.seed(3)

def js_const(path, name):
    code = f"const fs=require('fs'),vm=require('vm');const c={{}};vm.createContext(c);vm.runInContext(fs.readFileSync({json.dumps(str(path))},'utf8').replace(/^const {name}=/m,'this.{name}='),c);console.log(JSON.stringify(c.{name}))"
    return json.loads(subprocess.run(['node', '-e', code], capture_output=True, text=True, check=True).stdout)
B1, B2 = js_const(ROOT / 'module2-data.js', 'BME_MODULE_II'), js_const(ROOT / 'module2-sessions-data.js', 'BME_MODULE_II_EXTRA')
PR, NE = js_const(ROOT / 'module2-practice-data.js', 'BME_MODULE_II_PRACTICE'), js_const(ROOT / 'module2-neuro-data.js', 'BME_MODULE_II_NEURO')
M3 = js_const(ROOT / 'm3-data.js', 'BME_M3')
FINAL = json.loads((ROOT / 'm2-final-data.js').read_text().split('=', 1)[1].rstrip().rstrip(';'))
E = json.loads((ROOT / 'authoring' / 'm3' / 'emphasis.json').read_text())
methods_all = {m['id']: m for m in B1['methods'] + B2['methods']}
for m in B1['methods']: m.setdefault('module', 17)
cases_all = {c['id']: c for c in B1['cases'] + B2['cases'] + PR['cases'] + NE['cases'] + M3['cases'] + FINAL['supplemental']}
qs_all = B1['questions'] + B2['questions']
s27 = next(m for m in B2['modules'] if m['id'] == 27)
newN = {'cases': [], 'questions': []}
for part in ('part_a', 'part_b'):
    p = ROOT / 'authoring' / 'm3' / 'neuro' / f'{part}.json'
    if p.exists():
        d = json.loads(p.read_text()); newN['cases'] += d['cases']; newN['questions'] += d['questions']

def blk(x):
    return {'text': x, 'math': []} if isinstance(x, str) else {'text': x.get('text', ''), 'math': list(x.get('math', []))}
QUOTA = {3: dict(lect=4, ex=4, prac=8, neuro=6, quiz=20), 2: dict(lect=3, ex=3, prac=5, neuro=4, quiz=14), 1: dict(lect=2, ex=1, prac=3, neuro=2, quiz=8)}
LEVEL = {'certain': 'on every final', 'very likely': 'very likely on the final', 'likely': 'likely on the final', 'possible': 'possible on the final', 'less likely': 'less likely on the final'}
modules, methods, cases, questions, practice, ncases, nqs, notes, units = [], [], [], [], [], [], [], [], []
seen = set()

def add_case(c, uid, topic, new_id=None, bucket=None):
    c = copy.deepcopy(c); c['id'] = new_id or c['id']
    if c['id'] in seen: return c['id']
    c['module'] = uid; c['topic'] = topic; seen.add(c['id'])
    (bucket if bucket is not None else cases).append(c); return c['id']

for n, u in enumerate(M3['units']):
    uid = 301 + n; key = u['id']; t = u['text']; w = u['weight']; Q = QUOTA[w]
    pages = u['pages'] or [83]
    mmap = {}  # original method id -> unit method id
    for mid in u['methods']:
        if mid in methods_all: mmap[mid] = f'u{uid}-{mid}'
    first = next(iter(mmap.values()), f'u{uid}-select')
    # cases shown in the cards, in order: the supplemental question, new versions, lecture examples
    main_ids, ex_ids = [], []
    for cid in u['supplemental']:
        c = cases_all[cid]; main_ids.append(add_case(c, uid, mmap.get(c['topic'], first)))
    for cid in u['examStyle'][: Q['ex'] * (2 if key == 'mw' else 1)]:
        c = cases_all[cid]; ex_ids.append(add_case(c, uid, mmap.get(c['topic'], first)))
    lect = [cases_all[i] for i in u['lecture']] + [c for c in B1['cases'] + B2['cases'] if c['topic'] in mmap and c['id'] not in u['lecture']]
    for c in lect[: Q['lect']]:
        nid = add_case(c, uid, mmap[c['topic']], 'u3-' + c['id'])
        (ex_ids if main_ids else main_ids).append(nid)
    # methods: copies of the unit's methods, each with an example case in this unit
    for mid, nm in mmap.items():
        m = copy.deepcopy(methods_all[mid]); m['id'] = nm; m['module'] = uid
        ex = next((c['id'] for c in cases if c['module'] == uid and c['topic'] == nm), None)
        if not ex:
            src = next((c for c in B1['cases'] + B2['cases'] if c['id'] == m['example']), None)
            ex = add_case(src, uid, nm, 'u3-' + src['id']) if src else (main_ids or ex_ids or [None])[0]
        m['example'] = ex; m['pages'] = [1]; methods.append(m)
    if key == 'select':
        methods.append({'id': first, 'module': uid, 'title': 'Select the test from the design and the data', 'trigger': t['recognize'][0], 'pages': [1],
                        'formula': [], 'example': None, 'shortcut': ' '.join(t['core'][:2]), 'paragraphs': t['core'][:3], 'symbols': 'No symbols. The answer is one test number from the list.'})
    # course-style and neuroscience problems, weighted
    pp = [c for c in PR['cases'] if c['topic'] in mmap]; step = max(1, len(pp) // max(1, Q['prac']))
    for c in pp[::step][: Q['prac']]: add_case(c, uid, mmap[c['topic']], 'u3-' + c['id'], practice)
    nn = [c for c in NE['cases'] if c['topic'] in mmap]; step = max(1, len(nn) // max(1, Q['neuro']))
    keep = nn[::step][: Q['neuro']] + [c for c in newN['cases'] if c['topic'] in mmap]
    for c in keep:
        nid = add_case(c, uid, mmap[c['topic']], c['id'] if c['id'].startswith('m3n-') else 'u3-' + c['id'], ncases)
        for q in [q for q in NE['questions'] + newN['questions'] if q.get('case') == c['id']][:1]:
            q = copy.deepcopy(q); q['id'] = 'u3-' + q['id']; q['module'] = uid; q['topic'] = mmap[c['topic']]; q['case'] = nid; nqs.append(q)
    # quiz: lecture questions on the unit's methods, plus the select-the-test scenarios
    qq = [q for q in qs_all if q['topic'] in mmap]; random.shuffle(qq)
    for q in qq[: Q['quiz']]:
        q = copy.deepcopy(q); q['id'] = 'u3-' + q['id']; q['module'] = uid; q['topic'] = mmap[q['topic']]
        q['case'] = ('u3-' + q['case']) if q.get('case') and ('u3-' + q['case']) in seen else None; questions.append(q)
    if key == 'select':
        for q in [q for q in B2['questions'] if q['id'].startswith('s27-sel-')]:
            q = copy.deepcopy(q); q['id'] = 'u3-' + q['id']; q['module'] = uid; q['topic'] = first; questions.append(q)

    # lesson cards: the final-exam cards first, then the original lecture cards for the unit's methods
    chance = f"This unit is {LEVEL[u['level']]}" + ('.' if key == 'select' else f", with a predicted chance of about {round(u['p'] * 100)}% of being a written problem.")
    main = main_ids[0] if main_ids else None
    cards = [{'title': 'What the final asks', 'blocks': [blk(chance)] + [blk(x) for x in t['recognize']], 'core': True, 'img': ('27', pages[0])},
             {'title': 'If nothing else, learn this', 'blocks': [blk(x) for x in t['core']], 'core': True, 'img': ('27', pages[0])}]
    for j, b in enumerate(t['ideas']):
        cards.append({'title': b['heading'][0].upper() + b['heading'][1:], 'blocks': [blk(x) for x in b['points']], 'core': w > 1, 'img': ('27', pages[(j + 1) % len(pages)])})
    if main:
        mc = next(x for x in cases if x['id'] == main)
        cards.append({'title': 'A full answer, step by step · ' + mc['title'].split(' · ', 1)[-1], 'paragraphs': ['Every step of the full answer is worked below, with the general equation first and then the numbers.'], 'case': main, 'core': True, 'img': ('27', pages[min(1, len(pages) - 1)])})
    fa = [c_ for c_ in cards if c_['title'].startswith('A full answer')]
    if fa: cards.remove(fa[0]); cards.insert(2, fa[0])
    if key == 'select':
        cards.insert(2, {'title': 'The questions to ask, in order', 'paragraphs': ['Each description is answered by asking the same questions in the same order.'],
                      'stepCards': [{'title': blk(s_['do'])['text'], 'general': blk(s_['do'])['math'], 'work': [], 'words': s_['why']} for s_ in t['steps']], 'core': True, 'img': ('27', 85)})
    if t['formulas'] or t['table']:
        cards.append({'title': 'Equations and the table to use', 'blocks': [{'text': f['meaning'], 'math': [f['tex']]} for f in t['formulas']] + ([blk(t['table']['which']), blk(t['table']['how'])] if t['table'] else []),
                      'core': True, 'img': ('27', pages[-1])})
    # original lecture cards (Module II session slides) for this unit's methods, in lecture order
    light = w == 1; nlight = 0; focus_cards = cards; cards = []
    for sess in u['sessions']:
        src_mod = next((m for m in B1['modules'] + B2['modules'] if m['id'] == sess), None)
        if not src_mod: continue
        for sl in src_mod['slides']:
            if sl['topic'] not in mmap or (light and not (sl.get('core') or sl.get('case'))): continue
            if light:
                if nlight >= 14 and not sl.get('case'): continue
                nlight += 1
            cid = sl.get('case')
            if cid:
                src_case = next((c for c in B1['cases'] + B2['cases'] if c['id'] == cid), None)
                cid = add_case(src_case, uid, mmap[src_case['topic']] if src_case['topic'] in mmap else mmap[sl['topic']], 'u3-' + cid) if src_case else None
            cards.append({'title': sl['title'], 'paragraphs': sl['paragraphs'], 'equations': sl.get('equations') or [], 'symbols': sl.get('symbols') or '',
                          'case': cid, 'subset': sl.get('subset'), 'core': bool(sl.get('core')), 'hypotheses': sl.get('hypotheses'), 'img': (str(sess), sl['page']),
                          'from': f'Session {sess} page {sl["page"]}', 'topic': mmap[sl['topic']], 'lecture': True})
    lecture_cards = cards; cards = focus_cards
    for cid in main_ids[1:] + ex_ids:
        c = next(x for x in cases if x['id'] == cid)
        cards.append({'title': 'Worked example · ' + c['title'].split(' · ', 1)[-1], 'paragraphs': [c['tasks'][0] if c.get('tasks') else c['title']], 'case': cid, 'core': False, 'img': ('27', pages[0])})
    cards.append({'title': 'Mistakes to avoid', 'blocks': [blk(x) for x in t['traps']], 'core': w > 1, 'img': ('27', pages[-1])})
    cards.append({'title': 'Quick recall', 'blocks': [{'text': r['q'] + ' ' + blk(r['a'])['text'], 'math': blk(r['a'])['math']} for r in t['recall']], 'core': False, 'img': ('27', pages[-1])})
    cards = cards + lecture_cards
    folder = ROOT / 'assets' / f'session{uid}'; folder.mkdir(exist_ok=True)
    slides = []
    for i, cd in enumerate(cards, 1):
        sess, pg = cd['img']
        shutil.copyfile(ROOT / 'assets' / f'session{sess}' / f'{pg}.webp', folder / f'{i}.webp')
        if cd.get('blocks'): cd['paragraphs'] = [b_['text'] for b_ in cd['blocks']]
        sl = {'page': i, 'title': cd['title'], 'topic': cd.get('topic') or next(iter(mmap.values()), first), 'paragraphs': cd['paragraphs'], 'equations': cd.get('equations', []),
              'symbols': cd.get('symbols', ''), 'case': cd.get('case'), 'subset': cd.get('subset'), 'core': cd['core'], 'module': uid, 'source': cd.get('from', f'Final review page {pg}')}
        if cd.get('hypotheses'): sl['hypotheses'] = cd['hypotheses']
        if cd.get('stepCards'): sl['stepCards'] = cd['stepCards']
        if cd.get('blocks'): sl['blocks'] = cd['blocks']
        if cd.get('lecture'): sl['lecture'] = True
        slides.append(sl)
    for old in folder.glob('*.webp'):
        if int(old.stem) > len(cards): old.unlink()
    # the combined order used before the split: exam cards (ideas before the full answer), lecture cards, then examples, mistakes, recall
    tl = lambda s_: s_['title']
    fs_ = [s_ for s_ in slides if not s_.get('lecture')]; ls_ = [s_ for s_ in slides if s_.get('lecture')]
    head = [s_ for s_ in fs_ if tl(s_) in ('What the final asks', 'If nothing else, learn this')]
    full = [s_ for s_ in fs_ if tl(s_).startswith('A full answer') or tl(s_) == 'The questions to ask, in order']
    eqs = [s_ for s_ in fs_ if tl(s_) == 'Equations and the table to use']
    tail = [s_ for s_ in fs_ if tl(s_).startswith('Worked example') or tl(s_) in ('Mistakes to avoid', 'Quick recall')]
    ideas = [s_ for s_ in fs_ if s_ not in head + full + eqs + tail]
    combined = [s_['page'] for s_ in head + ideas + full + eqs + ls_ + tail]
    assert sorted(combined) == sorted(s_['page'] for s_ in slides)
    modules.append({'combinedOrder': combined, 'id': uid, 'title': u['title'], 'date': '', 'count': len(slides), 'pdf': 'sources/session27.pdf', 'slides': slides, 'unitKey': key, 'sessions': u['sessions']})
    units.append({'id': uid, 'key': key, 'title': u['title'], 'sessions': u['sessions'], 'weight': w, 'p': u['p'], 'level': u['level'], 'evidence': u['evidence'],
                  'core': [blk(x) for x in t['core']], 'steps': [blk(s['do'])['text'] for s in t['steps']], 'main': main_ids[0] if main_ids else None, 'formulas': [f['tex'] for f in t['formulas']], 'table': t['table']['which'] if t['table'] else None})

# practice finals with unit case ids
idmap = {}
for c in cases + practice: idmap.setdefault(c['id'], c['id'])
papers = []
for p in M3['papers']:
    ids = []
    for cid in p['cases']:
        nid = cid if cid in idmap else ('u3-' + cid if 'u3-' + cid in idmap else None)
        if nid: ids.append(nid)
    papers.append({**p, 'cases': ids})
# question wording: every question reads like an exam question (authoring/m3/questions, checked by check_questions.py)
QDIR = ROOT / 'authoring' / 'm3' / 'questions'
OVR = {}
for g in ('lecture', 'course', 'neuro'):
    f = QDIR / f'{g}.json'
    if f.exists(): OVR.update(json.loads(f.read_text()))
FS_TITLE = {'fs-q1-carp-ci': 'Reading time with a computer-assisted mammogram protocol', 'fs-q2-warts-mcnemar': 'Duct tape versus cryotherapy for warts',
            'fs-q3-csf-paired': 'Cerebrospinal fluid flow while awake and asleep', 'fs-q4-pain-friedman': 'Chronic pain under three treatments and a control',
            'fs-q5-mindfulness-mw': 'Focused time after mindfulness training or classical music (part 1)', 'fs-q5-mindfulness-t': 'Focused time after mindfulness training or classical music (part 2)'}
for c in cases + practice + ncases:
    o = OVR.get(c['id'])
    if o:
        c['title'], c['context'], c['tasks'] = o['title'], o['context'], o['tasks']
        for k, w_ in (o.get('steps') or {}).items(): c['steps'][int(k)]['words'] = w_
    elif c['id'] in FS_TITLE:
        c['title'] = FS_TITLE[c['id']]
        if c['id'] == 'fs-q1-carp-ci':
            c['steps'][3]['words'] = 'The two-tailed t table has no row for 498 degrees of freedom. Row 200 gives 1.972, slightly larger than the exact cutoff 1.965, so the interval is slightly wider than a true 95% interval.'
    elif c['id'].startswith('m3-') and ' · ' in c['title']:
        c['title'] = c['title'].split(' · ', 1)[1]
byid = {c['id']: c for c in cases + practice + ncases}
for m in modules:
    for sl in m['slides']:
        for pre in ('Worked example · ', 'A full answer, step by step · '):
            if sl['title'].startswith(pre) and sl.get('case') in byid: sl['title'] = pre + byid[sl['case']]['title']
data = {'revision': 'm3s-1', 'modules': modules, 'methods': methods, 'cases': cases + practice + ncases, 'questions': questions,
        'sourceNotes': [], 'practice': practice, 'neuro': {'cases': ncases, 'questions': nqs}, 'papers': papers, 'units': units}
(ROOT / 'm3-scope-data.js').write_text('// Built by authoring/build_m3_scope.py. Do not edit by hand.\nconst BME_MODULE_III=' + json.dumps(data, ensure_ascii=False) + ';\n')
print('wrote m3-scope-data.js', [(m['id'], m['unitKey'], m['count']) for m in modules])
print('methods', len(methods), 'cases', len(cases), 'practice', len(practice), 'neuro', len(ncases), len(nqs), 'questions', len(questions), 'papers', [len(p['cases']) for p in papers])
missing = [s['case'] for m in modules for s in m['slides'] if s['case'] and s['case'] not in {c['id'] for c in data['cases']}]
assert not missing, missing
