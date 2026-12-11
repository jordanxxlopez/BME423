"""Session 27 mixed review packs from the checked banks of Sessions 17-26.

practice/session27.json: one course-style problem per review section (I-XII), copied from the
checked practice packs under p27- ids. neuro/session27a.json and session27b.json: one neuroscience
problem per section each, with their quiz questions, copied under n27- ids. Each copy keeps its
checked work; only id, module and topic (the Session 27 review method) change.
Run:  python3 bme423/authoring/module2/make_session27_extra.py
"""
import json, copy, pathlib
A = pathlib.Path(__file__).resolve().parent
SEC = [('s27ci', 17, ['twoMeans', 'oneMean', 'twoProportions', 'oneProportion']), ('s27reg', 18, ['s18slope', 's18corr', 's18line']),
       ('s27reg', 19, ['s19mlrtest', 's19logistic']), ('s27paired', 20, ['s20paired']), ('s27rmanova', 21, ['s21rmAnova']),
       ('s27mcnemar', 21, ['s21mcnemar', 's21diagnostic']), ('s27ml', 22, ['s22kmeans', 's22knn']), ('s27ml', 23, ['s23confusion', 's23sensspec', 's23knn']),
       ('s27mw', 24, ['s24mwnormal', 's24mwtable']), ('s27wilcoxon', 24, ['s24wnormal', 's24wtable']), ('s27kw', 25, ['s25kw', 's25kwties']),
       ('s27friedman', 25, ['s25friedchi', 's25friedtable']), ('s27survival', 26, ['s26km', 's26logrank', 's26median', 's26ci']),
       ('s27r', 26, ['s26routput'])]

def pick(cases, topics, k):
    got = [c for t in topics for c in cases if c['topic'] == t]
    return got[k % len(got)] if got else None

def retag(c, prefix, topic):
    c = copy.deepcopy(c); old = c['id']; c['id'] = f"{prefix}27-{old.split('-', 1)[1]}"; c['module'] = 27; c['topic'] = topic
    return old, c

# practice
out = []
for topic, n, srcs in SEC:
    c = pick(json.load(open(A / 'practice' / f'session{n}.json'))['cases'], srcs, 1)
    if c: out.append(retag(c, 'p', topic)[1])
(A / 'practice' / 'session27.json').write_text(json.dumps({'session': 27, 'cases': out}, ensure_ascii=False, indent=1))
print('practice 27:', len(out), [c['id'] for c in out])

# neuroscience, a and b
for half, k in (('a', 0), ('b', 1)):
    cases, qs = [], []
    for i, (topic, n, srcs) in enumerate(SEC):
        pack = json.load(open(A / 'neuro' / f'session{n}{half}.json'))
        c = pick(pack['cases'], srcs, k + i)
        if not c: continue
        old, nc = retag(c, 'n', topic); cases.append(nc)
        for q in [q for q in pack['questions'] if q.get('case') == old][:1] or [q for q in pack['questions'] if q['topic'] in srcs and not q.get('case')][:1]:
            q = copy.deepcopy(q); q['id'] = f"m2-n27-q{half}{len(qs) + 1:02d}"; q['module'] = 27; q['topic'] = topic
            q['case'] = nc['id'] if q.get('case') == old else None; qs.append(q)
    base = json.load(open(A / 'neuro' / 'session25a.json'))
    pack = {k2: v for k2, v in base.items() if k2 not in ('cases', 'questions')}
    pack.update({'session': 27, 'cases': cases, 'questions': qs})
    (A / 'neuro' / f'session27{half}.json').write_text(json.dumps(pack, ensure_ascii=False, indent=1))
    print(f'neuro 27{half}:', len(cases), 'cases', len(qs), 'questions')
