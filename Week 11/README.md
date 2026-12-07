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

## 3. What is still needed: Eval's own run

`run_kit/` (also `eval_run_kit_1207.zip`): a standard-library runner and 197 questions (Gold Set v2.2 plus the 42
wording-test questions) for the Agents team to run on their machine against three servers: baseline retrieval, candidate
retrieval, candidate Full mode. Returned files go to `private/returns/` (git-ignored), then:

    python scripts/flatten_agent_run.py --run private/returns/<name>.jsonl
    cd "../Week 8" && python scripts/grade_agent_run.py --responses "../Week 11/private/returns/<name>.gold.jsonl" --tag <name>

The pipeline was tested end to end on the Agent API in mock mode (197 requests, 155 graded). Mock results are not reported.

Not done: the new gold set on the 213 shared filings with new GraphRAG questions (meeting notes 12/04). Eval has no list
of those filings and no access to the graph to verify answers, so it cannot be built and checked before 12/10.

## 4. Slide 9 draft (Accuracy). Every number is from a run named in this repo; `[X]` = not measured yet

**Headline:** Retrieval is accurate and sourced. The system declines when it should. Written answers are the weak step,
and prepared questions work better than free wording.

| Part | Result | Source |
|---|---|---|
| RAG, sealed questions it never saw | numbers 28/30 and 5/6; every point of a text answer 17/18 (final version); 11/11 unanswerable declined | Week 10, holdout A and B |
| RAG, 250 fresh number questions from XBRL | 131/150 on corpus companies; 76/100 on other companies | Week 10, sets B and C2 |
| RAG, questions that must be declined | 51/51 declined, 0 invented | Week 10, set E |
| Structured search (GraphRAG) | right fact in the top 10 for 66 of 94 number questions, top 50 for 77 | Week 10, 20-filing store |
| GraphRAG use cases, through the Agent | 6 of 6 demo questions return complete aggregates with SEC links (Agents' run, recounted by Eval) | section 2 |
| GraphRAG use cases, Eval's own score | [X]: no graph access; new questions not built | section 3 |
| Full system, tests | 261/261 offline tests, re-run by Eval | section 1 |
| Full system, written answers | Cloud growth: 1 of 3 passed the validator; free text: 4/12 in retrieval mode, 1/12 with answers (Agents' run) | section 2 |
| Full system, reworded demo questions | 0 of 30 reach the intended use case | section 1 |
| Full system on Eval's 155 questions | [X]: run kit sent 12/07 | section 3 |

Speaker note: the three retrieval methods were scored on different corpora (RAG on its own index, structured search on
20 filings), so the rows are not a ranking.

## 5. Files

| File | What |
|---|---|
| `scripts/agents_offline_checks.py`, `results/agents_offline_baseline.json`, `agents_offline_candidate.json` | section 1 |
| `data/usecase_paraphrases.json` | the 6 demo questions and 30 rewordings |
| `scripts/rescore_agents_records.py`, `results/agents_package_records.json` | section 2 (counts only) |
| `run_kit/`, `eval_run_kit_1207.zip`, `scripts/flatten_agent_run.py` | section 3 |
| `COMMS_W11.md` | draft reply to the Agents team (not sent) |
| `tests/test_week11.py` | 3 tests |
| `private/` (git-ignored) | the Agents' package and, later, returned runs |
