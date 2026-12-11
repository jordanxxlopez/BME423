"""MODULE III · Final exam. Writes m3-data.js.

Units follow the lecture order (Sessions 17 to 26, then the select-the-test question), each weighted by
its emphasis for the final (the Session 27 review, the supplemental final questions, Homework 4 and the
exam notes). New exam-style versions of the five supplemental question types are generated here with
every number recomputed and every cutoff taken from the printed class tables (values transcribed from
t_table.pdf pages 1-2, Chi_Squared_Table2.pdf and the Friedman table as printed in Session 25 page 11).
Course-style, neuroscience and quiz items are drawn from the checked Module II banks by weight.
Run:  python3 bme423/authoring/build_m3.py
"""
import json, re, random, pathlib, subprocess
import numpy as np, scipy.stats as st
ROOT = pathlib.Path(__file__).resolve().parents[1]
A = ROOT / 'authoring' / 'module2'
random.seed(423)
def close(a, b, tol=6e-4): assert abs(a - b) <= tol * max(1, abs(b)), (a, b)

# ---------------- printed tables
TCOLS = ['0.05', '0.02', '0.01', '0.005', '0.002', '0.001']
TROW = {  # t_table.pdf page 1 (two-tailed)
 7: [2.365, 2.998, 3.499, 4.029, 4.785, 5.408], 8: [2.306, 2.896, 3.355, 3.833, 4.501, 5.041], 9: [2.262, 2.821, 3.250, 3.690, 4.297, 4.781],
 10: [2.228, 2.764, 3.169, 3.581, 4.144, 4.587], 11: [2.201, 2.718, 3.106, 3.497, 4.025, 4.437], 18: [2.101, 2.552, 2.878, 3.197, 3.610, 3.922],
 20: [2.086, 2.528, 2.845, 3.153, 3.552, 3.850], 22: [2.074, 2.508, 2.819, 3.119, 3.505, 3.792], 24: [2.064, 2.492, 2.797, 3.091, 3.467, 3.745],
 26: [2.056, 2.479, 2.779, 3.067, 3.435, 3.707], 38: [2.024, 2.429, 2.712, 2.980, 3.319, 3.566]}
TINF = [1.9600, 2.3263, 2.5758, 2.8070, 3.0902, 3.2905]  # t_table.pdf page 2, row ∞
for df, row in TROW.items():  # the transcription agrees with the t distribution to the printed precision
    for a, v in zip(TCOLS, row): assert abs(st.t.ppf(1 - float(a) / 2, df) - v) <= 0.0015, (df, a, v)
CHI1 = [('0.05', 3.841), ('0.025', 5.024), ('0.01', 6.635), ('0.005', 7.879)]  # Chi_Squared_Table2.pdf, df 1
FRIED = {(4, 6): [(7.60, '.043'), (10.20, '.010')], (3, 8): [(6.25, '.047'), (9.00, '.010')], (3, 10): [(6.20, '.046'), (8.60, '.012')]}
TT, CHI2, FRT = 'sources/tables/t_table.pdf', 'sources/tables/Chi_Squared_Table2.pdf', 'sources/tables/Friedman_ChiSquared_Table.pdf'

def tdecide(t, row):
    over = [a for a, v in zip(TCOLS, row) if abs(t) > v]
    return (True, f'P < {over[-1]}', over[-1]) if over else (False, 'P > 0.05', None)
def lk(path, page, row, col, val, approx=False, df=None, extra=None):
    d = {'path': path, 'page': page, 'row': row, 'column': col, 'value': val, 'actualDf': df, 'approximation': approx}
    if extra: d.update(extra)
    return d
def step(title, general, work, words, look=None):
    s = {'title': title, 'general': general, 'work': work, 'words': words}
    if look: s['tableLookup'] = look
    return s
f3 = lambda x: f'{x:.3f}'
f2 = lambda x: f'{x:.2f}'

CASES = []
def case(**k):
    k.setdefault('module', 17); k['source'] = 'Original exam-style version of a supplemental final question (invented data)'
    k['m3'] = True; k['title'] = k['title'][0].upper() + k['title'][1:]; CASES.append(k); return k

# ---------------- type 1 · CI for a difference of two means (supplemental Question 1)
V1 = [('ci-v1', 'Bone mineral density with and without a vitamin D supplement', 'Bone mineral density (g/cm²) was measured in postmenopausal women given a daily vitamin D supplement for one year and in a separate group given placebo.', 'g/cm²', ('Vitamin D', 'Placebo'), (12, 12), (0.912, 0.071), (0.851, 0.064), 'bone mineral density'),
      ('ci-v2', 'Hospital stay after robotic and open surgery', 'Length of hospital stay (days) was recorded for patients whose prostate was removed with robotic surgery and for a separate group who had open surgery.', 'days', ('Open surgery', 'Robotic surgery'), (15, 13), (4.6, 1.3), (2.9, 1.1), 'length of stay'),
      ('ci-v3', 'Reaction time with two display brightness settings', 'Simple reaction time (ms) was measured in one group of volunteers using a dim display and in a separate group using a bright display.', 'ms', ('Dim display', 'Bright display'), (20, 20), (284.0, 31.0), (271.0, 29.0), 'reaction time'),
      ('ci-v4', 'Wound area after two dressings', 'Remaining wound area (cm²) after four weeks was measured in patients treated with a silver dressing and in a separate group treated with a standard dressing.', 'cm²', ('Standard dressing', 'Silver dressing'), (10, 10), (6.8, 1.9), (4.9, 1.6), 'remaining wound area')]
for cid, title, ctx, u, (g1, g2), (n1, n2), (m1, s1), (m2, s2), what in V1:
    df = n1 + n2 - 2; sp2 = ((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / df; se = np.sqrt(sp2 / n1 + sp2 / n2); tc = TROW[df][0]
    d = m1 - m2; lo, hi = d - tc * se, d + tc * se; sig = lo > 0 or hi < 0
    look = lk(TT, 1, str(df), '0.05', f3(tc))
    case(id='m3-' + cid, title=f'95% CI · {title}', topic='twoMeans', context=ctx + f' The mean {what} was {m1:g} {u} (SD {s1:g} {u}, n = {n1}) in the {g1.lower()} group and {m2:g} {u} (SD {s2:g} {u}, n = {n2}) in the {g2.lower()} group.',
     unit=u, table={'headers': ['Group', 'n', f'Mean ({u})', f'SD ({u})'], 'rows': [[g1, n1, m1, s1], [g2, n2, m2, s2]]},
     tasks=[f'Find the 95% confidence interval of the difference in mean {what} between the {g1.lower()} and {g2.lower()} groups.', 'Is this difference statistically significant at a level of significance of 0.05?'],
     hypotheses={'null': 'H_0:\\mu_1=\\mu_2', 'alternative': 'H_A:\\mu_1\\ne\\mu_2', 'nullWords': f'There is no difference in mean {what} between the two groups.', 'alternativeWords': f'The mean {what} differs between the two groups.'},
     symbols='\\(\\bar x_1,\\bar x_2\\) (sample means), \\(s^2_{\\text{pooled}}\\) (pooled variance), \\(s_{(\\bar x_1-\\bar x_2)}\\) (standard error of the difference), \\(t_{0.05}(\\nu)\\) (two-tailed cutoff).',
     steps=[step('State the procedure and the null hypothesis', ['(\\bar x_1-\\bar x_2)-t_\\alpha(\\nu)s_{(\\bar x_1-\\bar x_2)}<\\mu_1-\\mu_2<(\\bar x_1-\\bar x_2)+t_\\alpha(\\nu)s_{(\\bar x_1-\\bar x_2)}'], ['\\alpha=0.05'],
                 f'The procedure is the 95% confidence interval of the true difference of population means, followed by a check of whether it contains 0. The null hypothesis is that there is no difference in mean {what}.'),
            step('Pool the variances', ['s^2_{\\text{pooled}}=\\frac{(n_1-1)s_1^2+(n_2-1)s_2^2}{n_1+n_2-2}'], [f's^2_{{\\text{{pooled}}}}=\\frac{{({n1}-1)({s1:g})^2+({n2}-1)({s2:g})^2}}{{{n1}+{n2}-2}}={sp2:.5g}'], 'Each group variance is weighted by its degrees of freedom.'),
            step('Standard error of the difference', ['s_{(\\bar x_1-\\bar x_2)}=\\sqrt{\\frac{s^2_{\\text{pooled}}}{n_1}+\\frac{s^2_{\\text{pooled}}}{n_2}}'], [f's_{{(\\bar x_1-\\bar x_2)}}=\\sqrt{{\\frac{{{sp2:.5g}}}{{{n1}}}+\\frac{{{sp2:.5g}}}{{{n2}}}}}={se:.4g}'], 'The standard error measures how much the difference in sample means varies from sample to sample.'),
            step('Read the cutoff', ['\\nu=n_1+n_2-2'], [f'\\nu={df}', f't_{{0.05}}({df})={f3(tc)}'], f'Row {df} of the two-tailed t table, column 0.05, gives {f3(tc)}.', look),
            step('Build the interval', ['(\\bar x_1-\\bar x_2)\\pm t_{0.05}(\\nu)\\,s_{(\\bar x_1-\\bar x_2)}'], [f'{m1:g}-{m2:g}={d:.4g}', f'{f3(tc)}({se:.4g})={tc * se:.4g}', f'{lo:.3g}<\\mu_1-\\mu_2<{hi:.3g}'], 'The margin is the cutoff times the standard error, added to and subtracted from the observed difference.'),
            step('Decide', ['0\\notin\\text{CI}\\Rightarrow\\text{reject }H_0'], [f'0{"\\notin" if sig else "\\in"}({lo:.3g},\\ {hi:.3g})'], 'The interval does not include 0, so the null hypothesis is rejected with P < 0.05.' if sig else 'The interval includes 0, so the null hypothesis is not rejected (P > 0.05).')],
     conclusion=f'The 95% confidence interval for the difference in mean {what} is {lo:.3g} to {hi:.3g} {u}. ' + (f'It does not include 0, so there is a difference in mean {what} between the groups (P < 0.05).' if sig else f'It includes 0, so there is no evidence of a difference in mean {what} (P > 0.05).'),
     lookup=look, values={'sp2': round(sp2, 5), 'se': round(se, 5)}, tolerance=round(max(abs(lo) * 0.01, 0.0005), 4), answerName='Lower endpoint', answer=round(lo, 4))

# ---------------- type 2 · McNemar (supplemental Question 2)
V2 = [('mc-v1', 'Two skin-prep solutions in the same patients', 'Patients having surgery on both hands had one hand prepared with chlorhexidine and the other with povidone-iodine, and each hand was cultured for bacterial growth.', ('Povidone-iodine', 'Chlorhexidine'), ('No growth', 'Growth'), (54, 9, 25, 32), 'bacterial clearance'),
      ('mc-v2', 'Two hearing screens in the same infants', 'Each newborn was screened with an otoacoustic emission test and with an automated auditory brainstem response test, and each result was recorded as pass or refer.', ('Brainstem response test', 'Emission test'), ('Pass', 'Refer'), (71, 14, 19, 16), 'pass rate'),
      ('mc-v3', 'Mood before and after a light-therapy program', 'Adults with seasonal low mood were classified as depressed or not depressed before and again after a six-week light-therapy program.', ('After', 'Before'), ('Not depressed', 'Depressed'), (21, 4, 22, 13), 'proportion depressed'),
      ('mc-v4', 'Two topical creams on paired lesions', 'Subjects with two similar eczema patches had one patch treated with cream A and the other with cream B, and each patch was scored as cleared or not cleared after three weeks.', ('Cream B', 'Cream A'), ('Cleared', 'Not cleared'), (38, 31, 12, 19), 'clearing rate')]
for cid, title, ctx, (col, row), (l1, l2), (a, b, c, d), what in V2:
    E = (b + c) / 2; chi = ((abs(b - E) - .5) ** 2 + (abs(c - E) - .5) ** 2) / E
    over = [(p, v) for p, v in CHI1 if chi > v]; sig = bool(over)
    look = lk(CHI2, 1, '1', over[-1][0] if sig else '0.05', f3(over[-1][1] if sig else 3.841))
    case(id='m3-' + cid, title=f"McNemar's test · {title}", topic='s21mcnemar', module=21, context=ctx, unit='subjects',
     table={'headers': [f'{row} \\ {col}', l1, l2], 'rows': [[l1, a, b], [l2, c, d]]},
     tasks=[f'Based on the data, is there evidence of a difference in {what} between the two conditions?'],
     hypotheses={'null': 'H_0:\\text{no difference}', 'alternative': 'H_A:\\text{a difference}', 'nullWords': f'There is no difference in {what} between the two conditions.', 'alternativeWords': f'The {what} differs between the two conditions.'},
     symbols='\\(O_{12},O_{21}\\) (discordant counts), \\(E\\) (expected discordant count), \\(\\chi^2\\) (McNemar statistic with the Yates correction).',
     steps=[step('State the procedure and the null hypothesis', ['\\chi^2=\\frac{(|O_{12}-E|-\\frac12)^2}{E}+\\frac{(|O_{21}-E|-\\frac12)^2}{E}'], [f'O_{{12}}={b},\\ O_{{21}}={c}'], f"Each subject is classified under both conditions and the outcome is nominal, so the procedure is McNemar's test. Only the {b} + {c} discordant subjects carry information about a difference."),
            step('Expected discordant count', ['E=\\frac{O_{12}+O_{21}}{2}'], [f'E=\\frac{{{b}+{c}}}{{2}}={E:g}'], 'Under the null hypothesis the discordant subjects split evenly between the two cells.'),
            step('Compute chi-square', ['\\chi^2=\\sum\\frac{(|O-E|-\\frac12)^2}{E}'], [f'\\chi^2=\\frac{{(|{b}-{E:g}|-0.5)^2}}{{{E:g}}}+\\frac{{(|{c}-{E:g}|-0.5)^2}}{{{E:g}}}={chi:.3f}'], 'Both discordant cells are the same distance from the expected count, and the half is subtracted before squaring.'),
            step('Read the cutoff', ['\\nu=1'], [f'\\chi^2_{{{p}}}(1)={v:.3f}' for p, v in CHI1], 'The chi-square table row for 1 degree of freedom gives the cutoffs.', look),
            step('Decide', ['\\chi^2>\\chi^2_{\\text{crit}}\\Rightarrow\\text{reject }H_0'], [f'{chi:.3f}{">" if sig else "<"}{(over[-1][1] if sig else 3.841):.3f}'], (f'The statistic passes the {over[-1][0]} cutoff, so P < {over[-1][0]}.' if sig else 'The statistic is below the 0.05 cutoff, so the null hypothesis is not rejected (P > 0.05).'))],
     conclusion=(f'There is a significant difference in {what} between the two conditions (P < {over[-1][0]}).' if sig else f'There is no evidence of a difference in {what} between the two conditions (P > 0.05).'),
     lookup=look, values={'b': b, 'c': c, 'E': E}, tolerance=0.02, answerName='Chi-square', answer=round(chi, 3))

# ---------------- type 3 · paired t (supplemental Question 3)
V3 = [('pt-v1', 'Heart rate variability before and after slow breathing', 'Heart rate variability (RMSSD, ms) was measured in each subject at rest and again after ten minutes of slow paced breathing.', 'ms', ('Rest', 'Slow breathing'), [32, 41, 28, 45, 37, 30, 50, 26, 39], [38, 47, 31, 52, 40, 37, 55, 30, 41], 'heart rate variability'),
      ('pt-v2', 'Grip strength in the dominant and non-dominant hand', 'Grip strength (kg) was measured in the dominant and the non-dominant hand of each subject.', 'kg', ('Non-dominant', 'Dominant'), [31.2, 28.4, 35.0, 26.8, 40.1, 33.3, 29.7, 37.5], [33.0, 29.1, 36.8, 26.5, 42.2, 34.0, 31.6, 38.1], 'grip strength'),
      ('pt-v3', 'Blood glucose before and after a walk', 'Blood glucose (mg/dL) was measured in each subject 60 minutes after a meal on a day without a walk and on a day with a 15-minute walk after the same meal.', 'mg/dL', ('No walk', 'Walk'), [162, 148, 171, 139, 155, 180, 166, 151, 158, 144, 169], [149, 141, 158, 136, 143, 165, 160, 139, 150, 140, 154], 'blood glucose'),
      ('pt-v4', 'Tinnitus loudness before and after sound therapy', 'Tinnitus loudness was rated on a 0 to 100 visual scale, treated as interval data, by each patient before and after eight weeks of sound therapy. Assume the differences are Normally distributed.', 'points', ('Before', 'After'), [62, 55, 71, 48, 66, 59, 73, 51, 68, 57], [60, 57, 66, 49, 61, 60, 70, 47, 69, 52], 'tinnitus loudness')]
for cid, title, ctx, u, (g1, g2), x1, x2, what in V3:
    x1, x2 = np.array(x1, float), np.array(x2, float); d = x2 - x1; n = len(d); db, sd = d.mean(), d.std(ddof=1); se = sd / np.sqrt(n); t = db / se
    close(t, st.ttest_rel(x2, x1).statistic); row = TROW[n - 1]; sig, prange, col = tdecide(t, row)
    look = lk(TT, 1, str(n - 1), col or '0.05', f3(row[TCOLS.index(col or '0.05')]))
    case(id='m3-' + cid, title=f'paired t test · {title}', topic='s20paired', module=20, context=ctx + ' Assume that any quantities of interest are Normally distributed.', unit=u,
     table={'headers': ['Subject', f'{g1} ({u})', f'{g2} ({u})', f'Difference d ({g2.lower()} − {g1.lower()})'], 'rows': [[i + 1, float(x1[i]), float(x2[i]), round(float(d[i]), 2)] for i in range(n)]},
     tasks=[f'Based on the recorded data, is there evidence that {what} differs between the two conditions?'],
     hypotheses={'null': 'H_0:\\mu_d=0', 'alternative': 'H_A:\\mu_d\\ne0', 'nullWords': f'There is no difference in {what} between the two conditions.', 'alternativeWords': f'The {what} differs between the two conditions.'},
     symbols='\\(d_i\\) (difference for subject i), \\(\\bar d\\) (mean difference), \\(s_d\\) (SD of the differences), \\(s_{\\bar d}\\) (standard error of the mean difference).',
     steps=[step('State the procedure and the null hypothesis', ['t=\\frac{\\bar d}{s_{\\bar d}}'], [f'n={n}'], f'The same subjects are measured twice and the data are Normally distributed interval data, so the procedure is the paired t test. The null hypothesis is that {what} does not differ between the conditions.'),
            step('Mean difference', ['\\bar d=\\frac1n\\sum d_i'], [f'\\bar d={db:.4g}'], f'Each difference is {g2.lower()} minus {g1.lower()}.'),
            step('SD and standard error of the differences', ['s_d=\\sqrt{\\frac{\\sum(d_i-\\bar d)^2}{n-1}}', 's_{\\bar d}=\\frac{s_d}{\\sqrt n}'], [f's_d={sd:.4g}', f's_{{\\bar d}}=\\frac{{{sd:.4g}}}{{\\sqrt{{{n}}}}}={se:.4g}'], 'The spread of the differences sets the standard error of their mean.'),
            step('Compute t', ['t=\\frac{\\bar d}{s_{\\bar d}}'], [f't=\\frac{{{db:.4g}}}{{{se:.4g}}}={t:.3f}'], 'The statistic counts how many standard errors the mean difference lies from zero.'),
            step('Read the cutoffs', ['\\nu=n-1'], [f'\\nu={n - 1}'] + [f't_{{{a}}}({n - 1})={f3(v)}' for a, v in zip(TCOLS, row)], f'Row {n - 1} of the two-tailed t table gives the cutoffs across the columns.', look),
            step('Decide', ['|t|>t_{\\text{crit}}\\Rightarrow\\text{reject }H_0'], [f'|t|={abs(t):.3f}'], (f'The statistic passes the {col} cutoff, so the null hypothesis is rejected with {prange}.' if sig else 'The statistic is below the 0.05 cutoff, so the null hypothesis is not rejected (P > 0.05).'))],
     conclusion=(f'There is a difference in {what} between the two conditions ({prange}).' if sig else f'There is no evidence of a difference in {what} between the two conditions (P > 0.05).'),
     lookup=look, values={'dbar': round(db, 5), 'sd': round(sd, 5)}, tolerance=0.02, answerName='t statistic', answer=round(t, 3))

# ---------------- type 4 · Friedman with ties (supplemental Question 4)
V4 = [('fr-v1', 'Nausea under four anti-nausea treatments', 'Six patients receiving chemotherapy rated nausea from 0 (none) to 10 (worst) with no treatment and after each of three anti-nausea treatments, given in separate cycles. Assume no carry-over between cycles.', ['None', 'Ondansetron', 'Ginger', 'Acupressure'],
       [[8, 3, 6, 5], [9, 2, 7, 7], [7, 3, 5, 4], [8, 4, 8, 6], [10, 3, 6, 6], [7, 2, 4, 5]], 'nausea score'),
      ('fr-v2', 'Itch under four skin conditions', 'Six subjects rated itch from 0 to 15 on untreated skin and after each of three creams, applied on separate weeks. Assume no carry-over between weeks.', ['Untreated', 'Cream A', 'Cream B', 'Cream C'],
       [[11, 9, 10, 7], [9, 9, 8, 6], [12, 8, 10, 9], [10, 10, 9, 8], [13, 9, 11, 9], [8, 7, 9, 6]], 'itch score'),
      ('fr-v3', 'Perceived exertion on three bicycle seats', 'Eight cyclists rated perceived exertion from 6 to 20 after the same ride on three different bicycle seats.', ['Seat A', 'Seat B', 'Seat C'],
       [[14, 12, 13], [15, 13, 13], [12, 11, 14], [16, 13, 14], [13, 12, 12], [15, 12, 14], [14, 14, 13], [16, 12, 15]], 'perceived exertion'),
      ('fr-v4', 'Sleep quality under three bedtime routines', 'Ten adults rated sleep quality from 1 (poor) to 10 (excellent) after a week of each of three bedtime routines.', ['Screen use', 'Reading', 'Meditation'],
       [[4, 6, 7], [5, 5, 6], [3, 6, 5], [4, 7, 8], [6, 6, 7], [3, 5, 6], [5, 7, 7], [4, 4, 6], [2, 6, 7], [5, 6, 5]], 'sleep quality')]
for cid, title, ctx, tr, X, what in V4:
    X = np.array(X, float); n, k = X.shape; R = np.array([st.rankdata(r) for r in X]); Rt = R.sum(0)
    chi = 12 / (n * k * (k + 1)) * (Rt ** 2).sum() - 3 * n * (k + 1)
    ties = [int(t) for r in X for t in np.unique(r, return_counts=True)[1] if t > 1]
    tie = sum((t - 1) * t * (t + 1) for t in ties); cf = 1 - tie / (n * k * (k * k - 1)); cc = chi / cf
    close(cc, st.friedmanchisquare(*X.T).statistic)
    ents = FRIED[(k, n)]; over = [(v, p) for v, p in ents if cc > v]; sig = bool(over)
    look = lk(FRT, 1, f'n = {n} under k = {k} treatments', 'Friedman χ²_r with P', ', '.join(f'{v:.2f} (P = {p})' for v, p in ents), extra={'pSource': 'sources/session25.pdf page 11'} if k == 4 else None)
    tiesw = ' + '.join(f'({t}-1)({t})({t}+1)' for t in ties) or '0'
    case(id='m3-' + cid, title=f'Friedman test · {title}', topic='s25friedchi', module=25, context=ctx, unit='score',
     table={'headers': ['Subject'] + tr, 'rows': [[i + 1] + [f'{X[i, j]:g} ({R[i, j]:g})' for j in range(k)] for i in range(n)]},
     tasks=[f'Are there differences in {what} among the {k} conditions? (Ranks within each subject are shown in parentheses.)'],
     hypotheses={'null': 'H_0:\\text{same under all conditions}', 'alternative': 'H_A:\\text{differs among the conditions}', 'nullWords': f'There is no difference in {what} across the {k} conditions.', 'alternativeWords': f'The {what} differs across the {k} conditions.'},
     symbols='\\(R_t\\) (rank sum of condition t), \\(n\\) (subjects), \\(k\\) (conditions), \\(\\tau\\) (size of a tie set within a subject), \\(\\chi^2_r\\) (Friedman statistic).',
     steps=[step('State the procedure and the null hypothesis', ['\\chi_r^2=\\frac{12}{nk(k+1)}\\sum R_t^2-3n(k+1)'], [f'n={n},\\ k={k}'], f'Each subject is measured under all {k} conditions and the rating scale is ordinal, so the procedure is the Friedman test.'),
            step('Rank within each subject', ['\\text{rank }1=\\text{lowest value of that subject}'], [f'\\text{{tie sets within subjects: }}{len(ties)}'], 'Each subject\'s values are ranked against each other, and tied values share the average of their ranks.'),
            step('Rank sums', ['R_t=\\sum_s R_{ts}'], [', '.join(f'R_{j + 1}={Rt[j]:g}' for j in range(k)), f'\\sum R_t^2={(Rt ** 2).sum():g}'], 'The rank sums show which condition tends to rank highest within subjects.'),
            step('Compute the Friedman statistic', ['\\chi_r^2=\\frac{12}{nk(k+1)}\\sum R_t^2-3n(k+1)'], [f'\\chi_r^2=\\frac{{12}}{{{n}\\cdot{k}\\cdot{k + 1}}}({(Rt ** 2).sum():g})-3\\cdot{n}\\cdot{k + 1}={chi:.3f}'], 'The statistic grows as the rank sums spread away from their common expected value.'),
            step('Correct for ties', ['CF=1-\\frac{\\sum\\sum(\\tau-1)\\tau(\\tau+1)}{nk(k^2-1)}', '\\chi^2_{r,\\text{corrected}}=\\frac{\\chi_r^2}{CF}'], [f'\\sum\\sum={tiesw}={tie}', f'CF=1-\\frac{{{tie}}}{{{n}\\cdot{k}\\cdot{k * k - 1}}}={cf:.4f}', f'\\chi^2_{{r,\\text{{corrected}}}}=\\frac{{{chi:.3f}}}{{{cf:.4f}}}={cc:.3f}'], 'Ties within subjects shrink the spread of ranks, so the statistic is divided by the correction factor.'),
            step('Read the cutoff', [f'k={k},\\ n={n}\\Rightarrow\\text{{Friedman table}}'], [f'\\chi^2_{{r}}={v:.2f}\\ (P={p})' for v, p in ents], f'With k = {k} and n = {n} the discrete Friedman table applies.', look),
            step('Decide', ['\\chi_r^2>\\chi^2_{r,\\text{crit}}\\Rightarrow\\text{reject }H_0'], [f'{cc:.3f}{">" if sig else "<"}{(over[-1][0] if sig else ents[0][0]):.2f}'], (f'The corrected statistic is above the entry with P = {over[-1][1]}, so P < {over[-1][1]}.' if sig else f'The corrected statistic is below the entry with P = {ents[0][1]}, so the null hypothesis is not rejected.'))],
     conclusion=(f'There is a difference in {what} across the {k} conditions (P < {over[-1][1]}).' if sig else f'There is no evidence of a difference in {what} across the {k} conditions (P > {ents[0][1]}).'),
     lookup=look, values={'Rt': Rt.tolist(), 'cf': round(cf, 5)}, tolerance=0.05, answerName='Corrected χ²_r', answer=round(cc, 3))

# ---------------- type 5 · Mann-Whitney with ties and the unpaired t test (supplemental Question 5)
V5 = [('mw-v1', 'Seizure-free days with two diets', 'A neurologist compared the number of seizure-free days in a month for children on a ketogenic diet and for a separate group on a modified Atkins diet.', 'days', ('Ketogenic', 'Modified Atkins'),
       [22, 25, 25, 26, 27, 27, 28, 29, 30], [12, 14, 15, 17, 19, 20, 22, 23, 25, 25, 2], 'seizure-free days'),
      ('mw-v2', 'Words recalled after two study methods', 'Students learned a word list either by retrieval practice or by rereading, and the number of words recalled one week later was counted.', 'words', ('Retrieval practice', 'Rereading'),
       [18, 21, 21, 24, 25, 26, 27, 29, 31, 33], [9, 11, 12, 14, 15, 15, 17, 18, 21, 21, 23, 40], 'words recalled'),
      ('mw-v3', 'Time to fall asleep with two sleep aids', 'Time to fall asleep (minutes) was recorded for adults given melatonin and for a separate group given placebo.', 'min', ('Melatonin', 'Placebo'),
       [8, 10, 12, 12, 14, 15, 17, 18, 20, 21, 55], [14, 18, 20, 22, 24, 25, 25, 28, 30, 32, 34, 38, 41], 'time to fall asleep'),
      ('mw-v4', 'Pain-free walking distance with two braces', 'Patients with knee osteoarthritis walked as far as possible without pain wearing either an unloader brace or a sleeve brace (different patients in each group), and the distance in meters was recorded.', 'm', ('Unloader brace', 'Sleeve brace'),
       [410, 455, 480, 480, 510, 530, 560, 590, 620, 900], [300, 320, 350, 360, 380, 410, 420, 440, 450, 470, 480, 495], 'walking distance')]
for cid, title, ctx, u, (g1, g2), a, b, what in V5:
    a, b = list(map(float, a)), list(map(float, b)); nS, nB = len(a), len(b); assert nS < nB and nB > 8; N = nS + nB
    rk = st.rankdata(a + b); T = rk[:nS].sum(); mu = nS * (N + 1) / 2
    ties = [int(t) for t in np.unique(a + b, return_counts=True)[1] if t > 1]; tsum = sum((t - 1) * t * (t + 1) for t in ties)
    sig_T = np.sqrt(nS * nB * (N + 1) / 12 - nS * nB * tsum / (12 * N * (N - 1))); z = (abs(T - mu) - .5) / sig_T
    sigz, prz, colz = tdecide(z, TINF)
    lz = lk(TT, 2, '∞', colz or '0.05', f'{TINF[TCOLS.index(colz or "0.05")]:.4f}')
    tbl = {'headers': [f'{g1} ({u})', f'{g2} ({u})'], 'rows': [[a[i] if i < nS else '', b[i]] for i in range(nB)]}
    H = {'null': 'H_0:\\text{same distribution}', 'alternative': 'H_A:\\text{distributions differ}', 'nullWords': f'There is no difference in {what} between the two groups.', 'alternativeWords': f'The {what} differs between the two groups.'}
    tasks = [f'Do these data support the hypothesis that there is a difference in {what} between the two groups? Use an appropriate nonparametric test and the corresponding parametric test. Discuss any differences in the two conclusions.']
    case(id='m3-' + cid + 'a', title=f'Mann-Whitney test · {title}', topic='s24mwnormal', module=24, context=ctx, unit=u, table=tbl, tasks=tasks, hypotheses=H,
     symbols='\\(T\\) (rank sum of the smaller group), \\(\\mu_T,\\sigma_T\\) (mean and SD of T under the null hypothesis), \\(\\tau\\) (size of a tie set), \\(z_T\\) (standardized rank sum).',
     steps=[step('State the procedure and the null hypothesis', ['T=\\sum(\\text{ranks in the smaller group})'], [f'n_S={nS},\\ n_B={nB},\\ N={N}'], 'Two groups of different subjects are compared without assuming Normality, so the nonparametric procedure is the Mann-Whitney rank-sum test.'),
            step('Rank all values together', ['\\text{tied values share the average rank}'], [f'\\text{{tie sets: }}{", ".join(f"\\tau={t}" for t in ties) or "none"}'], 'All values are ranked from smallest to largest regardless of group.'),
            step('Compute T', ['T=\\sum R_{\\text{smaller group}}'], [f'T={T:g}'], f'The {g1.lower()} group is the smaller group, so T is the sum of its {nS} ranks.'),
            step('Mean and SD of T with the tie correction', ['\\mu_T=\\frac{n_S(n_S+n_B+1)}{2}', '\\sigma_T=\\sqrt{\\frac{n_Sn_B(N+1)}{12}-\\frac{n_Sn_B\\sum(\\tau_i-1)\\tau_i(\\tau_i+1)}{12N(N-1)}}'], [f'\\mu_T=\\frac{{{nS}({N + 1})}}{{2}}={mu:g}', f'\\sum(\\tau_i-1)\\tau_i(\\tau_i+1)={tsum}', f'\\sigma_T={sig_T:.3f}'], f'Because n_B = {nB} is above 8, T is close to Normal with this mean and SD.'),
            step('Compute z_T', ['z_T=\\frac{|T-\\mu_T|-\\frac12}{\\sigma_T}'], [f'z_T=\\frac{{|{T:g}-{mu:g}|-0.5}}{{{sig_T:.3f}}}={z:.3f}'], 'The half is a continuity correction because T is discrete.'),
            step('Read the cutoffs', ['z_{\\text{crit}}=t_\\alpha(\\nu\\to\\infty)'], [f'z_{{{c}}}={v:.4f}' for c, v in zip(TCOLS, TINF)], 'The infinity row of the two-tailed t table gives the Normal cutoffs.', lz),
            step('Decide', ['|z_T|>z_{\\text{crit}}\\Rightarrow\\text{reject }H_0'], [f'|z_T|={abs(z):.3f}'], (f'The statistic passes the {colz} cutoff, so {prz}.' if sigz else 'The statistic is below the 0.05 cutoff, so the null hypothesis is not rejected (P > 0.05).'))],
     conclusion=(f'There is a difference in {what} between the two groups ({prz}) by the Mann-Whitney test.' if sigz else f'There is no evidence of a difference in {what} by the Mann-Whitney test (P > 0.05).'),
     lookup=lz, values={'T': T, 'muT': mu, 'sigmaT': round(sig_T, 4)}, tolerance=0.02, answerName='z_T statistic', answer=round(z, 3))
    df = N - 2; xa, xb = np.mean(a), np.mean(b); va, vb = np.var(a, ddof=1), np.var(b, ddof=1); sp2 = ((nS - 1) * va + (nB - 1) * vb) / df
    t = (xa - xb) / np.sqrt(sp2 * (1 / nS + 1 / nB)); close(t, st.ttest_ind(a, b).statistic); row = TROW[df]; sigt, prt, colt = tdecide(t, row)
    lt = lk(TT, 1, str(df), colt or '0.05', f3(row[TCOLS.index(colt or '0.05')]))
    agree = sigt == sigz
    case(id='m3-' + cid + 'b', title=f'unpaired t test and the comparison · {title}', topic='s20unpaired', module=20, context=ctx, unit=u, table=tbl, tasks=tasks, hypotheses={**H, 'null': 'H_0:\\mu_1=\\mu_2', 'alternative': 'H_A:\\mu_1\\ne\\mu_2'},
     symbols='\\(\\bar x_1,\\bar x_2\\) (group means), \\(s_1^2,s_2^2\\) (group variances), \\(s^2_{\\text{pooled}}\\) (pooled variance), \\(t\\) (unpaired t statistic).',
     steps=[step('State the procedure', ['t=\\frac{\\bar x_1-\\bar x_2}{s_{\\text{pooled}}\\sqrt{\\frac1{n_1}+\\frac1{n_2}}}'], [f'n_1={nS},\\ n_2={nB}'], 'The corresponding parametric procedure for two groups of different subjects is the unpaired t test.'),
            step('Group means and variances', ['\\bar x=\\frac1n\\sum x_i', 's^2=\\frac{\\sum(x_i-\\bar x)^2}{n-1}'], [f'\\bar x_1={xa:.3f},\\ s_1^2={va:.3f}', f'\\bar x_2={xb:.3f},\\ s_2^2={vb:.3f}'], f'Group 1 is {g1.lower()} and group 2 is {g2.lower()}.'),
            step('Pooled variance', ['s^2_{\\text{pooled}}=\\frac{(n_1-1)s_1^2+(n_2-1)s_2^2}{n_1+n_2-2}'], [f's^2_{{\\text{{pooled}}}}={sp2:.3f}', f's_{{\\text{{pooled}}}}={np.sqrt(sp2):.3f}'], 'The pooled variance weights each group variance by its degrees of freedom.'),
            step('Compute t', ['t=\\frac{\\bar x_1-\\bar x_2}{s_{\\text{pooled}}\\sqrt{\\frac1{n_1}+\\frac1{n_2}}}'], [f't=\\frac{{{xa:.3f}-{xb:.3f}}}{{{np.sqrt(sp2):.3f}\\sqrt{{\\frac1{{{nS}}}+\\frac1{{{nB}}}}}}}={t:.3f}'], 'The statistic counts standard errors between the two means.'),
            step('Read the cutoffs', ['\\nu=n_1+n_2-2'], [f'\\nu={df}'] + [f't_{{{c}}}({df})={f3(v)}' for c, v in zip(TCOLS, row)], f'Row {df} of the two-tailed t table gives the cutoffs.', lt),
            step('Decide and compare the two tests', ['|t|>t_{\\text{crit}}\\Rightarrow\\text{reject }H_0'], [f'|t|={abs(t):.3f}'],
                 (f'The t test gives {prt if sigt else "P > 0.05"} and the Mann-Whitney test gives {prz if sigz else "P > 0.05"}. ' + ('The two tests agree. ' if agree else 'The two tests disagree. ') + 'One extreme value in the data makes Normality doubtful, so the Mann-Whitney test, which uses only ranks, is the appropriate test here.'))],
     conclusion=(f'By the unpaired t test, ' + (f'there is a difference in {what} ({prt}).' if sigt else f'there is no evidence of a difference in {what} (P > 0.05).') + ' Because the data are not Normally distributed, the Mann-Whitney conclusion is the one to report.'),
     lookup=lt, values={'x1': round(xa, 4), 'x2': round(xb, 4), 'sp2': round(sp2, 4)}, tolerance=0.02, answerName='t statistic', answer=round(t, 3))

# ---------------- banks
def js_const(path, name):
    code = f"const fs=require('fs'),vm=require('vm');const c={{}};vm.createContext(c);vm.runInContext(fs.readFileSync({json.dumps(str(path))},'utf8').replace(/^const {name}=/m,'this.{name}='),c);console.log(JSON.stringify(c.{name}))"
    return json.loads(subprocess.run(['node', '-e', code], capture_output=True, text=True, check=True).stdout)
B1, B2 = js_const(ROOT / 'module2-data.js', 'BME_MODULE_II'), js_const(ROOT / 'module2-sessions-data.js', 'BME_MODULE_II_EXTRA')
PR, NE = js_const(ROOT / 'module2-practice-data.js', 'BME_MODULE_II_PRACTICE'), js_const(ROOT / 'module2-neuro-data.js', 'BME_MODULE_II_NEURO')
FINAL = json.loads((ROOT / 'm2-final-data.js').read_text().split('=', 1)[1].rstrip().rstrip(';'))
lect = [c for c in B1['cases'] + B2['cases'] if (c.get('module') or 17) <= 26]
prac = [c for c in PR['cases'] if c['module'] <= 26]; neur = [c for c in NE['cases'] if c['module'] <= 26]
qs = [q for q in B1['questions'] + B2['questions'] + NE['questions'] if (q.get('module') or 17) <= 26]

U = [  # id, title, sessions, weight (3 heavy, 2 medium, 1 light), methods, exam types, review pages, what the final asks
 ('ci', 'Confidence intervals', [17], 3, ['twoMeans', 'oneMean', 'twoProportions', 'oneProportion', 'meaning', 'decision'], ['twoMeans'], range(2, 7),
  ['A 95% confidence interval for the difference of two means, then whether it contains 0 (supplemental Question 1).', 'The same idea for one mean, for two proportions and for one proportion.', 'What a 95% confidence interval means about the true population value.']),
 ('slr', 'Simple linear regression and correlation', [18], 2, ['s18line', 's18syx', 's18slope', 's18predict', 's18compare', 's18corr'], [], range(7, 19),
  ['The line of means, the least-squares slope and intercept, and s_y|x.', 'The t test of the slope and confidence intervals for the slope, the line of means and one new observation.', 'Comparing two slopes, and the correlation coefficient with its t test.']),
 ('mlr', 'Multiple and logistic regression', [19], 2, ['s19mlrfit', 's19mlrtest', 's19logistic'], [], range(19, 29),
  ['The F test of the whole model and the t test of each coefficient, read from lm() summary output.', 'Logistic regression for a yes or no outcome: the probability, the logit and the odds, read from glm() output.']),
 ('paired', 'Paired t test', [20], 3, ['s20paired', 's20unpaired', 's20pairedR'], [], range(29, 31),
  ['Two measurements in the same subjects: the differences as a new variable, d-bar, s_d, t and the P range (supplemental Question 3).', 'Why an unpaired t test misses the effect when the same subjects are measured twice.']),
 ('rmanova', 'Repeated measures ANOVA', [20, 21], 2, ['s21rmAnova', 's20rmanova', 's21holm'], [], range(31, 36),
  ['Splitting the variability into between subjects, treatment and residual, then F = MS_treat/MS_res.', 'Holm-corrected paired comparisons to find which treatments differ.']),
 ('mcnemar', "McNemar's test", [21], 3, ['s21mcnemar', 's21diagnostic'], [], range(36, 37),
  ['A yes or no outcome in the same subjects under two conditions: only the discordant cells count (supplemental Question 2).']),
 ('ml', 'Machine learning: clustering and classification', [22, 23], 1, ['s22idea', 's22distance', 's22kmeans', 's22withinss', 's22knn', 's23knn', 's23scaling', 's23confusion', 's23sensspec'], [], range(37, 58),
  ['No machine learning calculations: choosing k-means or K-NN in the select-the-test question.', 'Reading kmeans() and knn() output, and accuracy, error rate, sensitivity and specificity from a confusion matrix.', 'Neural networks are not on the final.']),
 ('mw', 'Mann-Whitney rank-sum test', [24], 3, ['s24normal', 's24mwtable', 's24mwnormal'], [], range(58, 63),
  ['Two groups of different subjects, data not Normal: rank all values, T from the smaller group, the T table for n_B ≤ 8 or z with ties for n_B > 8.', 'The same data with the unpaired t test, and which conclusion to trust (supplemental Question 5).']),
 ('wilcoxon', 'Wilcoxon signed-rank test', [24], 2, ['s24wtable', 's24wnormal'], [], range(63, 68),
  ['Two measurements in the same subjects, data not Normal: rank the absolute differences, restore the signs, W, then the W table for n ≤ 8 or z for n > 8.']),
 ('kw', 'Kruskal-Wallis test', [25], 2, ['s25choose', 's25kw', 's25kwties'], [], range(68, 71),
  ['Three or more groups of different subjects, ordinal or not Normal: rank everyone together, H from the mean ranks, the chi-square table with k − 1 degrees of freedom, the tie correction.']),
 ('friedman', 'Friedman test', [25], 3, ['s25friedtable', 's25friedchi'], [], range(71, 75),
  ['Three or more treatments in the same subjects: rank within each subject, χ²_r from the rank sums, the Friedman table or chi-square, the tie correction (supplemental Question 4).']),
 ('survival', 'Survival analysis and the log-rank test', [26], 3, ['s26design', 's26km', 's26median', 's26ci', 's26logrank', 's26routput'], [], range(75, 82),
  ['A survival table with censored subjects and the Kaplan-Meier product-limit estimate (Homework 4 Problem 3).', 'The median survival time, standard errors and the 95% confidence interval.', 'Comparing two survival curves with the log-rank test, and reading survfit and survdiff output.']),
]
EXAM_TYPE = {'ci': 'twoMeans', 'paired': 's20paired', 'mcnemar': 's21mcnemar', 'friedman': 's25friedchi', 'mw': ('s24mwnormal', 's20unpaired')}
SUPP_FOR = {'ci': ['fs-q1-carp-ci'], 'mcnemar': ['fs-q2-warts-mcnemar'], 'paired': ['fs-q3-csf-paired'], 'friedman': ['fs-q4-pain-friedman'], 'mw': ['fs-q5-mindfulness-mw', 'fs-q5-mindfulness-t']}
QUOTA = {3: (8, 6, 15), 2: (5, 4, 10), 1: (3, 2, 6)}
E = json.loads((ROOT / 'authoring' / 'm3' / 'emphasis.json').read_text())
TXT = {p.stem: json.loads(p.read_text()) for p in (ROOT / 'authoring' / 'm3' / 'units').glob('*.json')}
def spread(pool, k):
    return [c['id'] for c in pool[:: max(1, len(pool) // k)][:k]] if pool else []
units = []
for uid, title, sess, _, meths, _, pages, asks in U:
    w = E[uid]['weight']; nP, nN, nQ = QUOTA[w]
    pp = [c for c in prac if c['topic'] in meths]; nn = [c for c in neur if c['topic'] in meths]
    qq = [q for q in qs if q['topic'] in meths]; random.shuffle(qq)
    et = EXAM_TYPE.get(uid); ex = [c['id'] for c in CASES if et and c['id'].startswith('m3-' + {'ci': 'ci', 'paired': 'pt', 'mcnemar': 'mc', 'friedman': 'fr', 'mw': 'mw'}[uid])]
    lc = [c['id'] for c in lect if c['topic'] in meths][: 2 + w]
    units.append({'id': uid, 'title': title, 'sessions': sess, 'weight': w, 'p': E[uid]['p'], 'level': E[uid]['level'], 'evidence': E[uid]['evidence'], 'methods': meths, 'asks': asks, 'pages': list(pages),
                  'text': TXT.get(uid), 'supplemental': SUPP_FOR.get(uid, []), 'examStyle': ex, 'lecture': lc, 'practice': spread(pp, nP), 'neuro': spread(nn, nN), 'quiz': [q['id'] for q in qq[:nQ]]})
units.append({'id': 'select', 'title': 'Select the test', 'sessions': list(range(17, 27)), 'weight': 3, 'p': 1.0, 'level': 'certain', 'evidence': E['select']['evidence'], 'methods': [], 'pages': [83, 85, 86], 'text': TXT.get('select'),
              'asks': ['About 10 to 15 short descriptions, each matched to one test number from the list. No calculations.', 'Three questions decide the test: how many groups or variables, same or different subjects, and the scale of the data.', 'The list on the exam has 17 entries, and K-NN, k-means, decision tree, logistic regression, power and NNT are also fair game.'],
              'supplemental': [], 'examStyle': [], 'lecture': [], 'practice': [], 'neuro': [], 'quiz': [], 'select': True})

# ---------------- practice finals: select-the-test plus written problems drawn by the emphasis model, shown in lecture order
order = [u['id'] for u in units if not u.get('select')]
pool = {u['id']: u['supplemental'] + u['examStyle'] + u['practice'] for u in units if not u.get('select')}
score = np.array([E[u]['score'] for u in order]); score = score / score.sum()
items = [it['id'] for it in FINAL['items']]
rng = np.random.default_rng(2026); papers = []; used = {u: 0 for u in order}
for i in range(5):
    k = [6, 7, 6, 7, 6][i]
    pick = sorted(rng.choice(len(order), size=k, replace=False, p=score))
    probs = []
    for j in pick:
        u = order[j]
        if pool[u]: probs.append(pool[u][used[u] % len(pool[u])]); used[u] += 1
    papers.append({'id': f'F{i + 1}', 'title': f'Practice final {i + 1}', 'select': random.sample(items, 13), 'cases': probs, 'units': [order[j] for j in pick]})

data = {'revision': 'm3-2', 'model': {u: E[u] for u in E}, 'units': units, 'cases': CASES, 'papers': papers,
        'weights': {'3': 'Most likely on the final', '2': 'Could be on the final', '1': 'Less likely on the final'}}
out = ROOT / 'm3-data.js'
out.write_text('// Built by authoring/build_m3.py. Do not edit by hand.\nconst BME_M3=' + json.dumps(data, ensure_ascii=False) + ';\n')
print('wrote m3-data.js', len(units), 'units', len(CASES), 'exam-style cases', [(u['id'], u['weight'], len(u['examStyle']), len(u['practice']), len(u['neuro']), len(u['quiz'])) for u in units])
print('papers', [(p['id'], len(p['cases'])) for p in papers])
print('answers', [(c['id'], c['answer'], c['conclusion'][-20:]) for c in CASES])
