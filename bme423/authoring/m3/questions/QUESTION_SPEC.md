# Module III question wording · spec

Every question in Module III must read like a question on the final exam: the situation in full sentences, the data, then exactly what is asked. Not a reference sheet, and nothing about where the example came from.

## Input and output
- Input: `authoring/m3/questions/source_{group}.json`, a list of cases with `id`, `title`, `context`, `tasks`, `table`, `rOutput`, `steps[].title/words`, and the graded `answerName`/`answer`.
- Output: `authoring/m3/questions/{group}.json`, an object keyed by case id: `{"<id>": {"title": "...", "context": "...", "tasks": ["...", ...], "steps": {"<step index>": "new words"}}}`. Include every case. `steps` lists only the step `words` that must change (see below); omit it when none change.

## How a question reads (model: `authoring/m3/sources/final_supp.txt`, `hw3.txt`, `hw4.txt`)
- `title`: the situation in a few plain words, e.g. "Reading time with a computer-aided protocol". Never the name of the test, never "Session 17", "lecture exercise", "slide rounding", "Supplemental", "Worked example", "Example".
- `context`: who was studied, what was done, what was measured with its units, and the design (same subjects or different subjects, how many in each group). Every number the solution needs that is not in the `table` is stated inside these sentences ("The mean reading time was 65.32 seconds, with a standard deviation of 1.98 seconds."). Assumptions the original question gives stay ("Assume that any quantities of interest are Normally distributed.").
- `tasks`: the question(s) exactly as an exam asks them, e.g. "Find the 95% confidence interval of the difference in mean …. Is this difference statistically significant at a level of significance of 0.05?", "Based on the recorded data, is there evidence that …?", "Use an appropriate nonparametric test and the corresponding parametric test. Discuss any differences in the two conclusions." Several parts are fine when the original asks several things. Ask for what the solution actually computes, so the worked steps and the graded answer still match.
- Never: "Given:", "Use the …", "Using the column totals", "Show the standard error, degrees of freedom …" lists, "Reproduce", "retain intermediate digits", "as printed", "the slide", "Table 8-1", "Session N", "lecture", "textbook", "the course pooled", "from the R output above" (R output appears with the question, so "the R output below" is fine), or any mention of where the numbers come from.
- If the original relies on totals from a printed table (Σx, Σxy, ...), state them as data in a sentence or keep them in the `table`; do not cite the table's number.
- If a case only exists to show a rounding difference ("slide rounding" vs "retain intermediate digits"), write it as a normal question; the rounding choice is not mentioned.

## Steps
Change a step's `words` only if it mentions where something comes from: "slide", "Session", "Table N-N", "lecture", "printed on", "the course". Rewrite that sentence to state the fact without the reference ("The interval uses the rounded standard error 0.15." instead of "The slide rounds the SE to 0.15."). Keep every number. File paths and "PDF page" in step words become "the class t table" style wording ("Row 9 of the two-tailed t table gives 2.262."). Leave all other step words unchanged.

## Never change
Numbers, the `table`, the R output, what is asked (the graded answer must still be what the tasks ask for), the order of steps.

## Check
`/Users/jordanlopez/fsl/bin/python3 authoring/m3/questions/check_questions.py {group}` must print OK. It checks: every id present, no banned reference words, every number in the original context and tasks still appears in the new context, tasks or table, titles without test names, and that step rewrites keep their numbers.
