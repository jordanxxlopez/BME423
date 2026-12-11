"""Check rewritten Module III question wording against QUESTION_SPEC.md.
Usage: python3 authoring/m3/questions/check_questions.py lecture|course|neuro
"""
import json, re, sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
g = sys.argv[1]
src = {c['id']: c for c in json.loads((HERE / f'source_{g}.json').read_text())}
new = json.loads((HERE / f'{g}.json').read_text())
P = []
REF = re.compile(r"\b(slides?|Session \d+|sessions?|Table \d+-\d+|lecture|textbook|printed|as on the|reproduce|retain(ing)? intermediate|course pooled|Given:|Using the column totals|Supplemental|Worked example|lecture exercise|PDF page|\.pdf)\b", re.I)
TESTNAME = re.compile(r"\b(t test|t-test|Mann-Whitney|Wilcoxon|Kruskal-Wallis|Friedman|McNemar|chi-square|log-rank|ANOVA|analysis of variance|regression|confidence interval|Kaplan-Meier|k-means|K-NN|z test)\b", re.I)
NUM = re.compile(r'(?<![\w.])[-−]?\d+(?:[.,]\d+)?(?![\w])')
norm = lambda s: s.replace('−', '-').replace(',', '')
def nums(s): return {norm(x) for x in NUM.findall(s or '')}
for i, c in src.items():
    n = new.get(i)
    if not n: P.append(f'{i}: missing'); continue
    for k in ('title', 'context', 'tasks'):
        if k not in n: P.append(f'{i}: missing {k}')
    text = n.get('title', '') + ' ' + n.get('context', '') + ' ' + ' '.join(n.get('tasks', []))
    m = REF.search(text)
    if m: P.append(f'{i}: reference wording "{m.group(0)}"')
    m = TESTNAME.search(n.get('title', ''))
    if m: P.append(f'{i}: title names the method "{m.group(0)}"')
    if not n.get('tasks'): P.append(f'{i}: no tasks')
    have = nums(text) | nums(json.dumps(c.get('table'), ensure_ascii=False)) | nums(json.dumps(c.get('rOutput'), ensure_ascii=False))
    lost = sorted(x for x in nums(c['context'] + ' ' + ' '.join(c['tasks'])) if x not in have and not re.fullmatch(r'-?\d', x) and x not in {str(k) for k in range(17, 28)})
    if lost: P.append(f'{i}: numbers dropped from the question: {lost[:6]}')
    for k, w in (n.get('steps') or {}).items():
        k = int(k)
        if k >= len(c['steps']): P.append(f'{i}: step {k} does not exist'); continue
        old = c['steps'][k]['words']
        if REF.search(w): P.append(f'{i}: step {k} still has reference wording')
        miss = sorted(nums(old) - nums(w))
        if miss: P.append(f'{i}: step {k} lost numbers {miss[:5]}')
    for k, st in enumerate(c['steps']):
        if REF.search(st['words']) and str(k) not in (n.get('steps') or {}): P.append(f'{i}: step {k} words mention a source and were not rewritten')
extra = set(new) - set(src)
if extra: P.append(f'unknown ids: {sorted(extra)[:5]}')
print('\n'.join(P) if P else f'OK: {len(src)} questions')
sys.exit(1 if P else 0)
