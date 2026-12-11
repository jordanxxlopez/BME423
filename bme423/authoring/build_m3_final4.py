"""Module III final-exam pages (Study this first, Notes by topic, What to know by the end, What you can be asked).
Writes m3-final4-data.js (const BME_M3_FINAL4) from the unit text (authoring/m3/units), the variation and
question content (authoring/m3/final4, checked by check_final4.py) and the Module III collections
(m3-scope-data.js) for the original lecture cards and the worked questions.
Run after build_m3_scope.py:  python3 bme423/authoring/build_m3_final4.py
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
M3 = json.loads((ROOT / 'm3-scope-data.js').read_text().split('=', 1)[1].rstrip().rstrip(';'))
U = M3['units']; mods = {m['id']: m for m in M3['modules']}
case_ids = {c['id'] for c in M3['cases']}
out = []
for u in U:
    key = u['key']; text = json.loads((ROOT / 'authoring' / 'm3' / 'units' / f'{key}.json').read_text())
    f4p = ROOT / 'authoring' / 'm3' / 'final4' / f'{key}.json'
    f4 = json.loads(f4p.read_text()) if f4p.exists() else {'variations': [], 'objectives': [], 'ask': []}
    m = mods[u['id']]
    focus = [s for s in m['slides'] if not s.get('lecture')]
    lecture = [{'page': s['page'], 'title': s['title'], 'paragraphs': s['paragraphs'], 'equations': s.get('equations') or [], 'source': s.get('source', ''), 'case': s.get('case'), 'subset': s.get('subset')} for s in m['slides'] if s.get('lecture')]
    shown = {s.get('case') for s in m['slides'] if s.get('case')}
    tries = [c['id'] for c in M3['cases'] if c.get('module') == u['id'] and c['id'] not in shown and c['id'] != u.get('main')]
    main = u.get('main')
    worked = [s['case'] for s in focus if s.get('case')]
    supp = [c for c in worked if c.startswith('fs-')]
    exam = [c for c in worked if c.startswith('m3-')]
    other = [c for c in worked if c not in supp + exam and c != main]
    out.append({'id': u['id'], 'key': key, 'title': u['title'], 'sessions': u['sessions'], 'weight': u['weight'], 'p': u['p'], 'level': u['level'],
                'core': text['core'], 'recognize': text['recognize'], 'ideas': text['ideas'], 'formulas': text['formulas'], 'table': text['table'], 'traps': text['traps'], 'recall': text['recall'],
                'main': main if main in case_ids else None, 'questions': {'supp': supp, 'exam': exam, 'other': other[:6]},
                'tries': tries, 'variations': f4['variations'], 'objectives': f4['objectives'], 'ask': f4['ask'], 'lecture': lecture,
                'reviewImg': f"assets/session{u['id']}/1.webp"})
(ROOT / 'm3-final4-data.js').write_text('// Built by authoring/build_m3_final4.py. Do not edit by hand.\nconst BME_M3_FINAL4=' + json.dumps({'units': out}, ensure_ascii=False) + ';\n')
print('wrote m3-final4-data.js', [(x['key'], len(x['variations']), len(x['objectives']), len(x['ask']), len(x['lecture'])) for x in out])
