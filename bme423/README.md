# BME423 Study Studio — Fall 2026 midterm

A separate static study application; the PSYC301 apps are unchanged.

Open: https://jordanxxlopez.github.io/COGNITIVEPROCESSES/bme423/

- All 17 original course PDFs, including 384 original lecture/review slide images.
- 45 teaching topics organized from basic notation through the midterm methods; Versions A/B group related source pages under a method explanation. Version C adds a distinct opening teaching script for every one of the 384 source slides.
- 224 worked and numerical practice examples with labeled inputs, intermediate calculations, short methods, progressive hints, numeric checks, and saved working.
- 327 quiz items; 20–30-question lecture quizzes and a 100-question combined test. Correct-letter adjacency is validated with rejection/reshuffling before display; grading uses canonical answer indices.
- Two eight-question, 90-minute written practice exams, with three opening probability questions and worked solutions unlocked on completion.
- Original four-page notes preserved, plus Version 2: exactly four US-letter sides, three columns, 7.5pt body, rendered LaTeX, full source-based worked examples, table instructions, and TI-84 guidance.
- Formula/test chooser, homework-to-method links, R commands, and an interactive critical-value reader using a pinned local jStat 1.9.6 copy.
- Collapsible sidebar, light/dark modes, enlarged source visuals with keyboard access, a full lecture slide/transcript viewer, font controls, read-aloud controls, local notes/progress, and missed-question retries.

## Source-grounded scope

Session 15 PDF pages 2/65 specify Monday 10:00–11:30 AM, 6–8 questions including 2–3 probability questions, two double-sided note sheets, separate unannotated statistical tables, and a calculator. The syllabus locates the midterm on October 19. Session 15 page 36 excludes hand-calculated sum-of-squares ANOVA and specifies balanced designs; Session 14 is excluded from the midterm and from quiz/exam selection. Clinical-trial concepts from Session 10 remain included. `coverage.json` records every lecture page's inclusion.

Practice questions are original study examples, with source-derived examples labeled. The notes do not claim to predict unseen instructor questions. R numerical comments are independently computed reference checks, not a claim that an R interpreter is embedded. Eight subsequently uploaded statistical tables are preserved unannotated under `sources/tables/`; the z, t, F, and either chi-square table serve this midterm. The other rank-test tables do not expand the stated scope. The BNP CSV was not supplied. A specific arithmetic inconsistency on Session 11 page 12 is documented and recomputed from its displayed counts, while the original slide remains unmodified.

## Development and checks

Serve the repository root with `python -m http.server 8000`, then open `/bme423/`. No build or package installation is needed to run the app. All browser dependencies are local; source images/PDFs require their adjacent folders. Notes/progress remain local to that browser, under `bme423-studio-v1`, separate from PSYC301.

`tests/verify_math.py` uses NumPy, SciPy, SymPy, and PyMuPDF to check all 224 practice answers, symbolic density and shortcut identities, source coverage, and the four-page PDF. The included jStat license is under `vendor/`; its package integrity was verified against the pinned npm 1.9.6 SHA-512 digest before vendoring.

## Review-aligned Version 2

`v2-data.js` adds 45 Version B teaching scripts (intuition, rendered source equations, symbol definitions, source-based worked applications, short method), 12 output-interpretation quiz items, explicit professor-review guidance, a short preparation route, and original table links. A version selector preserves the original scripts. No PSYC301 files or progress keys change.

The complete user-supplied review transcript is preserved at `sources/midterm-review-transcript.txt`. Its explicit exam guidance takes precedence over inferred topic scores. `exam-priorities.json` records a transparent evidence-ranking model: transcript emphasis 5, review inclusion 3, HW1 method 2, HW2 method 3, with explicit exclusions set to zero. This is not a fitted predictor or a probability forecast of unseen questions.

The transcript says no code writing, emphasizes using supplied ANOVA/t/chi-square output, specifies supplied ANOVA means and SDs, requires balanced hand ANOVA and Yates for 2×2 tests, and expects Homework 2 solutions early Saturday. Equations are checked against slides where speech recognition drops roots or substitutes a statistical term.

`authoring/build_v2.py` regenerates the Version 2 content and evidence report. KaTeX 0.16.22 and its fonts are served locally under `vendor/katex/`, with its license. W3C cognitive-accessibility guidance and the IES learning guide support visible labels/intermediates, connected verbal/visual explanations, worked-example alternation, and retrieval practice; research links and their scope are in the app’s source page. TI entries were checked against the official TI-84 Plus CE Reference Guide. No particular color/font is represented as a proven ADHD intervention.

Additional verification:
- `python bme423/tests/verify_v2.py`: 77 independent SciPy/NumPy checks of the new source-based worked values, table/Holm decisions, scope and source files.
- `node bme423/tests/quiz.test.cjs`: complete augmented bank, rejection/reshuffling validation, canonical grading assumptions, 100 unique-stem combined exams, distribution calculations.
- With the repository served on port 8907, `node bme423/tests/ui-v2.cjs`: both teaching versions, every collection, all math, notes persistence, grading, mobile layout, printable math >=7pt, and 12-column/four-page geometry. It regenerates `BME423-four-page-notes-v2.pdf`. The final PDF is checked separately as four 612×792pt pages with no literal LaTeX.

## Expanded four-page sheet revision

`authoring/build_note_sheet.py` creates an isolated `note-sheet-data.js` print pack. It does not rewrite the lecture scripts or question bank. The pack removes printed attributions and repeated housekeeping text; adds direct variance, discrete CDF endpoint rules, population and median formulas, the actual five-comparison Holm stop exercise, R function interpretation, a df reference, and labeled risk/odds and low-base-rate examples. It remains four letter pages with 0.30-inch top/bottom and 0.24-inch left/right margins, three columns and 7.5pt body text. The requested note-page rules use a named page and do not change other print views.

`notes-coverage-report.json` reruns the evidence-score coverage audit against explicit professor emphasis, the review, and homework. All 43 included topic entries map to printed content; the two explicit exclusions stay excluded. These are preparation rankings, not probabilities of unseen questions. The PDF itself contains no source-reference lines or ranking metadata.

Run `node bme423/tests/note-sheet.cjs` to verify print geometry, math sizing and the preview, and regenerate the PDF. Then run `python bme423/tests/verify_note_sheet.py` to verify the inherited numeric examples plus the new calculations, coverage, four physical letter pages, margins, and absence of printed citations.

## Version C: individual slide teaching

Select **Version C · slide-by-slide lecture + full work** in a collection or the expanded viewer. Each PDF page has its own three-paragraph lecture explanation, followed by the complete, unchanged Version B material: intuition, rendered equations, symbol definitions, worked steps, shortcuts, and practice links. In Version C, individual collections list every source page separately; A/B retain their existing topic grouping. Slide titles and the expanded-viewer selector follow the actual page. Notes retain their existing session/page keys.

The 384 scripts (1,152 distinct paragraphs) are individually authored in `authoring/version-c/session*.md`, including outline, graph, calculation, review, and optional Session 14 pages. `authoring/build_version_c.py` packages those authored scripts into `version-c-data.js`; it does not synthesize explanations from topic templates. The build rejects missing pages, repeated paragraphs, or invalid paragraph counts. `version-c-coverage.json` records coverage and original-PDF hashes. Original lecture files, question banks, Versions A/B, math rendering, styles, and the four-page PDF are unchanged.

Run `python bme423/authoring/build_version_c.py` to rebuild the content. With the repository served on port 8907, `node bme423/tests/version-c.cjs` checks all 384 page mappings and rendered scripts, preservation of all A/B teaching paragraphs, the current Version B body below every C introduction, all 14 collections/viewers, previous/next navigation, version and note persistence, local math, mobile layout, and unchanged note-sheet assets. It does not regenerate the PDF.

## Version 4: equations and full worked methods

`notes-v4.html` and `BME423-four-page-notes-v4.pdf` are a separate, four-page reference with 0.3-inch margins, three columns per page, and 7–8pt prose/base mathematical text. The START index, printed navigation codes and exam-time protocol have been removed. The 42 named sections use the freed space for additional quartile/IQR calculations, strict versus inclusive discrete-CDF endpoints, explicit upper-minus-lower integral substitutions, and the Homework 2 folate risk-ratio calculation. Every preexisting mathematical display remains unchanged. Each column uses at least 96% of the printable height. Methods pair triggers, rendered general equations, numbered numerical work, supplied-table directions, conclusion sentences and traps. Probability occupies roughly two pages; discrete, continuous and Normal functions have labeled vector sketches. A two-column ANOVA output box preserves the actual R layout.

`authoring/build_exam_sheet_v4.py` builds its independent data/coverage pack and calls `build_v4_figures.py`. Source coverage follows Sessions 2–13 and the Session 15 review/transcript: no Session 14 errors/power or hand sums-of-squares/unbalanced ANOVA. Masking/sham/crossover/parallel definitions are retained from Session 10. No paired-t calculation is added because no paired-t procedure was found in the supplied lectures. Default Welch output is a requested recognition example on the actual Homework 1 heights; its hand calculation is not introduced. All Version 3 content/PDF, earlier versions and lecture content remain unchanged; the workspace only gains V4 download/print-view links.

`authoring/capture_v4_r_outputs.cjs` generated the genuine R excerpts in `exam-sheet-v4-r-output.json` using WebR (R 4.6.0), actual supplied height, nitric-oxide and count data. Output examples include Normal left/right tails and inverse cutoffs, default Welch and equal-variance t, `summary(aov)` and Yates/larger/goodness-of-fit chi-square. Optional reproduction requires `webr` and `ws` installed in `/tmp/bme423-r-runtime`; these are not web application dependencies. Confidence-interval output lines and repeated numerical examples are omitted from the four-page reference; all 43 in-scope topic categories remain covered. The F table brackets denominator df 33 with its actual rows 32/34 rather than claiming an exact printed df-33 cell.

Rebuild with `python bme423/authoring/build_exam_sheet_v4.py`. With the repo served on port 8907, `node bme423/tests/exam-sheet-v4.cjs` validates absence of the removed index/codes/protocol, named references, physical placement, column utilization, fonts, equation widths, graphs and output, then exports **only V4**. `python bme423/tests/verify_exam_sheet_v4.py` independently recomputes displayed values/critical values with SciPy/NumPy/SymPy, cross-checks actual R results, source hashes and scope coverage, verifies archived files are unchanged, and checks the four physical Letter pages and margins with PyMuPDF. All four rendered pages were also visually reviewed.

## Version 3: follow-along exam solutions

The default four-page workspace now opens **Version 3**, generated from `authoring/build_follow_along_sheet.py`. Each major problem type pairs recognition cues and labeled givens with a complete numerical solution, the appropriate table lookup or TI-84 entry, and a contextual answer. The new examples include the actual unequal-size cognitive-score t test and filgrastim Bonferroni exercise from Homework 2. The pack also walks through CDF endpoints, a piecewise density, normalization, moments, Normal tails/quantiles, sample means, balanced ANOVA, the Holm stop rule, Yates-corrected z/chi-square, larger tables, goodness of fit, R output, and risk/odds/NNT/NNH.

`follow-along-sheet-data.js` is a separate print pack; `notes-v3.html` and `BME423-four-page-notes-v3.pdf` are its standalone view and export. `follow-along-sheet.css` applies only to the new sheets. The result is exactly four 8.5×11-inch pages, three columns per page, **0.30-inch margins on all four sides**, approximately 6.25–6.9pt body text, and rendered display math at least 6.6pt at its base size. The entire repeated title/page-number header is removed. Each column uses at least 96% of the printable height, including page 2's shared sketch row. Versions 1 and 2 remain available and their PDFs/source files are preserved. Lecture Versions A/B/C, source materials, questions, notes, and progress keys are unchanged.

`authoring/follow_along_equations.py` adds 77 source-linked general equations directly before their worked substitutions. All 44 method blocks are reviewed, including those that already supply the general rule. Every original paragraph and all 184 original display equations are preserved, in the same column order. The build rejects unreviewed blocks or invalid insertion points and records the equation audit in `follow-along-coverage.json`.

`authoring/follow_along_supplements.py` uses the previously blank space for nine source-linked additions: a fill-in testing-answer sequence, explicit Normal quartile substitutions, both central-range endpoints, numerical t-output interpretation, conversion of residual standard error to variance, a t-table p-range example, the corrected z/chi-square identity, the homework's rounded-proportion dioxin example, and folate risk denominators. These are appended to the original columns; no original example is shortened or removed. They add statistical work, not R programming instruction. The professor's review says there will be no code writing, while supplied statistical output and recognition of `pnorm`/`qnorm` remain review topics. The coverage report records the source and purpose of each addition.

Page 2 also contains numbered drawing steps and actual vector PDF/CDF plots for Homework 1's density `f(x)=0.1+x` on `0<x≤c`. `authoring/build_follow_along_graphs.py` generates both SVGs with Matplotlib and records the support, endpoints, and sampled curves in the coverage report. The density has the correct open/filled endpoints and is zero outside its support; the CDF is continuous, passes through `(0.5, 0.175)`, and stays at one after `c`. All 53 existing blocks remain byte-for-byte unchanged. The Version 3 math fitter now measures each equation's natural width and scales in pixels, preventing the prior full-width container measurement from enlarging short equations; earlier note versions keep their original fitting behavior.

The percentile example now uses the course-slide rank convention `1 + p(n−1)/100`, correcting the older pack's different convention. The rounded Normal-table impurity example uses `.1736 − .0091 = .1645`. `follow-along-coverage.json` maps all 43 included topic entries to the 44 printed method blocks, with the two stated exclusions retained. Evidence scores are used for coverage, not as probabilities of unseen questions. The printed sheets contain no source citations or ranking metadata.

Run the build script, then `node bme423/tests/follow-along-sheet.cjs` with the repository served on port 8907 to validate the layout and export only the Version 3 PDF. `python bme423/tests/verify_follow_along.py` independently checks the displayed values with NumPy/SciPy, symbolic density/CDF relationships with SymPy, source links for additions, exact preservation of the original Version 3 prose and displays, topic coverage, preservation of earlier files, four physical letter pages, and all margins. The browser check covers equation-before-substitution order, absence of page headers, every column's bounds and at least 96% utilization, mathematical rendering and size, the app's preview/download, mobile containment, and the archived Version 2 view. Previous PDF-generating tests still write their respective older versions and need not be run to regenerate Version 3.

## Equations beside each calculation

`equation-guide-data.js` adds an explicitly assigned equation and nearby symbol meanings before each quantitative practice step. The same renderer supplies progressive hints, full worked examples, quiz explanations/results and both written-exam solution sets. The 38 source-worked blocks have been reviewed separately; their equations are inserted directly before the corresponding numerical substitution. All 384 slide scripts are reviewed in `equation-coverage.json`, with paragraph-specific equation placements on 293 mathematical slides and conceptual pages kept free of unrelated formulas. Version C's existing 1,152 prose paragraphs remain unchanged. Versions A/B also show equations beside their teaching paragraphs.

`authoring/build_equation_guide.py` and `authoring/equation_slide_placements.py` contain the assignments. Unknown practice-step labels or invalid slide/display positions fail the build. The app's two percentile exercises, associated quiz choices/explanations, R type-7 reference and formula list now use the lecture rule `1 + p(n−1)/100`, consistently with the current four-page guide. Cached practice marks for those two exercises are rechecked against the corrected answers. Source slides, archived print sheets, notes and navigation remain intact. The separate Version 3 print revision described above brings the same equation-before-work presentation into the four-page PDF.

Validation: `python bme423/tests/verify_equations.py` checks all 1,077 steps, independent values and symbolic identities, and content preservation. With the repository served on port 8907, `node bme423/tests/equations.cjs` checks equation-before-substitution order, all teaching versions, all question feedback, grading, hidden/revealed exam solutions, table lookups, expanded notes and mobile layouts. Existing numerical, random-key, Version C, study-navigation and four-page validation checks remain applicable; none of these equation checks rewrite a PDF.

## TI-84 Plus CE Python programs

The **TI-84 programs** workspace links to `ti84/`: 36 self-contained TI-BASIC calculation programs and an optional `BME423` chooser, supplied as native `.8xp` files and one ZIP. These run from **PRGM**, using the calculator's built-in statistics functions; the Python app is not required. Screens target the CE's 26-column, 10-row home screen. Results appear first, followed by equations and labeled intermediate values; ENTER advances a screen and CLEAR exits. The download page includes example inputs, captured example screens, program selection, and official TI Connect CE transfer instructions.

The methods follow the existing review/homework evidence scores, without claiming probabilities of unseen questions. They include the course's percentile convention, balanced ANOVA, residual-df pair comparisons, Bonferroni/Holm adjustments, Yates-corrected two-proportion/2-by-2 tests, discrete/continuous probability, summaries, risk and odds. Each calculation works independently. Programs use A-Z, theta and named BM scratch lists; they leave L1-L6 alone. Existing lecture, quiz, notes, print-pack and progress data are unchanged.

Build with `tivars==1.1.1` from `authoring/requirements-ti84.txt`, then run these in order:

```sh
python bme423/authoring/build_ti84.py
python bme423/tests/verify_ti84.py
python bme423/authoring/build_ti84.py --package
```

Verification checks native file lengths/checksums, model support and token round trips, then executes the decoded TI-BASIC using `tests/ti_basic_vm.py`. Independent NumPy/SciPy references cover all 222 numerical practice problems, source cases, critical values, endpoint rules and invalid inputs: 368 executions and 327 numerical comparisons. Two conceptual problems require written interpretation. This harness is not a TI ROM emulator; physical calculator testing remains necessary, with BMONE and BMZ transfer checks supplied in the guide. Packaging rejects a validation report whose manifest hash does not match. With the repository served on port 8907, `node bme423/tests/ti84-ui.cjs` checks every program download and calculation preview, screen navigation, ZIP download, filtering, saved notes, dark mode and mobile layout.

### BMSTEPS: one on-calculator instruction guide

`ti84/steps/BMSTEPS.8xp` is a separate, standalone TI-BASIC reading guide. It covers all 36 calculation methods with recognition/givens, 179 explicit steps, equations, blank substitutions and contextual answer sentences. The 253 screens are organized by method; ENTER/right advances, left goes back within the selected method, and CLEAR returns to the main menu. Users copy their values and working onto paper. The original calculation programs remain available for numerical results. Only this one additional file needs transferring; it has no helper dependencies. It uses B, C, P and theta, preserving T for a previously computed PDF endpoint.

`authoring/build_ti84_steps.py` contains the separately authored instructions and builds the native file, source and screen manifest. The compiler canonicalizes TI glyphs and wraps complete text onto 26-column/10-row pages, keeps all method menus within seven items, checks complete method coverage, and shares the viewer to fit the full guide in one 49 KB program variable. Run `python bme423/authoring/build_ti84_steps.py` with the same tivars dependency, then `python bme423/tests/verify_ti84_steps.py`. The decoded-code test checks every screen, menu reachability, all navigation paths, bounds, native file sizes/checksum/model support, and standalone operation. This is software verification, not a physical calculator test. `node bme423/tests/ti84-steps-ui.cjs` checks every web preview and the single-file download. The guide has its own download page at `ti84/steps/`; the original ZIP and binaries, lecture content and four-page notes are preserved.

## Focused learning and written checks

Two additional workspace sections, **Learn these methods** and **Check I can solve it**, are implemented in `rapid-prep.js` with scoped `rapid-prep.css`. They organize the remaining preparation by method rather than by day. Eight groups cover recognition and notation, discrete probability, continuous densities, Normal measurements/averages, t comparisons, balanced ANOVA/adjusted pairs, corrected categorical tests, and risk/odds/output. Every topic with an evidence score of at least ten appears in the route; explicit exclusions remain excluded. Recognition patterns pair the existing equation rules and symbol meanings with a complete worked example and a distinct practice problem. Hints, full work, numeric grading and notes reuse the existing bank and equation renderer.

The written check contains six multipart questions, three beginning with probability, formula-only cues, covered solutions, a voluntary 60-minute timer, and separate setup/calculation/interpretation checks. Repair links return to the corresponding learning group. Completion marks are self-reported practice progress, not an exam-score forecast. The original short route, five-day plan, all teaching versions, questions, quizzes, calculator files and print sheets remain available. New progress is stored under `quickPrep` and namespaced checklist entries inside the existing local state; existing notes and marks are retained. Direct links use `?view=learnNow` and `?view=checkNow`.

With the repository served on port 8907, `node bme423/tests/rapid-prep.cjs` checks all eight groups, review-priority coverage, equation-before-substitution order, hint/reveal/grading behavior, saved state, bounded next/previous navigation, six covered/revealed checks, repairs, timer, original entry points, and light/dark mobile layouts. Existing equation, study-navigation and random-key tests remain applicable; no PDFs are regenerated.

## Four-page notes · Version 5

`notes-v5.html` and `BME423-four-page-notes-v5.pdf` keep Version 4's 42 sections, examples, figures, table guidance, conclusions and source scope. Each general equation now belongs to the numbered operation that substitutes its values; long calculations wrap within that same step. The separate FORMULA / NUMBERED WORKED STEPS lists are removed. The original Version 4 files remain byte-for-byte unchanged, and both downloads are available in the four-page notes workspace.

`authoring/build_exam_sheet_v5.py` reads the immutable V4 pack and records explicit per-step placements in `exam-sheet-v5-placements.json`. It does not execute the V4 authoring script or rewrite the shared V4 figures/R outputs. Rebuild with that Python script, serve the repository root on port 8907, then run `node bme423/tests/exam-sheet-v5.cjs` (exports only the V5 PDF) and `python bme423/tests/verify_exam_sheet_v5.py`. Checks cover 197 independent numerical/R references, symbolic probability identities, source hashes and unchanged scope, complete original worked-step assignments and numerical detail, V4 preservation, math rendering and local equation placement, four Letter pages, three columns, 0.3-inch margins, at least 7pt body/base math, at least 96% column use, and no overflow or clipping. All four exported pages were also visually reviewed.

Study Studio's interface, focused practice instructions and authored lecture narration use impersonal, present-tense explanations and direct instructions. Personal wording such as “I calculate” becomes “Calculate”; note labels and practice headings use neutral names. The 384 slide scripts retain their paragraph structure, equations and numerical values. Course quotations, saved user notes, problem data, grading, styles and all existing PDFs remain intact.

### Additional questions in focused practice

Step 3 of **Learn these methods** now offers **Another question** within the selected method group. Each group has its own saved question and a randomized queue, weighted by the existing review/homework evidence scores. A queue uses each eligible question once before recycling and removes duplicate question frames; the next question always differs from the current one, and new solutions start covered. Selections, queue position, per-problem notes, drafts and existing practice progress survive reloads. The example in step 2 and all other study sections retain their previous content.

`authoring/build_practice_questions.py` analyzes the supplied Homework 1, Homework 2 and review transcript and packages full question presentations in `practice-question-data.js`. The model report `practice-question-model.json` records source hashes, wording-feature counts, topic evidence weights and the framing rules. These describe source evidence rather than probabilities of unseen exam items. The 224 existing problems receive context, labeled givens, written subparts and a clearly identified numerical answer to check. Only the step-3 presentation uses these frames; canonical problem IDs, values, equations, answers, grading tolerances and solutions remain unchanged. The eight rotation pools contain 208 distinct practice problems, excluding each group's displayed worked example; the supplied-output exercise belongs to two relevant groups.

Rebuild the presentation data with `python bme423/authoring/build_practice_questions.py`. With the repository served on port 8907, run `node bme423/tests/practice-questions.cjs` to check all frames, all eight rotation cycles and boundaries, canonical grading and equations, covered solutions, focus behavior, saved questions/notes/drafts/progress, and light/dark mobile containment. `node bme423/tests/rapid-prep.cjs` verifies the existing learning route and written checks; `python bme423/tests/verify_math.py` independently checks all existing numerical answers. These checks do not regenerate PDFs or lecture content.

### Learn these methods · Version 2

The learning-version selector preserves **Version 1 · original worked examples** and adds **Version 2 · full questions + worked examples**. Version 2 is the default for a new preference and can be opened directly with `?view=learnNow&learnVersion=2`. Step 2 presents the same contextual question format used in step 3, followed by the unchanged givens, equation placements, numerical working and shortcut. Step 1, practice questions, written checks and archived material retain their content.

Version 2 also offers **Another worked example**, with a separate saved, randomized example queue for each method group. Duplicate question frames are removed. The current practice question is excluded from example selection, and the current Version 2 example is excluded from practice selection. Switching back to Version 1 restores its original fixed example; Version 2 selections and existing notes, drafts and progress persist. The version selector updates the direct-link parameter so reloading preserves the selected view.

`node bme423/tests/rapid-version-v2.cjs` checks both versions across all eight groups, identical givens/equations/work/shortcuts, complete scenario questions, example rotation through a full set and cycle boundary, example/practice separation, version and example persistence, saved notes/drafts/progress, and light/dark mobile layouts. The existing `rapid-prep.cjs` and `practice-questions.cjs` checks remain applicable. These checks never rewrite PDFs.

## Full question presentations throughout Study Studio

All live exercise entry points now use the same complete question presentation: study context, labeled summary/probability/count tables where relevant, and explicit requests for calculations or population conclusions. This covers both focused-learning versions, Check understanding, Worked examples, Practice problems, all quiz modes, quiz feedback/results, the missed queue, both 90-minute written exams, and the source-worked examples in the lecture collections and review routes. Version 1 keeps its fixed examples; Version 2 retains independent example rotation. The earlier limitation to focused-practice step 3 no longer applies.

`authoring/build_practice_questions.py` frames the 224 numerical/conceptual practice problems using the homework’s question structure. `authoring/build_studio_questions.py` individually frames all 38 source-worked blocks and reviews the presentation of all 327 quiz items. Numeric quiz items use the matching scenario/table and their specific requested result; conceptual items have self-contained question wording. Options, correct keys, grading tolerances and the validated answer-order algorithm are unchanged. Source questions retain the actual source values; newly framed practice scenarios are original practice, not quotations or forecasts of unseen exam questions.

`authoring/build_studio_flows.py` authors connected equations, substitutions and results for all 1,077 practice steps. Every family is explicitly handled; a changed family, missing question or mismatched step count fails rather than silently falling back to a raw-givens prompt. Each independently calculated final answer is checked against the canonical bank. Source worked equations keep their numerical details and join display continuations in the same operation. General formula/symbol references remain available separately. Existing source PDFs, slide scripts, practice/quiz answer banks, TI programs and four-page PDFs are unchanged.

Rebuild the three presentation packs with those Python scripts. With the repository served on port 8907, `node bme423/tests/studio-questions.cjs` verifies all 224 problem presentations, 1,077 steps, 38 source blocks, 327 quiz presentations, 45 topics in A/B/C, 384 slide scripts, every workspace route, both covered/revealed written exams, grading, saved notes/progress and light/dark mobile containment. Existing equation, random-choice, focused-practice, learning-version and navigation checks also pass with the updated shared presentation contract. `python bme423/tests/verify_math.py` independently checks all 224 answers. These checks never regenerate a PDF.

## Version D · full homework-style problems

The persistent **Question version** selector defaults to **Version D · full homework-style problems**; **Previous question wording** retains the earlier presentation. This setting is separate from lecture teaching versions A/B/C. It applies to all workspace exercises, lecture source-worked cases, focused examples/practice, written checks, quizzes, missed/results views and both 90-minute papers. Version D has 236 linked multipart cases, 339 quiz items, 1,476 connected solution steps and 60 probability-model sketches. The questions ask for full statistical work and population interpretation, rather than only a requested number.

Twelve additional cases use the actual homework/lecture data: freshman heights, the four-point discrete distribution, the unknown-endpoint density, glucose, impurity sample means, cognitive intervention, USC LDL, filgrastim doses, parental dioxin exposure, folate/NTDs, tumor dosing and four-regimen thrombolytic mortality. These are the initial focused examples and appear in the Version D written papers. Added tasks include full CDFs and sketches, moments and boundary probabilities, normal percentiles, selecting inference methods, adjusted pair families and risk/odds interpretations. The original numeric checkpoint remains available alongside the written tasks; it does not grade every written subpart automatically.

The actual dioxin case uses the supplied combined count 205/406 for pooling, retaining the rounded reported group proportions for their difference. The mortality case selects the three control comparisons, retains labels and applies Holm. Filgrastim uses the original within variance and residual df for all-pair Bonferroni. Source table directions and folate relative-risk direction are checked explicitly. Code-writing, Session 14 and manual sum-of-squares ANOVA remain excluded. Course material and pre-existing banks/PDFs remain byte-identical.

`authoring/analyze_professor_style.py` analyzes all 17 course PDFs and records source hashes, the actual calculation/inference/justification/sketch/clinical/table task language, and the review/homework topic ranking in `version-d-style-model.json`. This is an evidence-based coverage/design model, not a calibrated forecast of unseen exam questions. `authoring/build_version_d.py` authors the new question/solution pack and generates the mathematical plots with Matplotlib. It reads the earlier packs without rewriting them. The additional source cases and quiz choices are version-specific; original case IDs, notes and grading remain available. Focused-route state and written-exam completion are namespaced separately for D, preserving earlier progress.

Run the analysis and D builder, then `python bme423/tests/verify_version_d.py` for 518 independent checks of numerical results, source cases, transformations, quantiles, median/CDF properties, adjusted decisions, comparison labels and preserved banks/PDFs. With the repository root served on port 8907, `node bme423/tests/version-d.cjs` checks all 236 cases, 339 quiz presentations, 38 source cases, 384 slide scripts, preferred real-course examples, earlier-version persistence, both papers, grading/reveal steps, quiz notes, validated nonrepeating answer keys and light/dark mobile rendering. Legacy UI tests explicitly select previous wording to retain their original behavior checks. None regenerates a PDF.

Direct entry: `?view=learnNow&questionVersion=D`. A specific actual case can be opened with `?view=worked&questionVersion=D&problem=d-hw2-cognition`.

## Four-page notes · Version 6

`notes-v6.html` and `BME423-four-page-notes-v6.pdf` are a separately authored set of complete worked solutions. The 34 named sections cover probability, descriptive statistics, sampling distributions, the course's mean and categorical tests, adjusted comparisons, risk/odds and supplied-output interpretation. Each calculation starts with its general equation and continues through labeled substitutions, arithmetic and conclusions. Every expected count, contribution and pair is shown; formal hypotheses also have wording in context. The sheet has 333 display equations and three mathematical plots, with four Letter pages, three columns and 0.3-inch margins on all sides. No router or exam protocol is printed. Sessions 14, code-writing and manual sums-of-squares ANOVA remain excluded.

`authoring/build_exam_sheet_v6.py` does not read or modify V5. V5's source files and PDF remain byte-identical, recorded in `exam-sheet-v6-preserved.json`, and its download remains beside V6. Course provenance and source hashes are in `exam-sheet-v6-coverage.json`. Rebuild V6 data with the authoring script; serve the repository root on port 8907; run `node bme423/tests/exam-sheet-v6.cjs` to export only V6, then `python bme423/tests/verify_exam_sheet_v6.py`. Verification covers 193 independent numerical/calculus checks, all cells/pairs, hypotheses in words, preserved V5 files, strict KaTeX, four pages and margins, base fonts above 6.1pt, at least 98% use of every column, plots, clipping and the retained workspace downloads. All four final pages were visually reviewed.

## Four-page notes · Version 7

`notes-v7.html` and `BME423-four-page-notes-v7.pdf` combine V6's explicit operations, hypotheses in words and individual cell calculations with V5's distinct worked variants and algebra/table guidance. Additions include the integration power rule and both bounds, quadratic rearrangement, a variance shortcut and uncertainty estimate, the rounded-proportion dioxin homework case, a Holm t example that stops on its first failure, the printed-table bound for Holm chi-square, complete ANOVA output and residual-SD conversion, and relative versus absolute benefit at a small baseline risk. Normal lookup instructions match the supplied table's complete z/area pairs. Bonferroni continues into the adjacent column with its SE and critical value repeated. Duplicate illustrative cases are omitted while their methods remain covered. Scope stays through Session 13, with output interpretation but no code-writing, Session 14 or manual sums-of-squares ANOVA.

Rebuild using `python bme423/authoring/build_exam_sheet_v7.py`; the builder reads the V5/V6 packs without writing either. With the repository served on port 8907, `node bme423/tests/exam-sheet-v7.cjs` exports only V7 and checks four Letter pages, three columns, 0.3-inch margins, 39 sections, 382 display equations, three plots, at least 6.1pt base type, at least 98% column use, strict math rendering, no overflow and retained download links. `python bme423/tests/verify_exam_sheet_v7.py` runs 211 independent numerical/symbolic checks, verifies every cell/pair and the table corrections, and checks 50 earlier files against their original hashes. The source hashes, merge provenance and selected examples are recorded in `exam-sheet-v7-coverage.json`; the earlier-file baseline is `exam-sheet-v7-preserved.json`. All four pages were visually reviewed.

## Four-page notes · Version 8

`notes-v8.html` and `BME423-four-page-notes-v8.pdf` preserve V7's 39 sections, all 382 displayed equations, worked operations, tables, printed outputs, three graphs and course scope. Each section has a question-to-method heading plus bold **TRIGGER** and **TRAP** cues. Applicable **TABLE** instructions identify lookup coordinates and tails, and **WRITE** sentences model answers in context. Explanatory prose is shortened to fit the added cues; no worked calculation is removed. Version 7 and all earlier downloads remain unchanged.

Rebuild data with `python bme423/authoring/build_exam_sheet_v8.py`. With the repository served on port 8907, `node bme423/tests/exam-sheet-v8.cjs` exports only V8 and checks four Letter pages, three columns, 0.3-inch margins, at least 6.1pt base type, at least 98% use of each column, all equations and graphs, no clipping/raw math, download links and mobile containment. `python bme423/tests/verify_exam_sheet_v8.py` runs the inherited 211 numerical/symbolic checks, compares every displayed equation/table/output/figure/worked-operation heading with V7, checks recognition labels and source hashes, and verifies 60 earlier files against `exam-sheet-v8-preserved.json`. All four exported pages were visually reviewed; their text bounds were also checked against the print margins. Source and input hashes are recorded in `exam-sheet-v8-coverage.json`.

## MODULE I / MODULE II · Session 17

The syllabus boundary is now explicit. **MODULE I** preserves the complete earlier application, Sessions 2–15, all teaching/question versions, midterm practice, calculators, notes, and PDF guides. The schedule’s Session 1 introduction and Session 16 midterm are part of the first-half timeline; no lecture deck is invented for them. **MODULE II** begins with Session 17 on October 21. Its syllabus outline lists Sessions 18–27 as upcoming until their source material is supplied. The course overview records the syllabus’s December 15 / December 14 final-date conflict and makes no claim that the final is noncumulative.

`module2-data.js` and `course-modules.js` add an isolated current workspace. Session 17 has 17 source-page teaching sections, rendered equations, symbol meanings, hypotheses in words, 22 worked cases, six method guides, 50-question lecture quizzes, and a 100-question current test. General equations precede the substituted work in every operation; both bounds and every variance contribution are explicit. The current test balances lecture quotas dynamically as additional source-based pools are added. The original answer-order validator rejects consecutive identical correct-answer positions.

`state.moduleII` holds new read, practice, attempt, draft, and retry records without changing MODULE I records. Source-page notes use the existing `s17:page` key pattern. The source PDF and PowerPoint are preserved unchanged at `sources/session17.pdf` and `sources/session17.pptx`. Original PDF pages are rendered under `assets/session17/`; no figures are generated or substituted. The existing gradient colors, controls, and timer in expanded readers remain in use.

The Session 17 two-proportion CI follows the lecture’s pooled-SE convention. The aspirin example reproduces the slide’s early rounding and also has a separate full-precision walkthrough. Interpret the probability subtraction in percentage points. The drug-row SD subscript typo on slide 17 is identified in source coverage while the original slide is unchanged. The 95% Normal calculations retain the slide’s 1.96 cutoff.

Rebuild with `python bme423/authoring/build_module2.py`. Run `python bme423/tests/verify_module2.py` for 207 independent numerical checks, source integrity, and 55 preserved MODULE I data/source/style/PDF files. Serve the repository root on port 8920 and run `node bme423/tests/module2.cjs` (or set `BME_STUDIO_URL` to the corresponding local studio URL) for strict KaTeX, answer-order and future-balance validation, every new slide and worked case, both original files, numeric grading, full-test grading, old/new progress isolation, archive access, both themes, mobile containment, and the expanded-reader timer. These checks do not regenerate any earlier PDF or modify the other course studios.


## Original MODULE II layout restored · course-table cutoffs

The 279aa10 interface and teaching renderer are restored. The later structure overlay and word-only hypothesis overlay are removed from the active site. Original slide explanations, visible hypothesis equations with their accompanying wording, method cards, expanded reader, source visuals, notes, and progress keys remain as in that version.

`statistical-table-reference.json` records visually transcribed entries from the actual uploaded t table and SHA-256 hashes for all eight original table PDFs. The new uploads match the existing PDFs byte for byte. Session 17's authoring builder uses those printed cutoffs throughout its worked solutions, margins, interval endpoints, questions, and answer checks. It no longer presents inverse-calculator instructions as the source of a class-table cutoff. The 1698-df example explicitly uses the infinite-df value 1.9600 as an approximation and also identifies the conservative printed row-200 value 1.972, without claiming that either missing-row convention was prescribed in the uploaded lecture.

`table-guidance.js` adds the original-PDF link at each current cutoff step and a Statistical tables page with all eight originals. The 95% heart-rate example uses row 9 / two-tail 0.05 / 2.262; the urine example uses row 18 / 0.05 / 2.101. Normal proportion intervals use the infinity row, including the printed 2.5758 at two-tail 0.01. Unavailable entries are identified rather than labeled as printed values. Earlier archived PDF editions and computed reference solutions remain unchanged.

Run `python bme423/tests/verify_module2.py`, `node bme423/tests/module2.cjs`, and `node bme423/tests/table-guidance.cjs`. These check printed cutoff provenance against standard distribution rounding, recompute every current example with its displayed cutoff, verify synchronized grading and quiz values, preserve the 55 archived assets, inspect all eight original links, and confirm restoration of the original lecture structure and visible equations.

## Switchable hypothesis wording · Versions 1 and 2

The independent **Hypothesis wording** selector appears in the regular header
and expanded visual/transcript controls. Version 1 retains the existing verbal
sentences. Version 2 supplies complete contextual null and alternative sentences
under the same original notation. The new edition is the initial selection;
subsequent selections persist in the existing saved state.

`hypothesis-wording-v2-data.js` contains sentence fields only. Its authoring
builder uses the existing problem frames and source contexts for both earlier
question editions, neuroscience examples, lectures, source examples and Session
17. Formula references without a named clinical example retain their general
population comparison instead of inventing an outcome. A generic pairwise
formula refers to the selected pair, rather than asserting that every pair in
the family differs.

`hypothesis-wording.js` changes only the dedicated verbal translations. Toggling
updates those nodes in place, preserving open slide sections, notes, quiz order,
current quiz answers, and all equations. It does not rewrite the lecture prose,
remove notation, add duplicate explanations, regenerate PDFs, or alter grading.
Rebuild with `python bme423/authoring/build_hypothesis_wording_v2.py`.
Run `node bme423/tests/hypothesis-wording-v2.cjs` against a repository server on
port 8920 (or set `BME_STUDIO_URL`). The test compares the original renderer,
Version 1 and Version 2 across all render paths with only hypothesis sentence
nodes masked, and verifies both selectors, persistence, source wording,
notation, numeric work, quiz state, notes and mobile themes.

## Version E · plain concepts and Order to memorize

`authoring/plain_study_content.py` holds plain-language teaching for Sessions 2–14 and 17: topics with idea blocks (each tied to its PDF pages), questions with answers, and the problem types with their steps in the order to write them. `python bme423/authoring/plain_study.py` checks the writing rules and the page references, then writes `plain-study-data.js`. `plain-study.js` adds Version E, bold sentences only and questions first to the Teaching version selector, plus the "Plain concepts" and "Order to memorize" workspaces in MODULE I and MODULE II (versions: words, words with formula, one line per step, recall drill). Progress is stored under `state.plain`.

## Corrections layered over the locked app

`app.js` stays identical to 279aa10 (checked by `tests/table-guidance.cjs`), so `studio-fixes.js` and `studio-fixes.css` wrap it instead. The four-page notes page now labels its inline preview as Version 3. The start page calls the midterm route archived. Versions A and B show a topic once when it spans several page ranges in one session, with a button for every range and any notes saved on the later ranges. Pages that Version E does not cover say that they are showing Version B. The shared Module III placeholder is hidden because BME423 has two halves.

Version C wording was corrected in `authoring/version-c/session3, 4, 6, 7 and 14.md` and rebuilt: "picture" no longer stands in for distribution, diagram, graph or model, and the Session 14 page 16 script now says that phi is delta over sigma and that group size selects the curve, which matches the slide. The new `version-c-data.js` hash is recorded in `module2-preserved.json` and `studio-question-review.json`.

### Sessions 18–22 in Plain concepts and Order to memorize

`authoring/plain_study_content_m2.py` adds Sessions 18 (simple regression and correlation), 19 (multiple and logistic regression), 20 (paired t and repeated measures), 21 (repeated-measures ANOVA, Holm, McNemar) and 22 (k-means and K-NN). Formulas were read from the slide images. Slide images are rendered from the supplied PDFs into `assets/session18`–`session22`, and the PDFs are kept in `sources/`. They now also have full MODULE II collections (see below), so their page buttons open the slide viewer.

## MODULE II · Sessions 18–22 collections

Each session is authored as `authoring/module2/session{N}.json` in the Session 17 format described in `authoring/module2/SPEC.md` (real Session 17 examples in `session17-examples.json`): one three-paragraph explanation, equations and symbol key for every PDF page, method guides, worked cases whose steps put the general equation before the substituted numbers, hypotheses in words, printed-table cutoffs recorded in `lookup`, and 40 quiz questions per session. Formulas were read from the slide images and every number was recomputed with SciPy. Slide errors are kept out of the teaching text and listed as source notes.

`python bme423/authoring/build_module2_sessions.py` validates the packs and writes `module2-sessions-data.js`. `module2-sessions.js` merges them into `BME_MODULE_II` and wraps the locked `course-modules.js` so collections, the slide viewer, worked examples, practice, lecture quizzes, the combined 100-question test, Must know, Combined notes and Sources work for every session. `module2-data.js` and Session 17 are unchanged, so `tests/verify_module2.py` still passes. Totals: 161 slides, 25 methods, 39 cases and 200 questions.

## MODULE II · Sessions 23–24

Session 23 (K-NN in practice with knn(), scaling, the confusion matrix, sensitivity and specificity, neural networks) and Session 24 (checking Normality, Mann-Whitney rank-sum and Wilcoxon signed-rank tests) were added the same way as Sessions 18–22: slide images in `assets/session23`–`session24`, PDFs in `sources/`, packs `authoring/module2/session23.json` and `session24.json`, Plain concepts and Order to memorize in `plain_study_content_m2.py` (Session 24 cutoff steps point to the class Mann-Whitney T and Wilcoxon W tables), 10 method animations, 15 board videos (the board names the two new class tables and shows their crops), and 40 neuroscience cases with 40 quiz questions in `authoring/module2/neuro/session23{a,b}.json` and `session24{a,b}.json`. Each pack was checked blind against the slide images. Slide errors are listed in each pack's sourceNotes, among them the tie-corrected σ_T printed with 12N(N+1) where the correct denominator is 12N(N−1) (Session 24 pages 15–16); the studio teaches N−1. The class T table prints 10,38 with P = .012 for n_S = 4, n_B = 7, while the exact P of 10,38 is .006; no case decision depends on it.

## MODULE II · Learn these methods in the MODULE I layout

`m2-learn.js` replaces the MODULE II "Learn these methods" card grid with the MODULE I layout (`learnNow` in `rapid-prep.js`): one method at a time, chosen from a dropdown grouped by session or with Previous / Next, then the teaching, "1. Match the question to the setup" (equations and symbols, shorter method, source slides, videos), "2. Follow one complete worked example" (open, with Another worked example), "3. Practise with notes and a calculator" (a live case with Another question and Quiz this method) and "Before moving on" checkboxes (`state.checks`, `m2learn:<method>:setup|try`). Lecture cases are shown first, then course-style practice, then neuroscience cases. The separate method page (`m2method`) still exists for links from other pages.

"What to know by the end" (`m2guide`) uses the same layout from the same file: one method at a time with a dropdown and Previous / Next, and on the page 1. spot the question, 2. the shorter method, 3. the equations, 4. the order of a full answer (step titles and general equations of the method's worked example), 5. a self-check question from the method's quiz bank (answer shown on click, with Another question), and Mark read.

## MODULE II · moving around and more course-style problems

`m2-flow.js` adds a bar at the top of MODULE II pages: ‹ previous, a dropdown of the whole section and next › on method guides, worked examples, practice problems and the individual collections, plus an "Open things · On this page / On their own page" switch (remembered in this browser, on this page by default). In "on this page" mode the buttons that used to jump away (Explanation + equations + full work, Worked example, Try a problem, Worked solution, Try it first) open their content in a panel under the button, with "Open as its own page" still offered.

`authoring/module2/practice/session{17..24}.json` hold 80 more worked problems written to `PRACTICE_SPEC.md`: the course's own question wording and medical and biology settings, 10 per session, each with a `check_session{N}.py` that recomputes every number. Each pack was solved blind by a second checker. `python3 bme423/authoring/build_module2_practice.py` writes `module2-practice-data.js`; `m2-practice.js` adds them to Worked examples and Practice problems, a "More problems in the course style" block in each collection, and shows the graded number's name on every case's answer box.

## MODULE II animations (Sessions 17–22)

Every MODULE II method has a step-by-step animation: 31 videos, 263 steps, rendered with Remotion (React, SVG and KaTeX) in `authoring/videos`. The look follows the dark explainer style of @datasciencefoundry, @spacetranscendental and @mathverselab: navy stage, yellow for the signal, cyan for spread, numbered step badges, an idea card for the formulas and a caption band. `Frame` (src/kit/Frame.tsx) fixes the screen zones, so captions and formulas never cover the plot. Every number comes from the lecture examples in `authoring/module2/session*.json` and `module2-data.js`, and every cutoff names the class table. `authoring/videos/VIDEO_SPEC.md` is the build guide.

- Render: `cd bme423/authoring/videos && npm install && node render.mjs [ids…]` (uses the installed Google Chrome; `--meta-only` refreshes step times without re-rendering). Output goes to `media/m2/<id>.mp4`, `.png` and `.json`.
- Collect: `python3 bme423/authoring/build_m2_videos.py` writes `m2-videos-data.js`.
- `m2-videos.js` adds the "Animations · step by step" workspace page, a video strip at the top of every MODULE II collection, a "Watch this method" button on every slide, the video on every method guide, and the video plus a "Watch step k" button on every worked-case step (from each video's `cases` map). Step chips play one step and stop at its end. The videos have no sound and use their own control bar, so nothing covers the captions.

## MODULE II second explanation · worked on the board

Every worked case in MODULE II also has a "worked on the board" video (`media/m2b/b-<caseId>.mp4`), plus two concept videos for Session 17 (what 95% confidence means, deciding with an interval). These are an alternative to the method animations, not a replacement: if one explanation does not click, the other shows the same method a different way.

- Look: a light notebook page. The left side writes the case's own class equations line by line (the `general` line, then the `work` lines with the numbers), and the final result gets highlighted. The right panel plots the numbers as they appear (`authoring/videos/src/board/viz/<method>.tsx`). On a cutoff step it shows the real class table scan with the row and column traced to the printed value (`authoring/videos/prep_tables.py` crops the scans in `sources/tables`).
- Structure: video step 1 is the question, steps 2..n+1 are the case steps in the same order as the studio, and the last step is the conclusion. So "Watch this step" always lands on the matching step.
- Notation: `authoring/videos/export_board.mjs` copies the cases straight from `module2-data.js` and `module2-sessions-data.js`, so the LaTeX on the board is the same notation the studio uses. Captions that would break the writing rules (file or slide references, colons, semicolons) are rewritten in `src/board/captions/s<session>.json`.
- Build: `node export_board.mjs`, then `node render.mjs b-<caseId> --conc=2`, then `python3 ../build_m2_videos.py`. Board videos render at 15 frames per second and are re-encoded as still images (crf 30), so each is about 1–3 MB. `node stills.mjs <id> <dir>` makes a contact sheet for checking. `BOARD_SPEC.md` is the build guide.
- Studio: every player is now two tabs, "Animation" and "Worked on the board" (the last choice is remembered). The "Animations · step by step" page lists both kinds by session. On worked cases, "Watch this step" plays the matching part in whichever tab is showing.

## MODULE II · Sessions 25–26

Session 25 (Kruskal-Wallis H with the chi-square table and its tie correction, Friedman χ²_r with the class Friedman table and the chi-square approximation) and Session 26 (survival tables, Kaplan-Meier product-limit estimate, median survival time, standard error and 95% CI curves, log-rank test, reading survfit/survdiff output) were added the same way as Sessions 23–24. See `authoring/module2/ADD_SESSION.md` for the full layout and build order. Session 25 uses the V2 PDF; Session 26 was converted from the supplied PowerPoint. Both have collections, Plain concepts and Order to memorize (tier "Module II · Homework 4", also applied to Session 24), and Session 25 has its 10 course-style and 20 neuroscience cases. Videos come last. The class Friedman PDF is cropped on the right, so k = 4 P values are taken from the copy printed in Session 25. Slide slips are in each pack's sourceNotes: Session 25 page 8 D from rounded mean ranks; Session 26 Table 11-5 rounding, Table 11-6 e at month 28 and two at-risk counts (U_L 6.572 rather than 6.575, z unchanged); the HW4 survival solution prints 0.09098 for 0.09091.

## MODULE II · Final exam page

`m2-final.js` adds "Final exam · start here" as the first workspace page. Its data file `m2-final-data.js` is built by `authoring/build_m2_final.py`, which recomputes and asserts every supplemental answer. The page has five tabs: exam facts (Session 27 pages 82–86), a 40-scenario select-the-test drill on the 23-test list, the five supplemental final questions as worked cases, the Session 27 deck grouped by its 12 sections with links to the teaching sessions, and two timed 90-minute papers drawn from the checked practice banks. Rerun the build after adding practice packs so the papers pick them up.

## MODULE II · Session 27 (Final Exam Review)

`authoring/module2/make_session27.py` builds `session27.json`. Each of the 86 review pages is matched to the Session 17–26 slide it repeats and reuses that slide's checked explanation. Pages 1, 23 and 82–86 have their own text. It has 13 review methods with example cases copied from the teaching sessions, the five supplemental final questions, and a 73-question quiz that includes the select-the-test scenarios on the exam's 17-test list. `make_session27_extra.py` copies one checked course-style problem and two neuroscience problems per review section. Plain concepts and Order to memorize for Session 27 cover choosing the test and writing a full answer.

## MODULE III · Final exam

Module III is the final exam workspace (Sessions 17–26 only). `authoring/build_m3.py` writes `m3-data.js`. It has 13 units in lecture order, each weighted heavy, medium or light by its emphasis in the final review, the supplemental questions and Homework 4. It also generates 24 exam-style versions of the five supplemental question types, and every cutoff comes from the printed class tables, transcribed and checked against the t distribution. Each unit's course-style, neuroscience and quiz items are drawn from the checked Module II banks by weight, and there are five 90-minute practice finals. `m3-final.js` draws the screens. Everything opens inside Module III, with Back, Previous and Next. `course-module-buttons.js` routes the Module III button to it for BME423 only.

### MODULE III rebuilt in the Module II format (2026-12-10)

Module III now runs on the Module II screens. `m3-scope.js` swaps in the Module III lists when Module III is opened, and the data comes from `m3-scope-data.js`, built by `authoring/build_m3_scope.py`. Each unit is a collection of lesson cards with the teaching and the worked case inside the card. New final-exam neuroscience problems are in `authoring/m3/neuro/part_a.json` and `part_b.json`, with their check scripts. `m3-final.js` was removed. `build_m3.py` still builds `m3-data.js`, which is now an input to `build_m3_scope.py` only.

### MODULE III · final-exam pages (2026-12-11)

These four workspace pages are laid out like the cumulative-final workspace of the other courses:
- Study this first · Final exam
- Notes by topic · Sessions 17–26
- What to know by the end · final exam
- What you can be asked

`m3-final4.js` draws them from `m3-final4-data.js`, which `authoring/build_m3_final4.py` builds. The content comes from `authoring/m3/final4/*.json`, checked by `check_final4.py` per `FINAL4_SPEC.md`. It covers variations of each problem type with solving steps and verified worked examples, goals with questions and answers, and every question type. Topics load when opened.
