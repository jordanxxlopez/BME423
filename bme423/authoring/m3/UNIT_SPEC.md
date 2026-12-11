# MODULE III unit text · spec

Each unit file `authoring/m3/units/{id}.json` holds the teaching text for one unit of the final-exam workspace. The page shows everything at once, so this text IS the study material. A student who studies nothing else must be able to answer the final's question on this unit from it.

## Fields (all required; strings are plain sentences)
```json
{
  "id": "paired",
  "title": "Paired t test",
  "core": ["3 to 6 sentences: the must-know, enough to answer the exam question if nothing else is studied"],
  "recognize": ["2 to 4 sentences: how the problem looks on the final (design words, data type), and what it is confused with"],
  "ideas": [{"heading": "short noun phrase", "points": ["sentence", "sentence"]}],
  "steps": [{"do": "what is written at this step of a full answer", "why": "This is because ..."}],
  "formulas": [{"tex": "KaTeX source", "meaning": "plain sentence naming every symbol"}],
  "table": {"which": "which printed class table and why", "how": "how the row and column are found, with one real printed value as an example"},
  "traps": ["sentence naming a common mistake and the right way"],
  "recall": [{"q": "short question", "a": "2 to 4 sentence answer, answer first then This is because"}]
}
```
- `ideas`: 2 to 5 blocks, 2 to 5 points each. Cover every idea the final review and the session slides teach for the unit (see sources), in the order taught.
- `steps`: the full written answer in the graded order: procedure named with its reason, null hypothesis in words, general equation then numbers, cutoff from the printed table with degrees of freedom and level, decision with the P range, conclusion in words. For units without a test (machine learning), steps read output instead.
- `table`: `null` only when the unit uses no table (machine learning).
- `recall`: 4 to 8 items. `traps`: 2 to 5 items.

## Sources (read before writing)
- `authoring/m3/sources/review_emphasis.md`: what the final review said about each topic and how much time it got. Weight the unit text the same way: the parts emphasized there get the fullest treatment.
- The session packs `authoring/module2/session{17..26}.json` (`module.slides[].paragraphs`, `methods`) and `module2-data.js` for Session 17: the course's own teaching, formulas, notation and table use. Use the course's exact terms and notation (for example s_y|x, U_L, χ²_r, T, W, H).
- `authoring/plain_study_content_m2.py` (LECTURES_M2): plain-language versions already approved for each session.
- `authoring/m3/sources/final_supp*.txt`, `hw3*.txt`, `hw4*.txt`: how questions are worded and how solutions are graded.
- Never invent facts or numbers. Any number used as an example must be a printed table value or a value from the course material.

## Writing rules (checked by `check_units.py`; also read for anything it cannot catch)
- Teach the material out loud in full connected sentences, stating what happens and why. Plain everyday words; each technical term exact as the course uses it, with a short plain gloss in parentheses the first time.
- Answer first, then "This is because ..." one step per sentence; no skipped middle step.
- Short sentences, about 10 to 20 words, never over 32.
- Never address the reader: no "you", "your", "we", "us", "let's", no imperative sentences ("Use ...", "Rank ...", "Remember ...", "Note ..."), no study advice ("make sure", "be careful", "don't forget").
- No colons, semicolons, or dashes used as punctuation in prose (hyphenated names like Mann-Whitney and Kruskal-Wallis are fine). No "Label: sentence" lines. No "thus", "hence".
- "picture" only as a verb meaning imagine; never as a noun.
- No mention of the professor, the lecture, class, slides, the review session, "we did", or the textbook. State the facts.
- Math goes in `tex` fields or inline as \\( ... \\). Escape backslashes for JSON.
- No arrows or "=" in prose sentences except inside \\( ... \\).

## Done means
`/Users/jordanlopez/fsl/bin/python3 authoring/m3/check_units.py <id> ...` prints OK for every unit file written, and the KaTeX check in it passes.

## Version 2 · equations centered under the teaching sentence (2026-12-10)
Every sentence field may now be either a plain string or an object `{"text": "...", "math": ["...", "..."]}`:
- `text` is the teaching sentence(s) in words. Inline math inside `text` is allowed ONLY for single symbols or short names with no relation sign, e.g. \\(\\bar d\\), \\(s_{y|x}\\), \\(n-1\\), \\(\\chi^2_r\\). Anything with =, <, >, ≈, ±, or a fraction or root of more than one symbol goes in `math`.
- `math` holds the equations shown centered under the sentence, in order: first the general equation, then the same equation with the numbers when the sentence uses numbers (e.g. `t=\\frac{\\bar d}{s_{\\bar d}}` then `t=\\frac{0.2020}{0.03112}=6.491`).
- The wording reads as teaching on its own and points to the equation naturally ("The statistic divides the mean difference by its standard error." then the equation), never "as shown below" or "the equation is".
Fields this applies to: `core`, `recognize`, `ideas[].points`, `table.how`, `traps`, `recall[].a` (`recall[].q` stays a string). `steps` and `formulas` are unchanged.
All earlier writing rules still apply to `text`.
