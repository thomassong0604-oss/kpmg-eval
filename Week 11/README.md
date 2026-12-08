# Week 11 (12/07): the Agents' final candidate, and slide 9 of the 12/10 deck

Branch `post-freeze-rerun-1202`. The Agents team published its final candidate on 12/06 and sent an evaluation package
(startup scripts, its own response records, known limits). This folder holds what Eval could check today, what is still
needed, and the draft content of slide 9 (Accuracy).

| Build | Agent commit | Pinned with |
|---|---|---|
| Baseline ("published fallback", retrieval only) | `ebcfa34` | RAG `68c8913`, Full233 index `3abed1490b13`, GraphRAG `0588b85` per the handoff file |
| Candidate | `2f0b72f` | RAG `68c8913`, Full233 index `3abed1490b13`, GraphRAG `2393729` |

## 1. What Eval could and could not run

The package has no index, fact store, graph access or LLM key (by design), and Eval's workspace cannot reach Neo4j or
OpenAI. So **Eval has not run the full system yet.** Done today, on both builds:

| Check | Baseline `ebcfa34` | Candidate `2f0b72f` |
|---|---|---|
| Offline tests, re-run by Eval with the pinned RAG and GraphRAG code | 230/230 | 261/261 |
| Demo use-case questions recognized in the exact preset wording | 4 of 6 | 6 of 6 |
| The same sentence with other companies | 4 of 6 | 6 of 6 |
| The same question reworded (5 natural rewordings each) | 0 of 30 | 0 of 30 |

`scripts/agents_offline_checks.py` → `results/agents_offline_<build>.json`; rewordings in `data/usecase_paraphrases.json`.

- **The four GraphRAG use cases are reached only by the exact sentence.** `agent/graphrag_usecases.py` matches the whole
  question against fixed templates. "Compare **the** primary risk themes **of** Microsoft and Apple in FY2025" is not
  recognized and goes to ordinary search. The Agents' own free-text test shows the same on the live system (their
  `paraphrase-1` and `graph-3`). This matters for typed follow-ups in the live demo.
- **Gold Set v2.2 through the routing rule only** (no retrieval, rule-based parsing): of 143 answerable questions the rule
  sends 57 to structured search, 77 to text search (18 of them marked as an unsupported calculation and 2 as an
  unsupported relationship, so no answer is intended), 8 to graph claim search, and asks for a fiscal year once. None of
  the 9 relationship questions reaches a use case. This predicts routes; it is not an accuracy score.

## 2. The Agents' own records, recounted

`python -I scripts/rescore_agents_records.py --package private/agents_final_candidate_1206` → `results/agents_package_records.json`.
These are runs by the Agents team; Eval recounted the raw lines and checked what the records allow.

| Their run | What the records show |
|---|---|
| 8 demo presets, retrieval mode (LLM off) | 8 of 8 as intended: 6 graph aggregates marked complete, 1 text search with evidence, 1 correct refusal (Intel, not in the corpus). 7 of 7 answers carry sec.gov links. No written answer in this mode. |
| 6 presets, Full mode, first batch | 1 answer written by the LLM (Cloud growth), 4 rule-built graph summaries, 1 refusal, 0 errors |
| Latest batch: Cloud growth asked 3 times | 1 written answer passed the validator, 2 fell back to evidence only |
| The one written answer | all 8 figures in it are in the evidence retrieved for that question; segment revenue matches gold EV1-017 (USD 34,681 million) |
| 12 free-text questions, retrieval mode | Agents' strict score 4/12. Route as expected 9/12; 2 graph aggregates failed; 4 of 6 dated questions return evidence only from the period asked. |
| 12 free-text questions, Full mode | Agents' strict score 1/12, and that one is a rule-built graph timeline. No LLM-written answer got through: 3 rejected by the validator, 5 never reached the answer step. |

- Eval's recount agrees with the Agents' verdicts: every pass has the expected route and a success status, and they are
  stricter than the records alone (`vector-1` is clean on route, status and period; they failed it on content).
- The free-text records carry no evidence text, so content verdicts cannot be re-checked by Eval.
- The validator is strict by design: per the Agents' notes it rejects an answer that restates USD 7.9 billion as
  USD 7,930 million. The cost is that most questions end without a written answer.

## 3. The run kit (returned 12/07, scored in section 4)

`run_kit/` (also `eval_run_kit_1207.zip`): a standard-library runner and 197 questions (Gold Set v2.2 plus the 42
wording-test questions) for the Agents team to run on their machine against three servers: baseline retrieval, candidate
retrieval, candidate Full mode. Returned files go to `private/returns/` (git-ignored), then:

    python scripts/flatten_agent_run.py --run private/returns/<name>.jsonl
    cd "../Week 8" && python scripts/grade_agent_run.py --responses "../Week 11/private/returns/<name>.gold.jsonl" --tag <name>

The pipeline was tested end to end on the Agent API in mock mode (197 requests, 155 graded). Mock results are not reported.

Not done: the new gold set on the 213 shared filings with new GraphRAG questions (meeting notes 12/04). Eval has no list
of those filings and no access to the graph to verify answers, so it cannot be built and checked before 12/10.

## 4. Gold scoring of the Agents' three runs (12/08)

The Agents team ran the kit unchanged (question file and runner are byte-identical to ours; their package's 51 checksums
verify) and returned 3 x 197 responses. `python scripts/score_agents_runs.py --returns private/returns` →
`results/agents_runs_1207.json`, `_per_question.csv`. One run per configuration, so no run-to-run spread is known.

**Their counts all reproduce from the raw lines:** status 158 / 157 / 116 of 197; Full mode 17 validated answers, 80
evidence only, 19 other, 61 no evidence, 20 errors; the failure table (69+5, 9+6, 2+6, 0+3); the 61 no-evidence split
(24 / 11 / 9 / 8 / 4 / 5); 26 of 61 were SUCCESS in retrieval mode; tool choice differs on 23, tool used on 5.

**What the API status hides.** SUCCESS means the request ran, not that it answered: in retrieval mode 109 of the 115
"successful" answerable questions carry evidence and no answer. And on the questions that have no answer in the filings,
SUCCESS is the wrong outcome. So the status rate over 197 mixed questions is not an accuracy figure.

### 143 answerable gold questions

| | Baseline retrieval `ebcfa34` | Candidate retrieval `2f0b72f` | Candidate Full `2f0b72f` |
|---|---|---|---|
| Needed evidence in what was returned (136 checkable) | 85 (62.5%) | 85 (62.5%) | 83 (78 with status SUCCESS) |
| ... number questions (94) | 69 (73%) | 69 (73%) | 68 |
| ... text questions (42) | 16 (38%) | 16 (38%) | 15 |
| A returned excerpt is from the gold filing (143) | 106 (74%) | 106 (74%) | 107 (75%) |
| Written answer | 6 | 6 | 15 |
| ... correct on what was asked | 1 | 1 | **9 of 143 (6.3%, 95% CI 3.3 to 11.5%)** |
| ... wrong | 5 | 5 | 5 (+1 half right) |
| Evidence only, no answer | 109 | 109 | 78 (65 with the needed evidence) |
| Declined | 28 | 28 | 40 |
| Error | 0 | 0 | 10 |

- **Baseline and candidate are identical on all 155 gold questions** (status and evidence). The candidate's changes show
  only in the preset use cases.
- **Answers written by the model and passed by the validator are reliable:** 9 on answerable questions, 8 correct and
  1 half right (EV3-008 misses that the cover-page metadata disagrees), none wrong. The validator's strictness works.
- **All 5 wrong answers come from one rule-built calculator** (`agent/calculator.py`). It answers six different Microsoft
  questions with the same sentence, "MSFT revenue grew 18.3% year over year, from 70,066 to 82,886". That is right for
  one (GSv0-MSFT-013). For nine-month growth (17.80%), six-month growth (17.55%), Azure growth (40%), Intelligent
  Cloud's share (61.86%) and More Personal Computing it is a wrong answer returned with status SUCCESS, in all three runs.
- **Full mode loses little evidence and many answers:** of the 85 questions with the needed evidence in retrieval mode,
  83 still have it in Full mode. Of the 78 evidence-only responses, 68 were answers the validator rejected, 6 never got
  a reply from the model and 4 were held back because they need a calculation.
- Grades for every answered question, with reasons: `data/answer_grades_candidate_full.json`.

### 11 questions with no answer in the filings

| | Baseline retrieval | Candidate retrieval | Candidate Full |
|---|---|---|---|
| Declined | 5 of 11 | 5 of 11 | **11 of 11** |
| Returned evidence as SUCCESS | 6 | 6 | 0 |
| Wrote an answer | 0 | 0 | 0 |

One gold label is left out as stale: EV1-065 asks for Microsoft's revenue for the quarter ended 2026-09-30, which our
20-filing gold set marks as outside the corpus. The Agents' 233-filing corpus holds that 10-Q (filed 2026-10-28) and
the answer, USD 92,279 million, is printed in the cited evidence. That is our set's limit, not their error.

### Wording test, live

| | Baseline | Candidate retrieval | Candidate Full |
|---|---|---|---|
| Exact preset reaches the use case / completes (6) | 4 / 3 | 6 / 4 | 6 / 5 |
| Same sentence, other companies (6) | 4 / 2 | 6 / 4 | 6 / 4 |
| Reworded (30) reaches the use case | 0 | 0 | 0 |

The live runs confirm the offline result of section 1. The exact peer-risk preset ("Compare primary risk themes for
Microsoft and Apple in FY2025.") returned an error in all three runs, as it did in the Agents' final demo gate.

### Limits

- One run each. The Agents' own repeats show the same question can pass or fall back between runs.
- Gold Set v2.2 was written for 20 filings; the system searched 233. Dated number questions are safe (the figure is
  matched). Undated text questions may have a newer valid answer, so the text-evidence rate may be understated.
- Evidence is matched by the gold figure or gold phrases in the returned text, not judged for relevance.
- Token and cost figures (851,938 input tokens, USD 0.268) are the Agents' report; the responses only carry part of them.
- The experiments' test counts (296/296, 308/308) are on commits Eval did not run.

## 4b. Review of the Agents' Evaluation slide (12/08)

Every number on it is right: 591 requests, 261/261, 158 / 157 / 116 of 197 and the percentages, 17 / 80 / 19 / 61 / 20.
The problems are what the numbers are taken to mean.

| On the slide | Issue | Suggested change |
|---|---|---|
| Title "Accuracy" | Nothing on the slide measures accuracy; the slide says so itself in the banner | Use the gold scores below |
| "API SUCCESS rates" bars | Mixes 143 answerable, 12 unanswerable and 42 stress questions. A higher bar is not better: Full mode's lower rate partly comes from declining all 11 unanswerable questions (retrieval mode 5) | Replace with outcomes on the 143 answerable questions |
| Baseline 80.2% vs candidate 79.7% | The two are identical on every gold question; the one-request gap is in the presets | Drop the baseline bar |
| "Retrieval works" | Needed evidence is returned for 62.5%: 73% on numbers, 38% on text | "Finds the needed evidence for about 6 in 10 questions" |
| "17 internally validated generated answers" | 10 are on gold questions (8 correct, 1 half right, 1 on a stale gold label); 7 are on reworded demo questions and were not graded against a key | Report the graded 9 of 143 |
| "Other SUCCESS 19" | Holds the 5 wrong answers: 6 fixed revenue sentences, 9 graph summaries, 4 with no answer | Show wrong answers as their own category |
| "Gold-answer scoring is pending" | Done | Remove |

## 4c. Slide 9, proposed copy. Every number is from `results/agents_runs_1207.json`

**Accuracy**
**Finds the needed evidence for 6 in 10 questions and declines when it should. A correct written answer is still rare.**

155 gold questions, candidate `2f0b72f`, one run per mode · 261/261 offline tests

| Evidence, retrieval mode (143 answerable) | |
|---|---|
| Needed evidence returned | 85 of 136 (63%) |
| ... number questions | 69 of 94 (73%) |
| ... text questions | 16 of 42 (38%) |
| Right filing among the excerpts | 106 of 143 (74%) |

| Answers, Full mode (143 answerable) | |
|---|---|
| Correct written answer | 9 |
| Half right | 1 |
| Wrong answer | 5 |
| Evidence shown, no answer | 78 |
| Declined | 40 |
| Error | 10 |

- Model-written answers that pass validation: 8 of 9 correct, none wrong.
- All 5 wrong answers are one fixed revenue sentence reused for other questions.
- Questions with no answer in the filings: 11 of 11 declined in Full mode.
- Reworded demo questions that reach their graph use case: 0 of 30.

**Analysts still need to review answers before use.** Next: fix the revenue calculator, bind each claim to its period,
route reworded questions to the graph use cases.

Footnote: Gold Set v2.2 was written for 20 filings; the system searched 233. One question dropped as out of date.

## 5. Files

| File | What |
|---|---|
| `scripts/agents_offline_checks.py`, `results/agents_offline_baseline.json`, `agents_offline_candidate.json` | section 1 |
| `data/usecase_paraphrases.json` | the 6 demo questions and 30 rewordings |
| `scripts/rescore_agents_records.py`, `results/agents_package_records.json` | section 2 (counts only) |
| `run_kit/`, `eval_run_kit_1207.zip`, `scripts/flatten_agent_run.py` | section 3 |
| `scripts/score_agents_runs.py`, `results/agents_runs_1207.json`, `_per_question.csv`, `data/answer_grades_candidate_full.json` | sections 4 to 4c |
| `COMMS_W11.md` | draft replies to the Agents team (not sent) |
| `tests/test_week11.py` | 5 tests |
| `private/` (git-ignored) | the Agents' package and, later, returned runs |
