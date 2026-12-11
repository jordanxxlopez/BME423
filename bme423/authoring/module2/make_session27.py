"""Build authoring/module2/session27.json, the Final Exam Review collection.

Each review page repeats a slide from Sessions 17 to 26. The page is matched to that slide (text match,
checked by hand, overrides below) and reuses its checked explanation, equations and symbols. Pages
with no earlier slide (1, 23, 82 to 86) have their own paragraphs here. Methods, example cases and quiz
questions are copied from the teaching sessions under review ids, plus the select-the-test scenarios
and the five supplemental final questions from m2-final-data.js.
Run:  python3 bme423/authoring/module2/make_session27.py   then build_module2_sessions.py
"""
import json, re, copy, random, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
A = ROOT / 'authoring' / 'module2'
SCR = pathlib.Path('/private/tmp/claude-501/s/735844302325/scratchpad/s27b')
random.seed(27)

packs = {17: json.load(open(SCR / 's17.json'))}
for n in range(18, 27): packs[n] = json.load(open(A / f'session{n}.json'))
slide = lambda n, p: next(s for s in packs[n]['module']['slides'] if s['page'] == p)
final = json.loads((ROOT / 'm2-final-data.js').read_text().split('=', 1)[1].rstrip().rstrip(';'))

# section of each page and its review method
SEC = {d['page']: d['section'] for d in final['deck']['pages']}
METHOD_OF = {'I': ('s27ci', 17, 'twoMeans'), 'II': ('s27reg', 18, 's18slope'), 'III': ('s27paired', 20, 's20paired'),
             'IV': ('s27rmanova', 21, 's21rmAnova'), 'V': ('s27mcnemar', 21, 's21mcnemar'), 'VI': ('s27ml', 22, 's22kmeans'),
             'VII': ('s27mw', 24, 's24mwnormal'), 'VIII': ('s27wilcoxon', 24, 's24wnormal'), 'IX': ('s27kw', 25, 's25kw'),
             'X': ('s27friedman', 25, 's25friedchi'), 'XI': ('s27survival', 26, 's26logrank'), 'XII': ('s27r', 26, 's26routput'),
             'SEL': ('s27select', 25, 's25choose')}
SECTION_TITLE = {s['id']: s['title'] for s in final['deck']['sections']}

match = {p: (n, q) for p, _, n, q in json.load(open(SCR / 'match.json'))}
match.update({18: (18, 41), 25: (19, 33), 42: (22, 20), 44: (22, 32), 45: (22, 34), 46: (22, 35), 47: (22, 36), 48: (22, 37), 49: (22, 38),
              53: (23, 22), 54: (23, 17), 58: (24, 9), 59: (24, 13), 62: (24, 12), 63: (24, 20), 64: (24, 23), 66: (24, 25), 67: (24, 21),
              80: (26, 29), 81: (26, 30)})

OWN = {
 1: ('Final exam review outline', 'SEL', [
   'The final review covers the second half of the course in twelve parts. Parts I and II are confidence intervals and the regression family: simple linear regression, correlation, multiple linear regression and logistic regression.',
   'Parts III to V are the designs that measure the same subjects more than once: the paired t test, repeated measures analysis of variance and McNemar\'s test. Part VI is machine learning, with clustering, classification and neural networks.',
   'Parts VII to XI are the rank tests (Mann-Whitney, Wilcoxon signed-rank, Kruskal-Wallis and Friedman) and survival analysis with the log-rank test. Part XII is the R code and output that the exam can ask about.'], [], ''),
 23: ('Multiple linear regression example: infant systolic blood pressure', 'II', [
   'Data for 16 infants list birthweight in ounces, age in days and systolic blood pressure in mm Hg. Systolic blood pressure is the dependent variable, and birthweight and age are the two explanatory variables.',
   'The best-fit regression plane is SBP = 53.45 + 0.126 x₁ + 5.89 x₂. Each coefficient is the change in the outcome for one unit of its own variable while the other variable is held fixed.',
   'So systolic blood pressure rises by about 0.126 mm Hg for each additional ounce of birthweight at a fixed age, and by about 5.89 mm Hg for each additional day of age at a fixed birthweight.'],
   ['\\widehat{SBP}=53.45+0.126\\,x_1+5.89\\,x_2'], '\\(x_1\\) (birthweight, oz), \\(x_2\\) (age, days), \\(\\widehat{SBP}\\) (predicted systolic blood pressure, mm Hg).'),
 82: ('R code and outputs to know for the final', 'XII', [
   'The lm() function is written for one or more explanatory variables, as in lm(y ~ x) for simple linear regression and lm(y ~ x1 + x2) for multiple linear regression.',
   'Output is read, not written: lm() and glm() results as summary() prints them, kmeans() and knn() results as fitted() or similar prints them, and Surv(), survfit() and survdiff() results as summary() prints them.',
   'The pairedSamplesTTest() function is crossed off the list, so paired t test output in R is not part of the final.'], [], ''),
 83: ('Summary of statistical methods to test hypotheses', 'SEL', [
   'The summary table sorts tests by the scale of measurement in the rows and the type of experiment in the columns. The circled entries are the tests added in the second half of the course.',
   'For interval data from Normal populations, the paired t test covers one treatment before and after in the same individuals, repeated measures analysis of variance covers several treatments in the same individuals, and linear regression and correlation cover the association between two variables.',
   'For nominal data McNemar\'s test covers before and after in the same individuals and logistic regression covers association, for ordinal data the four rank tests fill the same columns, and for survival time the log-rank test compares two groups. The z test sits with the nominal two-group tests.'], [], ''),
 84: ('Final exam information', 'SEL', [
   'The final exam takes 90 minutes, on Monday, December 14 from 8:00 to 9:30 AM in GFS 116, and has 6 to 8 questions. It covers all material from October 21 through November 30, confidence intervals through survival analysis.',
   'Two 8.5 by 11 inch double-sided note sheets are allowed, along with all the statistical tables without notes, printed from Brightspace, since no tables are handed out. A calculator is required, and a phone does not count as one.',
   'One question asks for the method to use in about 10 to 15 short scenarios, like the last question of Homework 4. Review sources are the textbook readings, the slides, the homework, the end-of-chapter questions and the supplemental questions on Brightspace.'], [], ''),
 85: ('Sample select-the-test question: the instructions and the list', 'SEL', [
   'Each lettered description gets the number of the appropriate test or approach from the list. More than one answer can be correct, but only one number per description is counted, and a test may be used more than once.',
   'Interval data are taken as Normally distributed with equal variances unless the description says otherwise, so a statement that the data are not Normal is the cue for a rank test.',
   'The list has 17 entries: repeated measures ANOVA, log-rank, Mann-Whitney, relative risk, analysis of variance, unpaired t, chi-square, paired t, McNemar, Wilcoxon signed-rank, odds ratio, simple linear regression, survival analysis, Friedman, z test, multiple linear regression and Kruskal-Wallis.'], [], ''),
 86: ('Sample select-the-test question: three scenarios', 'SEL', [
   'Cancer stage I to IV in patients from three decades is ordinal data in three groups of different patients, so the answer is the Kruskal-Wallis test, number 17.',
   'Clear or not clear post-surgical instructions in three language groups of 20 patients is nominal data in three groups of different patients, so the answer is the chi-square analysis of contingency, number 7.',
   'Finger length in the same 25 girls at ages 12 and 18, with data that are not Normal, is two observations in the same subjects without Normality, so the answer is the Wilcoxon signed-rank test, number 10.'], [], ''),
}

def topic_of(p):
    sec = SEC.get(p)
    return METHOD_OF['SEL' if sec in (None, 'END') else sec][0]

slides = []
for p in range(1, 87):
    if p in OWN:
        title, sec, paras, eqs, sym = OWN[p]
        slides.append({'page': p, 'title': title, 'topic': METHOD_OF[sec][0], 'paragraphs': paras, 'equations': eqs, 'symbols': sym, 'case': None, 'subset': None, 'core': True})
        continue
    n, q = match[p]; o = slide(n, q)
    slides.append({'page': p, 'title': o['title'], 'topic': topic_of(p), 'paragraphs': list(o['paragraphs']), 'equations': list(o.get('equations') or []),
                   'symbols': o.get('symbols') or '', 'case': None, 'subset': None, 'core': bool(o.get('core')), 'from': f'Session {n} page {q}'})

methods, cases, questions = [], [], []
for sec, (mid, n, src) in METHOD_OF.items():
    m = copy.deepcopy(next(x for x in packs[n]['methods'] if x['id'] == src))
    ex = copy.deepcopy(next(c for c in packs[n]['cases'] if c['id'] == m['example']))
    ex['id'] = 's27-' + ex['id']; ex['topic'] = mid; ex['module'] = 27
    ex['source'] = f"{ex.get('source', '')} (from Session {n})".strip()
    cases.append(ex)
    pages = [s['page'] for s in slides if s['topic'] == mid]
    title = 'Select the test from the design and the data' if sec == 'SEL' else f"{SECTION_TITLE[sec]} · {m['title']}"
    methods.append({**m, 'id': mid, 'title': title, 'pages': pages, 'example': ex['id']})
    qs = [q for q in packs[n]['questions'] if q['topic'] == src][:3]
    for i, q in enumerate(qs):
        q = copy.deepcopy(q); q['id'] = f'{mid}-q{i+1}'; q['module'] = 27; q['topic'] = mid
        q['case'] = ex['id'] if q.get('case') == m['example'] else None
        questions.append(q)

SUPP_TOPIC = {'fs-q1-carp-ci': 's27ci', 'fs-q2-warts-mcnemar': 's27mcnemar', 'fs-q3-csf-paired': 's27paired',
              'fs-q4-pain-friedman': 's27friedman', 'fs-q5-mindfulness-mw': 's27mw', 'fs-q5-mindfulness-t': 's27mw'}
for c in final['supplemental']:
    c = copy.deepcopy(c); c['id'] = 's27-' + c['id']; c['topic'] = SUPP_TOPIC[c['id'][4:]]; c['module'] = 27
    for st in c['steps']:
        if 'tableLookup' in st and not st['tableLookup']['path'].startswith('sources/tables/'):
            st['tableLookup'] = {**st['tableLookup'], 'path': 'sources/tables/Friedman_ChiSquared_Table.pdf', 'pSource': 'sources/session25.pdf page 11'}
    cases.append(c)

OPTS = final['options']
NEAR = {1: [8, 14, 5], 2: [13, 6, 7], 3: [6, 10, 17], 4: [11, 7, 15], 5: [1, 17, 6], 6: [8, 3, 5], 7: [9, 15, 17], 8: [6, 10, 1],
        9: [7, 8, 10], 10: [8, 3, 14], 11: [4, 7, 9], 12: [16, 8, 6], 13: [2, 12, 6], 14: [1, 17, 10], 15: [7, 9, 6], 16: [12, 5, 1], 17: [5, 14, 3],
        18: [19, 20, 21], 19: [18, 20, 7], 20: [18, 21, 19], 21: [16, 12, 11], 22: [6, 23, 15], 23: [4, 11, 22]}
for it in final['items']:
    pool = NEAR[it['answer']] + [5, 6, 7, 8, 1, 3, 10, 14, 17, 12]
    wrong = [w for i, w in enumerate(pool) if w not in it['also'] and w != it['answer'] and w not in pool[:i]][:3]
    opts = [it['answer']] + wrong; random.shuffle(opts)
    questions.append({'id': f"s27-sel-{it['id']}", 'module': 27, 'topic': 's27select',
                      'stem': it['text'] + ' Which test or approach from the list applies?',
                      'options': [f'{o}) {OPTS[o-1]}' for o in opts], 'correct': opts.index(it['answer']),
                      'why': f"{it['why']} Data: {it['scale']}. Design: {it['design']}.", 'case': None, 'equations': []})

pack = {'module': {'id': 27, 'title': 'Final exam review', 'date': '2026-12-02', 'count': 86, 'pdf': 'sources/session27.pdf', 'pptx': 'sources/session27.pptx', 'slides': slides},
        'methods': methods, 'cases': cases, 'questions': questions,
        'sourceNotes': [{'page': 1, 'text': 'The outline spells "Kruskal-Wallace"; the test is Kruskal-Wallis.'},
                        {'page': 83, 'text': 'The summary table prints "Cochrane Q"; the test is Cochran\'s Q, and it is not covered in the course.'},
                        {'page': 85, 'text': 'The final uses this 17-test list and its numbering, which differs from the 22-test list in Homework 4 Problem 4.'}]}
(A / 'session27.json').write_text(json.dumps(pack, ensure_ascii=False, indent=1))
print('session27.json', len(slides), 'slides', len(methods), 'methods', len(cases), 'cases', len(questions), 'questions')
