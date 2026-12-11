# Module III · final-exam pages (Study this first, Notes by topic, What to know by the end, What you can be asked)

One file per unit: `authoring/m3/final4/{id}.json`, ids `ci slr mlr paired rmanova mcnemar ml mw wilcoxon kw friedman survival select`.
Goal: someone who studies nothing else is ready for the final, including when a question changes slightly from the standard version. So every unit teaches the standard problem AND the variations the final can use, each with its own solving steps and a worked example.

## Fields
```json
{
  "id": "paired",
  "variations": [
    {"name": "Short noun phrase, e.g. 'Differences taken in the other order'",
     "changes": {"text": "What is different in the question and why it matters.", "math": []},
     "solve": [{"title": "Step title", "general": ["general equation"], "work": [], "words": "What this step does, in teaching sentences."}],
     "example": {"question": "A complete exam-style question in the professor's wording: setup sentences with design and units, the data (inline or as a small table in text), then the direct question.",
                 "steps": [{"title": "...", "general": ["..."], "work": ["equation with the numbers", "..."], "words": "..."}],
                 "answer": "One or two sentences with the result and conclusion.",
                 "verify": [{"expr": "python expression using only numbers, math.* and abs/round/sum/min/max", "equals": 6.491, "tol": 0.001}]}}
  ],
  "objectives": [
    {"objective": "Explain / Compute / Decide / Read ... (one line, what must be doable by the end)",
     "questions": [{"q": "A question in the professor's style", "a": [{"text": "answer first, then This is because ...", "math": []}]}],
     "why": "One or two sentences on why this is a study priority for the final (tie to the evidence: supplemental question, homework, review time, or that it is a common variation)."}
  ],
  "ask": [
    {"kind": "concept | variation | calculation | read-output | choose",
     "q": "The question in the professor's style",
     "a": [{"text": "...", "math": []}],
     "steps": [ optional, same shape as solve steps, for calculation questions ]}
  ]
}
```
Counts by emphasis (Module III prediction): heavy units (ci, slr, paired, mw, friedman): 6 to 8 variations, 4 to 5 objectives, 10 to 12 ask items. Medium (mlr, mcnemar, wilcoxon, kw, survival): 4 to 6 variations, 3 to 4 objectives, 7 to 9 ask items. Light (rmanova, ml): 3 to 4 variations, 3 objectives, 5 to 6 ask items. select: 6 to 8 "variations" (tricky design/data combinations), 3 objectives, 12 to 15 ask items of kind "choose" (a description, answered with the test and why).

## Variations to cover (non-exhaustive; include every one the course material supports)
- ci: unequal group sizes in the pooled variance; 99% or 90% instead of 95%; df not printed (row 200 or infinity); one mean against a reference value; two proportions with the pooled SE the course uses; one proportion; deciding significance from the interval only; interval for the difference in the other direction.
- slr: predicting the mean at x vs one new observation; testing the intercept; CI for slope from lm() output; correlation r and its t test; comparing two slopes; x far from the mean widening intervals; reading b, s_b, t, P from R output.
- mlr: F from R²; a coefficient not significant and the model refit; predicting from the fitted equation; logistic probability at a given x; odds and the odds ratio e^b; reading glm() output.
- paired: differences taken in the other order; P range across columns; small n; matching the R paired t output; when the same data are wrongly analyzed unpaired.
- rmanova: m = 2 gives F = t² of the paired test; finding a missing SS by subtraction; df for each source; Holm comparisons with 3 treatments; when not to isolate differences.
- mcnemar: table oriented the other way (which cells are discordant); small discordant counts; two diagnostic tests on the same subjects; before/after yes/no.
- ml: choosing k from tot.withinss; K-NN with a tie in the vote or a different K; scaling changing the nearest neighbor; sensitivity and specificity from a confusion matrix laid out the other way; accuracy vs error rate.
- mw: n_B ≤ 8 (T table) vs n_B > 8 (Normal); ties; which group is the smaller one; equal group sizes; T falls on a table boundary; also running the unpaired t test and discussing.
- wilcoxon: zero differences dropped (n shrinks); tied magnitudes; n ≤ 8 table vs n > 8 Normal; sign convention; also running the paired t test.
- kw: unequal group sizes; ties and the correction; k = 4 groups (df 3); H just below the cutoff.
- friedman: k = 3 vs k = 4 table rows; n beyond the table (chi-square, df k − 1); ties within subjects and the correction; corrected statistic changing the P range.
- survival: censoring at the same time as an event; median exactly at 0.5; median never reached; CI for S(t) truncated at 0 or 1; CI for the median; log-rank with deaths in both groups at one time; reading survfit/survdiff.
- select: ordinal data in two groups (Mann-Whitney) vs paired ordinal (Wilcoxon); nominal paired (McNemar) vs nominal unpaired (chi-square); time to event with censoring; prediction vs association; cohort (relative risk) vs case-control (odds ratio); clustering vs classification; power/sample size; z test vs chi-square for two proportions.

## Sources
`authoring/m3/sources/review_emphasis.md` (what the final emphasizes), `final_supp*.txt`, `hw3*.txt`, `hw4*.txt`, `exam1_solutions.txt` (professor's question style and grading), the session packs `authoring/module2/session{17..26}.json` and `module2-data.js` (course formulas, notation, table use), the unit text `authoring/m3/units/{id}.json`. Every cutoff must be a printed class-table value (t table rows and infinity row, chi-square table, F table, T/W tables, Friedman table) as the session packs record them.

## Writing rules
- Teaching text (`changes`, `words`, `a` texts, `why`): teach out loud in full sentences, answer first then "This is because", plain words with exact course terms glossed once, sentences under 32 words, no "you/we/let's", no instructions to the reader, no colons/semicolons/dashes in prose, "picture" never a noun, no mention of the professor, lecture, slides, sessions, table numbers or files.
- Inline math in text only for single symbols; equations go in `math`, `general` or `work` (shown centered). General equation first, then the numbers.
- Questions (`q`, `example.question`) are in the professor's voice and stock phrasing ("Based on the data below, is there evidence that …?", "Find the 95% confidence interval of …", "Is this difference statistically significant at a level of significance of 0.05?", "You cannot assume that … are Normally distributed."). "You" is allowed there. Full context, no "Given:" lists, no source labels.
- Every worked `example` has `verify` entries that recompute its key numbers in Python; invent data only when no course example fits, and keep it realistic.

## Check
`/Users/jordanlopez/fsl/bin/python3 authoring/m3/final4/check_final4.py <id> ...` must print OK.
