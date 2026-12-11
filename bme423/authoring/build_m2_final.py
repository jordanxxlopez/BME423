"""Final exam layer for MODULE II (Sessions 17-26): exam facts, select-the-test trainer,
the five supplemental final questions as worked cases, the Session 27 review deck mapped to
the sessions, and two 90-minute practice papers built from the checked case banks.

Run:  python3 bme423/authoring/build_m2_final.py   (writes m2-final-data.js)
Every number in the supplemental cases is recomputed here with NumPy/SciPy and asserted.
"""
import json, re, pathlib, subprocess
import numpy as np, scipy.stats as st
ROOT = pathlib.Path(__file__).resolve().parents[1]
A = ROOT / 'authoring' / 'module2'

def close(a, b, tol=6e-4): assert abs(a - b) <= tol * max(1, abs(b)), (a, b)

# ---------------------------------------------------------------- exam facts (Session 27 pages 82-86)
EXAM = {
 'when': 'Monday, December 14, 8:00 to 9:30 AM', 'where': 'GFS 116', 'length': '90 minutes', 'questions': '6 to 8 questions',
 'covers': 'All material from October 21 through November 30, Confidence Intervals through Survival Analysis (Sessions 17 to 26).',
 'bring': ['Two 8.5 by 11 inch double-sided note sheets, with anything on them.',
           'All the statistical tables, without notes, printed from Brightspace. No tables are handed out during the exam.',
           'A calculator. A phone does not count as a calculator.'],
 'select': 'The exam includes a comprehensive question that gives about 10 to 15 short problem descriptions. Each one gets the number of the right test or approach from the 17-test list printed on Session 27 page 85, like the last question of Homework 4. Only one test number per description is counted, and a test may be used more than once.',
 'r': ['How lm() is written for one or more explanatory variables.',
       'Reading lm() and glm() output, as summary() formats it.',
       'Reading kmeans() and knn() output, as fitted() or similar formats it.',
       'Reading Surv(), survfit() and survdiff() output, as summary() formats it.',
       'pairedSamplesTTest() output is crossed off the review list.'],
 'review': ['Reading from the textbook listed in the syllabus.', 'The lecture slides.', 'The homework assignments.',
            'The other questions at the end of the chapters.', 'The supplemental questions from old homework, on Brightspace (worked below).'],
 'rules': ['State the statistical procedure for any question in which an inference is made.',
           'State the null hypothesis in words about the problem.',
           'Show the generic equations before the numbers, and the main intermediate calculations.',
           'Report the critical value, the degrees of freedom and the level of significance, then the complete conclusion.',
           'When the null hypothesis is rejected, include the P value as a range from the table.',
           'Do not isolate differences among multiple groups unless directed.',
           'Interval data can be taken as Normally distributed with equal variances unless noted.'],
 'rulesSource': 'These answer rules are the Exam 1 cover rules, and the homework solutions in Sessions 17 to 26 grade the same parts.',
}

# ---------------------------------------------------------------- select the test
HW4 = ['Repeated Measures Analysis of Variance', 'Log-Rank Test', 'Mann-Whitney Rank-Sum Test', 'Relative Risk',
 '(One-Way) Analysis of Variance', 'Unpaired t Test', 'χ² Analysis of Contingency / χ² Test', 'Paired t Test',
 'K-Nearest Neighbors', 'Wilcoxon Signed-Rank Test', 'Decision Tree', 'Odds Ratio', 'Simple Linear Regression',
 'Survival Analysis', 'Friedman Test', 'k-Means', 'Multiple Linear Regression', 'Kruskal-Wallis Test',
 'Power/Sample Size', 'Logistic Regression', "McNemar's Test", 'Number Needed to Treat/Harm', 'z Test']
RMA, LR, MW, RR, ANOVA, UT, CHI, PT, KNN, W, DT, OR, SLR, SA, FR, KM, MLR, KW, POW, LOG, MCN, NNT, Z = range(1, 24)
# The final exam uses the 17-test list printed in Session 27 page 85, numbered as there.
OPTIONS = ['Repeated Measures Analysis of Variance', 'Log-Rank Test', 'Mann-Whitney Rank-Sum Test', 'Relative Risk',
 'Analysis of Variance', 'Unpaired t Test', 'χ² Analysis of Contingency / χ² Test', 'Paired t Test', "McNemar's Test",
 'Wilcoxon Signed-Rank Test', 'Odds Ratio', 'Simple Linear Regression', 'Survival Analysis', 'Friedman Test', 'z Test',
 'Multiple Linear Regression', 'Kruskal-Wallis Test',
 'K-Nearest Neighbors', 'k-Means', 'Decision Tree', 'Logistic Regression', 'Power/Sample Size', 'Number Needed to Treat/Harm']
EXAM_LIST = 17  # entries 18-23 are not on the printed exam list but are fair game
TO17 = {RMA: 1, LR: 2, MW: 3, RR: 4, ANOVA: 5, UT: 6, CHI: 7, PT: 8, MCN: 9, W: 10, OR: 11, SLR: 12, SA: 13, FR: 14, Z: 15, MLR: 16, KW: 17, KNN: 18, KM: 19, DT: 20, LOG: 21, POW: 22, NNT: 23}

QUESTIONS_ASKED = ['Are there 2 groups, 3 or more groups, or 2 random variables that may or may not be associated?',
 'If there are groups, are they made of different subjects or the same subjects?',
 'Are the data interval (age, height, blood pressure) and Normally distributed, nominal (died or survived), or ordinal (a pain rating from 1 to 5)?']

def item(i, text, ans, why, scale, design, also=(), source='Practice scenario'):
    return {'id': f'st{i:02d}', 'text': text, 'answer': ans, 'also': list(also), 'why': why, 'scale': scale, 'design': design, 'source': source}

ITEMS = [
 item(1, "Eighteen patients with obstructive sleep apnea are fitted with an oral appliance to prevent apnea. Each patient's apnea and hypopnea index (AHI) is measured with and without the appliance. The results are not Normally distributed. You want to know whether there is a difference in AHI with and without the oral appliance.",
      W, 'Two observations in the same subjects, and the interval data are not Normal, so the rank version of the paired t test applies. The Friedman table does not cover only two observations per subject.', 'Interval, not Normal', 'Two observations in the same subjects', source='Homework 4 Problem 4a'),
 item(2, 'You are studying a group of cancer patients, and you want to know whether a new medication prolongs their survival time as compared to subjects who receive the standard treatment.',
      LR, 'The outcome is time to an event in two groups, so the two survival curves are compared with the log-rank test.', 'Time to event', 'Two groups of different subjects', source='Homework 4 Problem 4b'),
 item(3, 'Two groups of 13 teenagers each are asked to rank how happy they are after they watch TV (first group) or after they play a video game (second group). You want to know whether there is a difference in the perceived happiness of teenagers after watching TV and after playing a video game.',
      MW, 'A ranking is ordinal, and the two groups hold different teenagers, so the Mann-Whitney rank-sum test applies.', 'Ordinal', 'Two groups of different subjects', also=[KW], source='Homework 4 Problem 4c'),
 item(4, 'Migraine patients are divided into three groups and treated preventively for a week with acupuncture (group 1), aspirin (group 2), and indomethacin (group 3). You want to know whether the choice of treatment affects the proportion of patients who develop at least one migraine during the week of the treatment.',
      CHI, 'Each patient either has a migraine or not, which is nominal, and there are three groups of different patients, so a chi-square analysis of the contingency table applies.', 'Nominal', 'Three groups of different subjects', source='Homework 4 Problem 4d'),
 item(5, 'The blood pressure of 8 subjects is measured when they are asleep, when they are meditating, and when they are watching The Simpsons. All the data are found to be Normally distributed. You want to know if there is a difference in blood pressure in the three situations.',
      RMA, 'Three measurements in the same subjects with Normally distributed interval data call for repeated measures analysis of variance.', 'Interval, Normal', 'Three treatments in the same subjects', source='Homework 4 Problem 4e'),
 item(6, 'The stage of pancreatic cancer (I, II, III, IV) was determined in patients treated at a large university hospital during three different decades: 1960-1970, 1980-1990, 2000-2010. You want to know if there is a difference in the stage of pancreatic cancer in these three decades.',
      KW, 'Cancer stage is an ordered category, so the data are ordinal, and the three decades hold different patients, so the Kruskal-Wallis test applies.', 'Ordinal', 'Three groups of different subjects', source='Final review sample question a'),
 item(7, 'You want to know if there is a difference in the clarity of post-surgical care instructions given to native English, Spanish, and Korean speakers following an outpatient surgical procedure to repair a torn meniscus in the knee. Clarity of instruction is assessed using a survey given to 20 patients in each group, in which each patient rates their post-surgical instructions as clear or not clear.',
      CHI, 'Clear or not clear is nominal, and the three language groups hold different patients, so a chi-square analysis of the 3 by 2 contingency table applies.', 'Nominal', 'Three groups of different subjects', source='Final review sample question b'),
 item(8, 'Left index finger length is measured in 25 girls when they are 12 years of age and again in each girl when she is 18 years old. The data are determined not to be Normally distributed. You want to know if there is a difference in Left index finger length between these two ages.',
      W, 'Two measurements in the same girls with interval data that are not Normal call for the Wilcoxon signed-rank test.', 'Interval, not Normal', 'Two observations in the same subjects', source='Final review sample question c'),
 item(9, 'Resting heart rate is measured in 14 athletes before and after a six-week altitude training block. You want to know whether training changes resting heart rate.',
      PT, 'Two measurements in the same athletes with interval data, assumed Normal, call for the paired t test.', 'Interval, Normal', 'Two observations in the same subjects'),
 item(10, 'Serum cholesterol is measured in 30 patients on a new statin and 30 different patients on placebo. You want to know whether the mean cholesterol differs between the two groups.',
      UT, 'Two groups of different patients with interval data, assumed Normal with equal variances, call for the unpaired t test.', 'Interval, Normal', 'Two groups of different subjects'),
 item(11, 'Hemoglobin A1c is measured in patients randomized to four different diets, 12 patients per diet. You want to know whether mean A1c differs among the diets.',
      ANOVA, 'Four groups of different patients with Normal interval data call for one-way analysis of variance.', 'Interval, Normal', 'Four groups of different subjects'),
 item(12, 'Pain is rated from 0 (none) to 10 (worst) by 9 patients after each of three different nerve blocks, given on separate occasions in random order. You want to know whether the nerve blocks differ.',
      FR, 'A 0 to 10 rating is ordinal, and every patient receives all three blocks, so the Friedman test applies.', 'Ordinal', 'Three treatments in the same subjects'),
 item(13, 'In each of 120 patients, a new rapid strep test and a throat culture are both performed, and each result is recorded as positive or negative. You want to know whether the two tests give a positive result at different rates.',
      MCN, 'Each patient gives a positive or negative result on both tests, so the nominal data are paired, and McNemar\'s test compares the discordant pairs.', 'Nominal', 'Two observations in the same subjects'),
 item(14, 'You want to know how well systolic blood pressure can be predicted from a person\'s age.',
      SLR, 'Two interval variables that may be associated, with one used to predict the other, call for simple linear regression.', 'Interval', 'Two variables that may be associated'),
 item(15, 'You want to predict birth weight from the mother\'s age, her weight gain during pregnancy, and the number of cigarettes she smoked per day.',
      MLR, 'One interval outcome predicted from several explanatory variables calls for multiple linear regression.', 'Interval', 'One outcome and several explanatory variables'),
 item(16, 'You want to estimate the probability that a patient develops a surgical-site infection (yes or no) from the length of the operation and the patient\'s body mass index.',
      LOG, 'The outcome is yes or no, and its probability is modeled from explanatory variables, so logistic regression applies.', 'Nominal outcome', 'One outcome and several explanatory variables'),
 item(17, 'Tumor-free time after surgery is followed in 40 patients for up to five years, and some patients move away before the study ends. You want to describe the fraction of patients still tumor-free over time and the median tumor-free time.',
      SA, 'Time to an event with patients lost to follow-up is described by survival analysis, the Kaplan-Meier survival curve and its median.', 'Time to event', 'One group followed over time'),
 item(18, 'In a cohort study, 2,000 smokers and 3,000 nonsmokers are followed for ten years, and each person either develops chronic bronchitis or does not. You want to describe how much more likely smokers are to develop bronchitis.',
      RR, 'A prospective cohort follows exposed and unexposed people forward, so the size of the association is the relative risk.', 'Nominal', 'Two groups followed forward'),
 item(19, 'In a case-control study, 150 patients with a rare cancer and 300 people without it are asked whether they were ever exposed to a solvent at work. You want to describe the strength of the association between solvent exposure and the cancer.',
      OR, 'A case-control study starts from the outcome, so the risk cannot be computed and the association is described by the odds ratio.', 'Nominal', 'Cases and controls'),
 item(20, 'In a clinical trial, 12% of patients on placebo and 8% of patients on a new drug have a stroke within two years. You want to know how many patients must be treated with the drug to prevent one stroke.',
      NNT, 'The question asks for the number treated per stroke prevented, which is the number needed to treat, 1 over the absolute risk reduction.', 'Nominal', 'Two groups of different subjects'),
 item(21, 'Gene expression profiles from 200 tumor samples are grouped into clusters without using any diagnosis labels. You want to find groups of similar tumors.',
      KM, 'Grouping unlabeled samples into clusters is unsupervised learning, which is k-means clustering.', 'Interval features', 'No outcome labels'),
 item(22, 'A new patient\'s blood test values are compared with those of 500 earlier patients whose diagnosis (diabetic or not) is known. You want to classify the new patient from the diagnoses of the most similar earlier patients.',
      KNN, 'Classifying a new case by the majority label of its nearest labeled neighbors is K-nearest neighbors.', 'Interval features', 'Labeled training data'),
 item(23, 'Reaction times are skewed and clearly not Normal. They are recorded in 11 adults given caffeine and 10 different adults given a placebo. You want to know whether reaction time differs between the groups.',
      MW, 'Two groups of different adults with interval data that are not Normal call for the Mann-Whitney rank-sum test.', 'Interval, not Normal', 'Two groups of different subjects'),
 item(24, 'Patient satisfaction (very unsatisfied, unsatisfied, neutral, satisfied, very satisfied) is recorded for patients treated at four different clinics. You want to know whether satisfaction differs among the clinics.',
      KW, 'Satisfaction levels are ordinal, and the four clinics hold different patients, so the Kruskal-Wallis test applies.', 'Ordinal', 'Four groups of different subjects'),
 item(25, 'Before an influenza vaccine campaign and again after it, the same 200 nurses are asked whether they intend to get vaccinated (yes or no). You want to know whether the campaign changed intentions.',
      MCN, 'A yes or no answer from the same nurses before and after a single treatment is paired nominal data, so McNemar\'s test applies.', 'Nominal', 'Before and after in the same subjects'),
 item(26, 'Patients receiving a standard or a new chemotherapy regimen are followed until death or the end of the study, and some are lost to follow-up. You want to know whether the two regimens differ in survival.',
      LR, 'Two survival curves with censored observations are compared with the log-rank test.', 'Time to event', 'Two groups of different subjects'),
 item(27, 'FEV1 is measured in 10 asthma patients at baseline, after an allergen challenge, and after a bronchodilator. The measurements are found not to be Normally distributed. You want to know whether FEV1 differs across the three conditions.',
      FR, 'Three measurements in the same patients with interval data that are not Normal call for the Friedman test.', 'Interval, not Normal', 'Three treatments in the same subjects'),
 item(28, 'Grip strength is measured in 8 patients after each of three rehabilitation programs, given in sequence with washout periods. The data are Normally distributed. You want to know whether grip strength differs among the programs.',
      RMA, 'Three measurements in the same patients with Normal interval data call for repeated measures analysis of variance.', 'Interval, Normal', 'Three treatments in the same subjects'),
 item(29, 'Before running a two-group trial, you want to know how many patients per group are needed to detect a 5 mmHg difference in systolic blood pressure with 80% power.',
      POW, 'The question asks for the number of subjects needed for a given difference and power, which is a power and sample size calculation.', 'Interval', 'Planning a study'),
 item(30, 'The fraction of smokers among 400 men and 350 women in a large survey is compared. You want to know whether the proportion of smokers differs between men and women.',
      Z, 'Two proportions from two groups of different people are compared with the z test, which is the same as the chi-square test of the 2 by 2 table.', 'Nominal', 'Two groups of different subjects', also=[CHI]),
 item(31, 'The number of hospitalizations (none, one, two or more) is tabulated for patients in three insurance plans. You want to know whether the distribution of hospitalizations depends on the insurance plan.',
      CHI, 'Counts of patients in categories across three plans form a contingency table, so the chi-square analysis of contingency applies.', 'Nominal', 'Three groups of different subjects'),
 item(32, 'You want to know whether hours of sleep per night and grade point average are associated in 60 students.',
      SLR, 'Two interval variables that may be associated call for regression and correlation between them.', 'Interval', 'Two variables that may be associated'),
 item(33, 'Each of 20 subjects has the hearing threshold measured in the left ear and in the right ear. The data are Normally distributed. You want to know whether the two ears differ.',
      PT, 'Two measurements in the same subjects with Normal interval data call for the paired t test.', 'Interval, Normal', 'Two observations in the same subjects'),
 item(34, 'You want to build a flowchart of yes or no questions about symptoms that sorts emergency patients into "admit" or "send home".',
      DT, 'A sequence of yes or no splits that classifies patients is a decision tree.', 'Mixed features', 'Labeled training data'),
 item(35, 'Wound size is measured in 15 diabetic patients given one dressing and 15 different patients given another, and the measurements are skewed. You also want a test that does not assume Normality.',
      MW, 'Two groups of different patients and skewed interval data call for the Mann-Whitney rank-sum test.', 'Interval, not Normal', 'Two groups of different subjects'),
 item(36, 'The time from a first seizure until a second seizure is recorded in children given an anticonvulsant and in children given placebo. Several children finish the study without a second seizure. You want to compare the two groups.',
      LR, 'Time to a second seizure with children who never have one during follow-up is censored time-to-event data in two groups, so the log-rank test compares the survival curves.', 'Time to event', 'Two groups of different subjects'),
 item(37, 'Serum potassium is measured in 6 patients after each of four diuretics, given one at a time in random order, and the values are Normally distributed. You want to know whether the diuretics affect potassium differently.',
      RMA, 'Four measurements in the same patients with Normal interval data call for repeated measures analysis of variance.', 'Interval, Normal', 'Four treatments in the same subjects'),
 item(38, 'Infants are classified as breastfed or formula fed, and each infant either develops an ear infection in the first year or does not. You want to know whether feeding type and ear infection are related.',
      CHI, 'Two nominal variables in different infants form a 2 by 2 contingency table, so the chi-square test applies.', 'Nominal', 'Two groups of different subjects', also=[Z]),
 item(39, 'The same 40 radiographs are read by a resident and by an attending radiologist, and each reading is recorded as fracture or no fracture. You want to know whether the two readers call fractures at different rates.',
      MCN, 'Both readers classify the same radiographs, so the nominal results are paired and McNemar\'s test applies.', 'Nominal', 'Two observations on the same subjects'),
 item(40, 'Cortisol levels, which are not Normally distributed, are measured in three different groups of patients: before surgery, one day after surgery, and one week after surgery (different patients at each time). You want to know whether cortisol differs among the three times.',
      KW, 'The three time points hold different patients and the interval data are not Normal, so the Kruskal-Wallis test applies.', 'Interval, not Normal', 'Three groups of different subjects'),
]
ITEMS = [it for it in ITEMS if it['answer'] in TO17]
for it in ITEMS:
    it['answer'] = TO17[it['answer']]; it['also'] = [TO17[a] for a in it['also'] if a in TO17]
    assert 1 <= it['answer'] <= len(OPTIONS)

# ---------------------------------------------------------------- supplemental final questions as worked cases
TT = 'sources/tables/t_table.pdf'
CHI2 = 'sources/tables/Chi_Squared_Table2.pdf'
def lk(path, page, row, col, val, approx=False, df=None): return {'path': path, 'page': page, 'row': row, 'column': col, 'value': val, 'actualDf': df, 'approximation': approx}
def step(title, general, work, words, look=None):
    s = {'title': title, 'general': general, 'work': work, 'words': words}
    if look: s['tableLookup'] = look
    return s
SUPP = []
# Q1 CI for a difference of means
s2 = (1.98**2 + 2.10**2) / 2; se = np.sqrt(2 * s2 / 250); m = 1.972 * se
close(s2, 4.1652); close(se, 0.18254); close(4.10 - m, 3.74, 2e-3); close(4.10 + m, 4.46, 2e-3)
L1 = lk(TT, 1, '200', '0.05', '1.972', True, 498)
SUPP.append({'id': 'fs-q1-carp-ci', 'title': 'Supplemental Question 1 · CARP mammogram reading time, 95% CI', 'topic': 'twoMeans', 'module': 17,
 'context': "Radiologists follow specific reading protocols while assessing digital mammograms. A new reading protocol called 'CARP' (Computer Assisted Reading Protocol) was developed to shorten the time taken to read a case by highlighting computationally-detected abnormal regions. A study was conducted to investigate improvements in reading time using CARP. A radiologist read 250 (n=250) mammograms using the conventional reading protocol and 250 mammograms using CARP. The mean reading time using the conventional reading protocol was 65.32 seconds, with a standard deviation of 1.98 seconds. The mean reading time using the CARP system was 61.22 seconds, with a standard deviation of 2.10 seconds.",
 'unit': 'sec', 'table': {'headers': ['Protocol', 'n', 'Mean (sec)', 'SD (sec)'], 'rows': [['Conventional', 250, 65.32, 1.98], ['CARP', 250, 61.22, 2.10]]},
 'tasks': ['Find the 95% confidence interval of the difference in mean reading time between the conventional reading protocol and CARP.', 'Is this difference statistically significant at a level of significance of 0.05?'],
 'hypotheses': {'null': 'H_0:\\mu_1=\\mu_2', 'alternative': 'H_A:\\mu_1\\ne\\mu_2', 'nullWords': 'There is no difference in the mean reading time between the conventional reading protocol and CARP.', 'alternativeWords': 'The mean reading time differs between the conventional reading protocol and CARP.'},
 'symbols': '\\(\\bar x_1,\\bar x_2\\) (sample mean reading times), \\(s_{\\text{pooled}}^2\\) (pooled variance), \\(s_{(\\bar x_1-\\bar x_2)}\\) (standard error of the difference), \\(t_\\alpha(\\nu)\\) (two-tailed cutoff).',
 'steps': [
  step('State the procedure and the null hypothesis', ['(\\bar x_1-\\bar x_2)-t_\\alpha(\\nu)s_{(\\bar x_1-\\bar x_2)}<\\mu_1-\\mu_2<(\\bar x_1-\\bar x_2)+t_\\alpha(\\nu)s_{(\\bar x_1-\\bar x_2)}'], ['\\alpha=0.05'],
       'The procedure is the 95% confidence interval of the true difference of population means, followed by a check of whether it contains 0. The null hypothesis is that there is no difference in mean reading time between the two protocols.'),
  step('Pool the variances', ['s_{\\text{pooled}}^2=\\frac{(n_1-1)s_1^2+(n_2-1)s_2^2}{n_1+n_2-2}'], ['s_{\\text{pooled}}^2=\\frac{1.98^2+2.10^2}{2}=4.165\\ \\text{sec}^2'],
       'With equal group sizes the pooled variance is the average of the two variances.'),
  step('Standard error of the difference', ['s_{(\\bar x_1-\\bar x_2)}=\\sqrt{\\frac{s_{\\text{pooled}}^2}{n_1}+\\frac{s_{\\text{pooled}}^2}{n_2}}'], ['s_{(\\bar x_1-\\bar x_2)}=\\sqrt{\\frac{4.165}{250}+\\frac{4.165}{250}}=0.1825\\ \\text{sec}'],
       'The standard error measures how much the difference in sample means varies from sample to sample.'),
  step('Read the cutoff', ['\\nu=n_1+n_2-2'], ['\\nu=498', 't_{0.05}(200)=1.972'],
       'The printed t table has no row for 498 degrees of freedom. The solution uses the printed row 200, 1.972, which is slightly larger than the exact cutoff 1.965, so the interval is slightly wider than the true 95% interval.', L1),
  step('Build the interval', ['(\\bar x_1-\\bar x_2)\\pm t_{0.05}(\\nu)\\,s_{(\\bar x_1-\\bar x_2)}'], ['65.32-61.22=4.10', '1.972(0.1825)=0.360', '3.74\\ \\text{sec}<\\mu_1-\\mu_2<4.46\\ \\text{sec}'],
       'The margin is the cutoff times the standard error, added to and subtracted from the observed difference.'),
  step('Decide', ['0\\notin\\text{CI}\\Rightarrow\\text{reject }H_0'], ['0\\notin(3.74,\\ 4.46)'],
       'The interval does not include 0, so the null hypothesis is rejected with P < 0.05.')],
 'conclusion': 'The 95% confidence interval for the difference in population mean reading times is 3.74 sec to 4.46 sec. It does not include 0, so there is a difference in mean reading time between the conventional reading protocol and CARP (P < 0.05).',
 'source': 'Final exam supplemental Question 1', 'lookup': L1, 'values': {'n': 250, 'x1': 65.32, 's1': 1.98, 'x2': 61.22, 's2': 2.10, 'sp2': round(s2, 4), 'se': round(se, 4)},
 'tolerance': 0.005, 'answerName': 'Lower endpoint', 'answer': round(4.10 - m, 3)})
# Q2 McNemar
E = (11 + 28) / 2; c2 = 2 * (abs(11 - E) - .5) ** 2 / E; close(c2, 6.564)
L2 = lk(CHI2, 1, '1', '0.025', '5.024')
SUPP.append({'id': 'fs-q2-warts-mcnemar', 'title': "Supplemental Question 2 · Duct tape versus cryotherapy, McNemar's test", 'topic': 's21mcnemar', 'module': 21,
 'context': 'A study done at a military medical center sought to compare the efficacy of duct tape versus cryotherapy (i.e., freezing) for removing warts. Subjects who had more than one wart were enrolled in the study and had duct tape placed over one wart while liquid nitrogen was applied to a separate wart. Two months after treatment, subjects were assessed for complete resolution of the treated warts.',
 'unit': 'subjects', 'table': {'headers': ['Cryotherapy \\ Duct tape', 'Wart gone', 'Wart remained'], 'rows': [['Wart gone', 47, 11], ['Wart remained', 28, 52]]},
 'tasks': ['Based on the data below, is there evidence that there is a difference in treatment efficacy?'],
 'hypotheses': {'null': 'H_0:\\text{no difference in efficacy}', 'alternative': 'H_A:\\text{the efficacies differ}', 'nullWords': 'There is no difference in treatment efficacy (wart-removal ability) between duct tape and cryotherapy.', 'alternativeWords': 'Duct tape and cryotherapy differ in wart-removal ability.'},
 'symbols': '\\(O_{12},O_{21}\\) (discordant counts), \\(E\\) (expected discordant count), \\(\\chi^2\\) (McNemar statistic).',
 'steps': [
  step('State the procedure and the null hypothesis', ['\\chi^2=\\frac{(|O_{12}-E|-\\frac12)^2}{E}+\\frac{(|O_{21}-E|-\\frac12)^2}{E}'], ['O_{12}=11,\\ O_{21}=28'],
       "Each subject received both treatments, on different warts, and the outcome is nominal, so the procedure is McNemar's test. Only the 11 + 28 subjects whose two warts responded differently carry information about a difference."),
  step('Expected discordant count', ['E=\\frac{O_{12}+O_{21}}{2}'], ['E=\\frac{11+28}{2}=19.5'],
       'Under the null hypothesis the discordant subjects split evenly between the two cells.'),
  step('Compute chi-square with the Yates correction', ['\\chi^2=\\sum\\frac{(|O-E|-\\frac12)^2}{E}'], ['\\chi^2=\\frac{(|11-19.5|-0.5)^2}{19.5}+\\frac{(|28-19.5|-0.5)^2}{19.5}', '\\chi^2=3.2821+3.2821=6.564'],
       'Both discordant cells are 8.5 away from the expected count, and the half is subtracted before squaring.'),
  step('Read the cutoff', ['\\nu=1'], ['\\chi^2_{0.05}(1)=3.841', '\\chi^2_{0.025}(1)=5.024', '\\chi^2_{0.01}(1)=6.635'],
       'In the chi-square table with 1 degree of freedom, 6.564 is above 5.024 and below 6.635.', L2),
  step('Decide', ['\\chi^2>\\chi^2_{\\text{crit}}\\Rightarrow\\text{reject }H_0'], ['6.564>5.024'], 'The statistic passes the 0.025 cutoff but not the 0.01 cutoff, so 0.01 < P < 0.025.')],
 'conclusion': 'There is a significant difference in wart-removal rates between duct tape and cryotherapy (P < 0.025).',
 'source': 'Final exam supplemental Question 2', 'lookup': L2, 'values': {'O12': 11, 'O21': 28, 'E': 19.5}, 'tolerance': 0.033, 'answerName': 'Chi-square', 'answer': round(c2, 3)})
# Q3 paired t
aw = np.array([.20, .41, .32, .18, .25, .36, .20, .46, .25, .57]); sl = np.array([.44, .47, .54, .27, .59, .53, .56, .59, .49, .74]); d = sl - aw
dbar, sd = d.mean(), d.std(ddof=1); t3 = dbar / (sd / np.sqrt(10)); close(t3, 6.491)
L3 = lk(TT, 1, '9', '0.001', '4.781')
SUPP.append({'id': 'fs-q3-csf-paired', 'title': 'Supplemental Question 3 · CSF flow awake and asleep, paired t test', 'topic': 's20paired', 'module': 20,
 'context': 'Researchers interested in the cleansing or "housekeeping" effects of sleep on the brain did a study to evaluate the volumetric flow rate of cerebrospinal fluid (CSF) through the ventricles of the brain while subjects were awake and while they were asleep using functional magnetic resonance imaging (fMRI). Each subject was evaluated for 15 minutes while awake (measurement 1) and again for 15 minutes while they were asleep (measurement 2). Assume that any quantities of interest are Normally distributed.',
 'unit': 'mL/min', 'table': {'headers': ['Subject', 'Awake (mL/min)', 'Asleep (mL/min)', 'Difference d (asleep − awake)'], 'rows': [[i + 1, float(aw[i]), float(sl[i]), round(float(d[i]), 2)] for i in range(10)]},
 'tasks': ['Based on the recorded data, is there evidence that the volumetric flow rate of CSF is different in these two states?'],
 'hypotheses': {'null': 'H_0:\\mu_d=0', 'alternative': 'H_A:\\mu_d\\ne0', 'nullWords': 'There is no difference in the volumetric flow rate of CSF between the sleeping and waking states.', 'alternativeWords': 'The volumetric flow rate of CSF differs between the sleeping and waking states.'},
 'symbols': '\\(d_i\\) (asleep minus awake for subject i), \\(\\bar d\\) (mean difference), \\(s_d\\) (SD of the differences), \\(s_{\\bar d}\\) (standard error of the mean difference).',
 'steps': [
  step('State the procedure and the null hypothesis', ['t=\\frac{\\bar d}{s_{\\bar d}}'], ['n=10'], 'The same subjects are measured twice and the data are Normally distributed interval data, so the procedure is the paired t test. The null hypothesis is that the CSF flow rate does not differ between sleep and waking.'),
  step('Mean difference', ['\\bar d=\\frac1n\\sum d_i'], ['\\bar d=\\frac{0.24+0.06+\\cdots+0.17}{10}=0.2020'], 'Each difference is asleep minus awake.'),
  step('SD and standard error of the differences', ['s_d=\\sqrt{\\frac{\\sum(d_i-\\bar d)^2}{n-1}}', 's_{\\bar d}=\\frac{s_d}{\\sqrt n}'], ['s_d=0.09841', 's_{\\bar d}=\\frac{0.09841}{\\sqrt{10}}=0.03112'], 'The spread of the differences sets the standard error of their mean.'),
  step('Compute t', ['t=\\frac{\\bar d}{s_{\\bar d}}'], ['t=\\frac{0.2020}{0.03112}=6.491'], 'The mean difference is about six and a half standard errors from zero.'),
  step('Read the cutoffs', ['\\nu=n-1'], ['\\nu=9', 't_{0.05}(9)=2.262', 't_{0.001}(9)=4.781'], 'The two-tailed t table row 9 gives 2.262 at 0.05 and 4.781 at 0.001.', L3),
  step('Decide', ['|t|>t_{\\text{crit}}\\Rightarrow\\text{reject }H_0'], ['6.491>4.781'], 'The statistic passes even the 0.001 cutoff, so P < 0.001.')],
 'conclusion': 'There is a difference in the volumetric flow rate of CSF between the sleeping and waking states (P < 0.001).',
 'source': 'Final exam supplemental Question 3', 'lookup': L3, 'values': {'dbar': round(dbar, 4), 'sd': round(sd, 5)}, 'tolerance': 0.033, 'answerName': 't statistic', 'answer': round(t3, 3)})
# Q4 Friedman with ties
X = np.array([[12, 10, 7, 8], [13, 11, 7, 6], [15, 10, 10, 7], [13, 13, 9, 8], [12, 8, 8, 8], [12, 11, 5, 7]])
R = np.array([st.rankdata(r) for r in X]); Rt = R.sum(0); n, k = X.shape
chi_r = 12 / (n * k * (k + 1)) * (Rt ** 2).sum() - 3 * n * (k + 1)
tie = sum((t - 1) * t * (t + 1) for r in X for t in np.unique(r, return_counts=True)[1]); cf = 1 - tie / (n * k * (k * k - 1))
close(chi_r, 13.25); assert tie == 36; close(cf, 0.9); close(chi_r / cf, 14.722); close(st.friedmanchisquare(*X.T).statistic, chi_r / cf)
L4 = {'path': 'sources/session25.pdf', 'page': 11, 'row': 'n = 6 under k = 4 treatments', 'column': 'Friedman χ²_r with P', 'value': '7.60 (P = .043), 10.20 (P = .010)', 'actualDf': None, 'approximation': False}
SUPP.append({'id': 'fs-q4-pain-friedman', 'title': 'Supplemental Question 4 · Pain under four conditions, Friedman test with ties', 'topic': 's25friedchi', 'module': 25,
 'context': 'Six subjects who have chronic pain participated in a study to evaluate three treatment approaches for pain management. Each subject received each of the following three treatments: aspirin every 4 hours for one week; the antidepressant Prozac daily for one week; acupuncture treatments daily for one week. The subjects were asked to assess the degree of their pain before treatment (control) and after each of the three treatments using a scale of 0 to 15 (0: no pain, 15: most severe pain). You can assume there were no carry-over effects between treatment conditions.',
 'unit': 'pain score', 'table': {'headers': ['Subject', 'Control', 'Aspirin', 'Prozac', 'Acupuncture'], 'rows': [[i + 1] + [f'{X[i, j]} ({R[i, j]:g})' for j in range(4)] for i in range(6)]},
 'tasks': ['Are there differences in pain score between control, aspirin, Prozac and acupuncture? (Ranks within each subject are shown in parentheses.)'],
 'hypotheses': {'null': 'H_0:\\text{same pain under all four conditions}', 'alternative': 'H_A:\\text{pain differs among the conditions}', 'nullWords': 'There is no difference in pain scores across the four treatment conditions.', 'alternativeWords': 'Pain scores differ across the four treatment conditions.'},
 'symbols': '\\(R_t\\) (rank sum of treatment t), \\(n\\) (subjects), \\(k\\) (treatments), \\(\\tau_{ij}\\) (size of tie set i within subject j), \\(\\chi^2_r\\) (Friedman statistic).',
 'steps': [
  step('State the procedure and the null hypothesis', ['\\chi_r^2=\\frac{12}{nk(k+1)}\\sum R_t^2-3n(k+1)'], ['n=6,\\ k=4'], 'Each subject is measured under all four conditions and the 0 to 15 pain scale is ordinal, so the procedure is the Friedman test. The null hypothesis is that pain scores do not differ across the four conditions.'),
  step('Rank within each subject', ['\\text{rank }1=\\text{lowest score of that subject}'], ['\\text{subject 3: }10,10\\to2.5,2.5', '\\text{subject 4: }13,13\\to3.5,3.5', '\\text{subject 5: }8,8,8\\to2,2,2'], 'Each subject\'s four scores are ranked against each other, and tied scores share the average of their ranks.'),
  step('Rank sums', ['R_t=\\sum_s R_{ts}'], ['R_1=23.5,\\ R_2=17,\\ R_3=10.5,\\ R_4=9', '\\sum R_t^2=552.25+289+110.25+81=1032.5'], 'Control has the highest rank sum because pain is highest before treatment.'),
  step('Compute the Friedman statistic', ['\\chi_r^2=\\frac{12}{nk(k+1)}\\sum R_t^2-3n(k+1)'], ['\\chi_r^2=\\frac{12}{6\\cdot4\\cdot5}(1032.5)-3\\cdot6\\cdot5=13.25'], 'The statistic grows as the rank sums spread away from their common expected value.'),
  step('Correct for ties', ['CF=1-\\frac{\\sum_j\\sum_i(\\tau_{ij}-1)\\tau_{ij}(\\tau_{ij}+1)}{nk(k^2-1)}', '\\chi^2_{r,\\text{corrected}}=\\frac{\\chi_r^2}{CF}'], ['\\sum\\sum=2(1\\cdot2\\cdot3)+2\\cdot3\\cdot4=36', 'CF=1-\\frac{36}{6\\cdot4\\cdot15}=0.900', '\\chi^2_{r,\\text{corrected}}=\\frac{13.25}{0.900}=14.722'], 'Two ties of two values and one tie of three values occur within subjects, so the statistic is divided by the correction factor.'),
  step('Read the cutoff', ['k=4,\\ n\\le8\\Rightarrow\\text{Friedman table}'], ['\\chi^2_{r,0.043}=7.60', '\\chi^2_{r,0.010}=10.20'], 'With k = 4 and n = 6 the discrete Friedman table applies. Row n = 6 under k = 4 prints 7.60 with P = .043 and 10.20 with P = .010.', L4),
  step('Decide', ['\\chi_r^2>\\chi^2_{r,\\text{crit}}\\Rightarrow\\text{reject }H_0'], ['14.722>10.20'], 'The corrected statistic is above the 0.010 entry, so P < 0.010.')],
 'conclusion': 'There is a difference in pain scores across the four treatment conditions (P < 0.010).',
 'source': 'Final exam supplemental Question 4', 'lookup': L4, 'values': {'Rt': Rt.tolist(), 'chi_r': 13.25, 'cf': 0.9}, 'tolerance': 0.074, 'answerName': 'Corrected χ²_r', 'answer': round(chi_r / cf, 3)})
# Q5 Mann-Whitney and unpaired t
a = [27, 27, 27, 27, 62, 63, 67, 74, 77, 82, 84, 92, 98]; b = [12, 13, 14, 15, 19, 22, 23, 24, 26, 27, 32, 33, 34, 35, 115]
rk = st.rankdata(a + b); T = rk[:13].sum(); mu = 13 * 29 / 2
sig = np.sqrt(13 * 15 * 29 / 12 - 13 * 15 * 120 / (12 * 28 * 27)); z5 = (abs(T - mu) - .5) / sig
assert T == 255; close(mu, 188.5); close(sig, 21.649); close(z5, 3.0487)
L5 = lk(TT, 2, '∞', '0.005', '2.807')
Q5CTX = 'A neuroscientist was interested in the effect of mindfulness training on the amount of time a subject could maintain uninterrupted focus on a relatively simple task. Two groups were compared: one group of 13 subjects was given mindfulness training for one hour per day for seven days, while the other group of 15 subjects listened to classical music for one hour per day for seven days. Subjects were asked to perform several simple tasks and were evaluated based on how long they were able to do each one before losing focus; the total amount of "focused time" across the multiple tasks is given in the table below (in minutes).'
Q5TAB = {'headers': ['Mindfulness Training (min)', 'Classical Music (min)'], 'rows': [[a[i] if i < 13 else '', b[i]] for i in range(15)]}
Q5H = {'null': 'H_0:\\text{same distribution of focused time}', 'alternative': 'H_A:\\text{the distributions differ}', 'nullWords': 'There is no difference in the amount of focused time between people who did mindfulness training and those who listened to classical music.', 'alternativeWords': 'The amount of focused time differs between the two groups.'}
Q5TASK = ['Do these data support the hypothesis that there is a difference in the amount of time subjects are able to focus between people given mindfulness training and people who listened to classical music? Use an appropriate nonparametric test and the corresponding parametric test. Discuss any differences in the two conclusions.']
SUPP.append({'id': 'fs-q5-mindfulness-mw', 'title': 'Supplemental Question 5a · Focused time, Mann-Whitney test with ties', 'topic': 's24mwnormal', 'module': 24,
 'context': Q5CTX, 'unit': 'min', 'table': Q5TAB, 'tasks': Q5TASK, 'hypotheses': Q5H,
 'symbols': '\\(T\\) (rank sum of the smaller group), \\(\\mu_T,\\sigma_T\\) (mean and SD of T under the null hypothesis), \\(\\tau\\) (size of a tie set), \\(z_T\\) (standardized rank sum).',
 'steps': [
  step('State the procedure and the null hypothesis', ['T=\\sum(\\text{ranks in the smaller group})'], ['n_S=13,\\ n_B=15,\\ N=28'], 'Two groups of different subjects are compared without assuming Normality, so the nonparametric procedure is the Mann-Whitney rank-sum test.'),
  step('Rank all 28 values together', ['\\text{tied values share the average rank}'], ['27,27,27,27,27\\to\\text{ranks }10\\text{ to }14\\to12', '\\tau_1=5'], 'Four mindfulness values and one classical-music value equal 27, so the five tied values each get rank 12.'),
  step('Compute T', ['T=\\sum R_{\\text{mindfulness}}'], ['T=255'], 'The mindfulness group is the smaller group, so T is the sum of its 13 ranks.'),
  step('Mean and SD of T with the tie correction', ['\\mu_T=\\frac{n_S(n_S+n_B+1)}{2}', '\\sigma_T=\\sqrt{\\frac{n_Sn_B(N+1)}{12}-\\frac{n_Sn_B\\sum(\\tau_i-1)\\tau_i(\\tau_i+1)}{12N(N-1)}}'], ['\\mu_T=\\frac{13(29)}{2}=188.5', '\\sum(\\tau_i-1)\\tau_i(\\tau_i+1)=4\\cdot5\\cdot6=120', '\\sigma_T=\\sqrt{471.25-2.579}=21.649'], 'Because n_B = 15 is above 8, T is close to Normal with this mean and SD.'),
  step('Compute z_T', ['z_T=\\frac{|T-\\mu_T|-\\frac12}{\\sigma_T}'], ['z_T=\\frac{|255-188.5|-0.5}{21.649}=3.049'], 'The half is a continuity correction because T is discrete.'),
  step('Read the cutoffs', ['z_{\\text{crit}}=t_\\alpha(\\nu\\to\\infty)'], ['z_{0.05}=1.960', 'z_{0.005}=2.807'], 'The infinity row of the two-tailed t table gives the Normal cutoffs.', L5),
  step('Decide', ['|z_T|>z_{\\text{crit}}\\Rightarrow\\text{reject }H_0'], ['3.049>2.807'], 'The statistic passes the 0.005 cutoff, so P < 0.005.')],
 'conclusion': 'There is a difference in the amount of focused time between people who did mindfulness training and those who listened to classical music (P < 0.005), by the Mann-Whitney test.',
 'source': 'Final exam supplemental Question 5', 'lookup': L5, 'values': {'T': 255, 'muT': 188.5, 'sigmaT': round(sig, 3)}, 'tolerance': 0.016, 'answerName': 'z_T statistic', 'answer': round(z5, 3)})
xa, xb = np.mean(a), np.mean(b); va, vb = np.var(a, ddof=1), np.var(b, ddof=1); sp2 = (12 * va + 14 * vb) / 26; t5 = (xa - xb) / np.sqrt(sp2 * (1 / 13 + 1 / 15))
close(t5, 3.348); close(st.ttest_ind(a, b).statistic, t5)
L6 = lk(TT, 1, '26', '0.005', '3.067')
SUPP.append({'id': 'fs-q5-mindfulness-t', 'title': 'Supplemental Question 5b · Focused time, unpaired t test and the comparison', 'topic': 's20unpaired', 'module': 20,
 'context': Q5CTX, 'unit': 'min', 'table': Q5TAB, 'tasks': Q5TASK, 'hypotheses': {**Q5H, 'null': 'H_0:\\mu_1=\\mu_2', 'alternative': 'H_A:\\mu_1\\ne\\mu_2'},
 'symbols': '\\(\\bar x_1,\\bar x_2\\) (group means), \\(s_1^2,s_2^2\\) (group variances), \\(s^2_{\\text{pooled}}\\) (pooled variance), \\(t\\) (unpaired t statistic).',
 'steps': [
  step('State the procedure', ['t=\\frac{\\bar x_1-\\bar x_2}{s_{\\text{pooled}}\\sqrt{\\frac1{n_1}+\\frac1{n_2}}}'], ['n_1=13,\\ n_2=15'], 'The corresponding parametric procedure for two groups of different subjects is the unpaired t test.'),
  step('Group means and variances', ['\\bar x=\\frac1n\\sum x_i', 's^2=\\frac{\\sum(x_i-\\bar x)^2}{n-1}'], ['\\bar x_1=62.077,\\ s_1^2=697.910', '\\bar x_2=29.600,\\ s_2^2=618.971'], 'Group 1 is mindfulness training and group 2 is classical music.'),
  step('Pooled variance', ['s^2_{\\text{pooled}}=\\frac{(n_1-1)s_1^2+(n_2-1)s_2^2}{n_1+n_2-2}'], ['s^2_{\\text{pooled}}=\\frac{12(697.910)+14(618.971)}{26}=655.405', 's_{\\text{pooled}}=25.601'], 'The pooled variance weights each group variance by its degrees of freedom.'),
  step('Compute t', ['t=\\frac{\\bar x_1-\\bar x_2}{s_{\\text{pooled}}\\sqrt{\\frac1{n_1}+\\frac1{n_2}}}'], ['t=\\frac{62.077-29.600}{25.601\\sqrt{\\frac1{13}+\\frac1{15}}}=3.348'], 'The difference in means is about 3.3 standard errors.'),
  step('Read the cutoffs', ['\\nu=n_1+n_2-2'], ['\\nu=26', 't_{0.05}(26)=2.056', 't_{0.005}(26)=3.067'], 'Row 26 of the two-tailed t table gives 2.056 at 0.05 and 3.067 at 0.005.', L6),
  step('Decide and compare the two tests', ['|t|>t_{\\text{crit}}\\Rightarrow\\text{reject }H_0'], ['3.348>3.067'], 'Both tests reject the null hypothesis at similar P values. The mindfulness data have two peaks and the classical-music data have one extreme value (115 min), and formal Normality tests reject Normality for both groups, so the Mann-Whitney test is the appropriate one here.')],
 'conclusion': 'There is a difference in the amount of focused time between the two groups (P < 0.005) by the unpaired t test as well. Both tests reject at similar P values, and because the data are not Normally distributed, the Mann-Whitney test is the appropriate test.',
 'source': 'Final exam supplemental Question 5', 'lookup': L6, 'values': {'x1': round(xa, 3), 'x2': round(xb, 3), 'sp2': round(sp2, 3)}, 'tolerance': 0.017, 'answerName': 't statistic', 'answer': round(t5, 3)})
SUPP_NOTES = ['Question 1 uses the printed row 200 (1.972) because the t table has no row for 498 degrees of freedom. The exact cutoff is 1.965, so the interval is slightly wider than a true 95% interval.',
              'Question 5 prints the tie-corrected σ_T with 12N(N+1) in the tie term, the same slip as Session 24 pages 15 and 16. With the correct 12N(N−1), σ_T = 21.649 and z_T = 3.049 rather than 21.653 and 3.048. The decision is the same.',
              'Question 4 reads the k = 4 Friedman values from the copy of Table 10-14 printed in Session 25, because the class PDF is cropped on the right.']

# ---------------------------------------------------------------- Session 27 review deck, section of each page
txt = subprocess.run(['swift', '-e', 'import PDFKit; let d=PDFDocument(url:URL(fileURLWithPath:"%s"))!; for i in 0..<d.pageCount { print("@@PAGE \\(i+1)"); print(d.page(at:i)!.string ?? "") }' % (ROOT / 'sources' / 'session27.pdf')], capture_output=True, text=True).stdout
pages = re.split(r'@@PAGE \d+\n', txt)[1:]
SECTIONS = [('I', 'Confidence intervals', [17]), ('II', 'Regression and correlation', [18, 19]), ('III', 'Paired t test', [20]), ('IV', 'Repeated measures ANOVA', [20, 21]),
            ('V', "McNemar's test", [21]), ('VI', 'Machine learning: clustering, classification, neural networks', [22, 23]), ('VII', 'Mann-Whitney rank-sum test', [24]),
            ('VIII', 'Wilcoxon signed-rank test', [24]), ('IX', 'Kruskal-Wallis test', [25]), ('X', 'Friedman test', [25]), ('XI', 'Survival analysis and the log-rank test', [26]),
            ('XII', 'R code and outputs', [19, 22, 23, 26])]
SEC = {s[0]: s for s in SECTIONS}
deck, cur = [], None
for p, t in enumerate(pages, 1):
    m = re.match(r'\s*(X{0,1}I{0,3}V?I{0,3}X?I{0,3})\.\s', t)
    if m and m.group(1) in SEC: cur = m.group(1)
    if p <= 1: sec = None
    elif p >= 83: sec = 'END'
    else: sec = cur
    sec = {29: 'III', 30: 'III', 38: 'VI', 65: 'VIII'}.get(p, sec)
    deck.append({'page': p, 'section': sec})
assert len(deck) == 86, len(deck)
DECK = {'count': 86, 'pdf': 'sources/session27.pdf', 'pptx': 'sources/session27.pptx', 'sections': [{'id': s[0], 'title': s[1], 'sessions': s[2]} for s in SECTIONS], 'pages': deck}

# ---------------------------------------------------------------- practice papers from checked banks
def bank(n):
    out = []
    for f in [A / 'practice' / f'session{n}.json']: out += json.load(open(f))['cases']
    return out
def pick(n, topic, idx):
    cs = [c for c in bank(n) if c['topic'] == topic] or [c for c in json.load(open(A / f'session{n}.json'))['cases'] if c['topic'] == topic]
    return cs[idx % len(cs)]['id']
M17 = 'twoProportions'
PAPERS = []
for idx, (name, plan) in enumerate([('A', [(17, 'twoMeans'), (18, 's18slope'), (20, 's20paired'), (21, 's21mcnemar'), (25, 's25kw'), (26, 's26logrank')]),
                                    ('B', [(17, 'oneProportion'), (18, 's18corr'), (21, 's21rmAnova'), (24, 's24mwnormal'), (25, 's25friedtable'), (26, 's26km')])]):
    ids = []
    for n, topic in plan:
        try: ids.append(pick(n, topic, idx))
        except (FileNotFoundError, StopIteration, IndexError): pass
    sel = [it['id'] for it in ITEMS][idx::2][:13]
    PAPERS.append({'id': name, 'title': f'Final practice paper {name}', 'select': sel, 'cases': ids})

payload = {'examList': EXAM_LIST, 'revision': 'final-1', 'exam': EXAM, 'options': OPTIONS, 'asked': QUESTIONS_ASKED, 'items': ITEMS, 'supplemental': SUPP, 'supplementalNotes': SUPP_NOTES, 'deck': DECK, 'papers': PAPERS}
out = ROOT / 'm2-final-data.js'
out.write_text('// Built by authoring/build_m2_final.py. Do not edit by hand.\nconst BME_M2_FINAL=' + json.dumps(payload, ensure_ascii=False) + ';\n')
print('wrote', out.name, {'items': len(ITEMS), 'supplemental': len(SUPP), 'deck': len(deck), 'papers': [(p['id'], len(p['select']), p['cases']) for p in PAPERS]})
print('deck sections', [(d['page'], d['section']) for d in deck if d['section'] not in (None,)][:3], {s: sum(1 for d in deck if d['section'] == s) for s in [None, 'END'] + list(SEC)})
