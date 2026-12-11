# BME423 Study Studio · layout, formats, and how to add a MODULE II session

Written 2026-12-10 from the live site, the README, the specs and commits 77a309a (Sessions 23–24),
c6543f5 (neuroscience), 2fafac2 (course-style practice), dec79f8 (Order to memorize examples),
3a6ac52 and bddf379 (Learn / What to know layouts). Paths are relative to `bme423/`.

## 1. Screens

Top: course switcher, module buttons (Course overview, Module I · Midterm, Module II · Second half;
the shared Module III button is hidden by `studio-fixes.js`). Header: study timer, Hypothesis wording
selector (V1 original, V2 contextual sentences, default V2). MODULE II pages have the `m2-flow.js` bar
(‹ dropdown ›, "Open things · On this page / On their own page").

MODULE II · Current workspace (all read the data files, so a new session joins automatically):
| Screen | What it shows per session |
|---|---|
| Start & current coverage | session cards with slide / case / question counts, current collection |
| Animations · step by step | both video kinds by session (`m2-videos.js`) |
| Neuroscience questions | 20 cases + 20 quiz per session, plus the Module I Exam 1 format set |
| Plain concepts · lecture by lecture | Version E topics; S-chips; tier tag ("Module II · Homework 3" / "after Homework 3") |
| Order to memorize · by lecture | problem types as steps (4 views) with one worked example under each step |
| Learn these methods | one method at a time (dropdown 1..41, Prev/Next): teaching, 1 match setup, 2 worked example, 3 practise, Before moving on |
| What to know by the end | per method: spot it, shorter method, equations, order of a full answer, self-check question, Mark read |
| Must know · core review | every slide with `core: true` |
| Combined notes | every slide's teaching, by session |
| Worked examples / Practice problems | all cases, filtered by method |
| Lecture quizzes | 50 drawn per session from its pool (lecture 40 + neuro 20) |
| Current practice test | 100 questions balanced across sessions |
| Formula reference | per method: question type, formulas, symbols, shorter method |
| Missed & uncertain, Statistical tables, Sources & coverage | per session source notes, PDF links |
| Individual collections | Session N: teaching-version selector (Original / E plain / E bold / E questions first), Expand visual + transcript, Lecture quiz, Original PDF, "More problems in the course style", "Neuroscience questions", video strip (Animation / Worked on the board tabs), then every slide: 3 paragraphs, shorter method, Full method / Worked example / Try a problem / Quiz this method, Mark read, Notes, Watch this method, slide image |
| Syllabus · Sessions 17–27 | outline table, Sessions 25–27 shown as upcoming |

MODULE I exam-prep screens with NO MODULE II equivalent yet (candidates for the final layer):
Start & five-day plan (exam date, rules, what to bring), Check understanding (6 written multipart,
60-min timer), If time is short, What he emphasized (quotes from the review transcript), Neuroscience ·
Exam 1 format questions, 90-minute practice exams (Version D papers A and B), Formula shortcuts &
test chooser, Read R output & table values, Homework method map, Four-page notes V1–V8, TI-84 programs.

## 2. Data formats

### Lecture pack `authoring/module2/session{N}.json` (full rules in `SPEC.md`)
`module{id,title,date,count,pdf,pptx,slides[]}`, `methods[]`, `cases[]`, `questions[]`, `sourceNotes[]`.
Session 24 sizes: 27 slides (26 core), 5 methods, 7 cases (5 lecture + 2 original), 40 questions, 8 notes.
- slide: `page,title,topic,paragraphs[3],equations[],symbols,case,subset,core` (+ optional `hypotheses`).
- method: `id (s{N}xxx),title,trigger,pages[],formula[],example,shortcut,paragraphs[2-3],symbols`.
  Title style in Learn these methods is "Question → method" (Sessions 17–19, 21–23). Sessions 20 and 24
  use plain titles; new sessions should use the arrow style.
- case: `id,title,topic,context,unit,table{headers,rows},tasks[],hypotheses{null,alternative,nullWords,
  alternativeWords},symbols,steps[{title,general[],work[],words,tableLookup?}],conclusion,source,lookup{path,
  page,row,column,value,actualDf,approximation},values,module,tolerance,answerName,answer`.
  Step order follows the exam rubric: procedure + null in words, general equation then numbers,
  printed cutoff with df and alpha, decision, conclusion with P.
- question: `id m2-s{N}-q001,module,topic,stem,options[4],correct,why,case,equations[]`, about 60% numeric.

### Plain concepts `authoring/plain_study_content_m2.py` → `LECTURES_M2` list
`{id,tier,title,lead,topics[{title,blocks[{pages[],main,sub[]}]}],questions[{q,a}],memorize[{title,when,
steps[{do,why}]}]}`. Tiers in `plain_study_content.py` TIERS (`m2` Homework 3, `m2b` after Homework 3).
`plain_study.py` rejects colons, semicolons, dashes, "=", arrows, "lecture", "slide", "professor",
"thus/hence/note that", "picture" as a noun, sentences over 32 words. TABLE_STEPS attach class-table
notes to memorize steps by their opening words.

### Order to memorize examples `authoring/memorize_examples/session{N}.json` (`SPEC.md` there)
`{examples[{title (= problem type title),source,prompt,table?,steps[{say,work[]}]}]}`, one per problem
type, step count equal to the type's steps, + `check_session{N}.py`.

### Course-style practice `authoring/module2/practice/session{N}.json` (`PRACTICE_SPEC.md`)
`{cases[10],questions[],notes[]}`; cases use the lecture case format exactly, homework wording with
(i)/(ii)/(iii) tasks and R output pasted into tasks, medical/biology settings. + `check_session{N}.py`.

### Neuroscience `authoring/module2/neuro/` (`NEURO_SPEC.md`, `STYLE_REVIEW.md`)
`ref/session{N}.json` = `{session,methods,cases,sampleQuestions}` cut from the lecture pack, then
`session{N}a.json` and `session{N}b.json` = `{cases[10],questions[10],notes[]}` (ids `n{N}-…`,
`m2-n{N}-qa01`) + `check_session{N}a/b.py`. `exam1.json` = `{exam[30],notes}` with items
`{id,type T1–T7/R1–R5,points,topic,title,paragraphs,figure,table,rOutput,parts,solution[steps],
conclusion,answer{name,value,tolerance},values}`, the model for a final-exam format set.

### Videos (`authoring/videos/VIDEO_SPEC.md`, `BOARD_SPEC.md`)
Animation: `src/videos/S{N}<Method>.tsx` → `media/m2/s{N}-s{N}<method>.{mp4,png,json}`;
json `{id,file,poster,session,method,title,duration,cases{caseId:[video step per case step]},steps[{step,title,start,end}]}`.
Board: one per lecture case, `media/m2b/b-<caseId>.*`, step 1 the question, then one per case step,
then the conclusion; `src/board/viz/_s{N}.tsx`, `viz/s{N}<method>.tsx`, `captions/s{N}.json`, table
crops in `tables.json` via `prep_tables.py`.

## 3. Adding a session, in build order
1. `sources/session{N}.pdf` (+ .pptx), slide images `assets/session{N}/{page}.webp` (Swift PDFKit → cwebp).
2. Lecture pack → `python authoring/build_module2_sessions.py` → `module2-sessions-data.js`.
3. Plain concepts block + tier, TABLE_STEPS entries → `python authoring/plain_study.py` → `plain-study-data.js`.
4. Memorize examples + check script (rebuild plain study again).
5. Practice pack + check → `python3 authoring/build_module2_practice.py` → `module2-practice-data.js`.
6. Neuro ref, packs a/b + checks, style pass → `authoring/build_module2_neuro.py` → `module2-neuro-data.js`.
7. Animations and board videos (one render queue only) → `python3 authoring/build_m2_videos.py` → `m2-videos-data.js`.
8. Bump `?v=` in `index.html`, README section, slide errors listed for Jordan (kept out of teaching).
9. Serve locally (`bme423-site`, port 8423) and click through the collection, Learn, What to know,
   Plain concepts, Order to memorize, a case, both video tabs, a quiz.

## 4. Source files (originals in ~/Downloads)
Homework with solutions: Hwk1_soltns, Hwk2_soltns_v2, Hwk3_soltns, Hwk4_soltns; Exam1_soltns_V1;
HwkGuidelines; Session 23/24 completed exercises; FinalExam_SupplementalQs (+ soltns); Discussion Week 15.
The old `/private/tmp/.../prof/*.txt` copies named in the specs are gone; re-extract text from these PDFs.
Size: the published site is about 415 MB of the 1 GB Pages limit (media 309 MB).
