"""Predict how likely each unit is to appear as a written problem on the final.

Evidence per unit (sources in authoring/m3/sources):
  S  supplemental final questions that use it ("these are how the questions show up")
  H  homework 3 and 4 points spent on it (the two homeworks named as review material)
  T  lines of the final-review transcript spent on it (review_emphasis.md)
  D  pages of the final-review deck spent on it (Session 27)
Each is turned into a share across units and combined with fixed weights (S .40, H .30, T .15, D .15).
Machine learning is multiplied by 0.15 because the review said there are no machine-learning
calculations (only choosing the method and reading output).
The exam is simulated as the select-the-test question plus 5, 6 or 7 written problems drawn without
replacement in proportion to the combined score. Output: authoring/m3/emphasis.json.
"""
import json, pathlib, numpy as np
HERE = pathlib.Path(__file__).resolve().parent
U = ['ci', 'slr', 'mlr', 'paired', 'rmanova', 'mcnemar', 'ml', 'mw', 'wilcoxon', 'kw', 'friedman', 'survival']
S = dict(ci=1, slr=0, mlr=0, paired=1, rmanova=0, mcnemar=1, ml=0, mw=1, wilcoxon=0, kw=0, friedman=1, survival=0)
H = dict(ci=15, slr=35, mlr=30, paired=30 + 10, rmanova=0, mcnemar=0, ml=0, mw=0, wilcoxon=20, kw=25, friedman=0, survival=25)  # HW4 P1: Wilcoxon + its paired t
T = dict(ci=19, slr=33, mlr=18, paired=8, rmanova=15, mcnemar=0, ml=25, mw=18, wilcoxon=7, kw=7, friedman=8, survival=9)
D = dict(ci=5, slr=12, mlr=10, paired=2, rmanova=5, mcnemar=1, ml=21, mw=5, wilcoxon=5, kw=3, friedman=4, survival=7)
W = dict(S=.40, H=.30, T=.15, D=.15)
share = lambda d: np.array([d[u] for u in U], float) / sum(d.values())
score = W['S'] * share(S) + W['H'] * share(H) + W['T'] * share(T) + W['D'] * share(D)
score[U.index('ml')] *= 0.15
score /= score.sum()
rng = np.random.default_rng(423); hits = np.zeros(len(U)); N = 200000
for _ in range(N):
    k = rng.integers(5, 8); hits[rng.choice(len(U), size=k, replace=False, p=score)] += 1
p = hits / N
def level(x): return 'very likely' if x >= .75 else 'likely' if x >= .5 else 'possible' if x >= .3 else 'less likely'
def weight(x): return 3 if x >= .6 else 2 if x >= .3 else 1
out = {u: {'score': round(float(score[i]), 4), 'p': round(float(p[i]), 2), 'level': level(p[i]), 'weight': weight(p[i]),
           'evidence': {'supplemental': S[u], 'homeworkPoints': H[u], 'reviewLines': T[u], 'reviewPages': D[u]}} for i, u in enumerate(U)}
out['select'] = {'score': None, 'p': 1.0, 'level': 'certain', 'weight': 3, 'evidence': {'note': 'Announced for every final'}}
(HERE / 'emphasis.json').write_text(json.dumps(out, indent=1))
for u in U: print(f"{u:9s} score {out[u]['score']:.3f}  P(on exam) {out[u]['p']:.2f}  {out[u]['level']:12s} weight {out[u]['weight']}")
