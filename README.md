# kpmg-eval — Evaluation & Testing workstream (KPMG × Columbia QMSS)

**Final version: tag `final-2026-11-30`, which is the last commit on `main` dated 2026-11-30 (code freeze).** After the freeze only bug fixes go to `main`.

## What this part does and how it connects

Evaluation & Testing measures whether the other teams' systems answer questions about SEC 10-K and 10-Q filings correctly. It owns the
gold questions, the graders, the sealed test sets and the official scores. It does not answer questions itself.

| Team | What we take from them (input) | What we give back (output) |
|---|---|---|
| Data | The ten companies' filings and XBRL facts (their database, pinned snapshot); the round-1 chunk export | Filing-list and fact checks; the gold set built on their facts |
| RAG | AnswerBlocks (`answer_blocks.jsonl`) and per-question logs for each run; metric rows for the objective sets | Official scores: development set, holdout batches A and B, objective sets A, B, C2, messy wording (D), abstention (E); judge and hand-label checks |
| GraphRAG | Their retrieval code at a pinned commit; the live graph (read-only) | Side-by-side retrieval scores against RAG, graph inventory, per-question score files |
| Agents | API contract v0.2; their filter extractor as one arm of RAG's experiment | Answer / clarify / abstain / block policy, routing evaluation, expected routes in the gold set |
| UI | Nothing received (no address or selectors) | A browser smoke-test scaffold, tested on a mock page only |

The interface for a system under test is one JSON line per question: `qid` (or `vid` / `sid` for the suites), `answered`, `answer_text`,
`value`, `value_text`, `unit`, `period_end`, `citations[{id, accession, section}]`.

## Install and run from scratch

Python 3.11 or later (run here on 3.13). Each week folder is self-contained; Week 8 holds the library everything later imports.

```bash
git clone https://github.com/thomassong0604-oss/kpmg-eval && cd kpmg-eval
git checkout final-2026-11-30        # or the last commit on main dated 2026-11-30
python3 -m venv .venv && source .venv/bin/activate
pip install -r "Week 8/requirements.txt"

cd "Week 8"
bash scripts/fetch_upstream.sh        # clones the other teams' public repos at the pinned commits (needs network)
python -m pytest tests -q             # 100 passed, 1 skipped
./scripts/run_all.sh                  # rebuilds Week 8's results from the data in the folder, about 1 minute

cd "../Week 9"  && python -m pytest tests -q     # 6 passed
cd "../Week 10" && python -m pytest tests -q     # 11 passed (checks on the published result files)
```

Scoring a new run of a system (the common case):

```bash
cd "Week 8"  && python scripts/grade_answer_blocks.py --help        # development set (Gold Set v2.2)
cd "Week 9"  && python scripts/grade_suite_answers.py --suite messy --answers <answer_blocks.jsonl> --tag <name>
cd "Week 10" && python scripts/score_objective_set.py --set A --returns <folder with RAG's returned files>
```

Scripts that read a `private/` folder need the files listed under "What must be downloaded"; without them they stop with a file-not-found error.
Every published number is in a `results/` file next to the script that produced it.

## Environment variables (names only)

| Variable | Needed for |
|---|---|
| `MSFT_FACT_DB_PATH` | GraphRAG structured arm (`Week 8/scripts/run_graphrag_round1.py`); defaults to the store in `Week 8/upstream/` |
| `SBS_STORE`, `SBS_TAG` | Side-by-side run against another fact store (`Week 8/scripts/run_side_by_side.py`) |
| `NEO4J_URI`, `NEO4J_USERNAME`, `NEO4J_PASSWORD`, `NEO4J_DATABASE` | GraphRAG graph arm against the live graph |
| `OPENAI_API_KEY` | Only `Week 8/scripts/run_narrative_judge.py` (the LLM judge); nothing else calls an API |
| `SEC_USER_AGENT` | Only the scripts that re-read facts from SEC EDGAR |

None is needed for the tests or for `run_all.sh`. No key, password or credential is in this repository.

## Versions this work depends on

| Team | Repository | Version scored or used |
|---|---|---|
| RAG | `Rachel-xs/KPMG_RAG` | `final_v1` = tag at 03a9220, `final_v2` = 789bf81; runs at main 0685fd4 (holdout A), 69198ee (holdout B), bee59dc (Set A), 71b476a (Set B), 5fbc9a0 (Set C2), 789bf81 (sets D and E); objective-set builder at 6b7d53b; Week 8 retrieval code at 5bfafeb |
| GraphRAG | `ZiyiClaudiaWang/KPMG-GraphRAG` | a1e7cf7 (last re-score, 11/13); 21f0795 and c21fe89 for the Week 8 side-by-side |
| Data | `michaelliruoxi/data_engineering_kpmg` | 7040b8a; database snapshot of 11/03 for the gold set; metric rows pulled 11/16 |
| Agents | `yz5405/kpmg-agentic-backbone` | API contract v0.2; extractor d89208c (inside RAG's experiment only) |

Indexes: frozen round-1 index 7a7ad9801f86 (20 filings, 3,736 chunks); full index 37c4eb2f1628 (645 filings, 102,760 chunks). Gold Set v2.2: hash 416304a91b4aa400.
Python packages as run: numpy 2.5, pandas 3.0, duckdb 2.0, matplotlib 3.11, beautifulsoup4 4.15, python-pptx 1.0, pytest 9.1 (`requirements.txt` is unpinned).

## What must be downloaded (not on GitHub)

Nothing large is in the repository (22 MB in total). The files below are other teams' exports or sealed test material, kept out of
this public repository on purpose. They go into the git-ignored `private/` folder of the week named. **Shared Drive link: [X — to be added by the Eval lead].**

| File | Size | From | Put it in | Needed by |
|---|---|---|---|---|
| `chunks_C1.jsonl` (round-1 chunk export) | 23.9 MB (1.9 MB zipped) | Data / RAG | `Week 8/private/` | citation checks in every scorer |
| `corpus_facts_postgres.duckdb` (fact store) | 46.1 MB (3.1 MB gzipped) | Data | `Week 8/private/` | holdout builders, side-by-side on the ten companies |
| `metric_rows.json` (11/16 pull, SHA-256 7c7bb541…8496) | 15.0 MB | RAG | `Week 10/private/xbrl/in/` | objective sets A and C2 |
| RAG's returned runs (holdout A and B, sets A, B, C2, D, E, query-rewrite arms, hand labels) | under 1 MB each | RAG | `Week 10/private/…` | the Week 10 scorers |
| `holdout_A.jsonl`, `holdout_B.jsonl`, the two seeds, narrative verdict files | under 1 MB | Eval lead | `Week 9/private/`, `Week 10/private/` | holdout and objective-set scoring |

## Known issues and open items

Not finished, not tested, or weaker than it looks. Anything here goes to future work.

1. **Results that depend on `private/` files cannot be rebuilt from this repository alone.** The tests for Weeks 9 and 10 check the published result files for consistency; they do not re-run the scoring.
2. **The narrative judge was not run by Eval through an API.** Our verdicts were produced by Claude inside a working session, because the workspace could not reach the OpenAI API. RAG ran our judge script with gpt-6-sol. Against RAG's hand labels our judge over-credited 3 of 100 points.
3. **Eval never did its own hand labels.** All human labels (126 development points, 75 holdout points) come from RAG members rating RAG's system. The 87-point labelling planned for 11/21 was not done.
4. **Agents was never evaluated end to end.** No run against the Agents API exists; only the routing policy, expected routes and one extractor arm inside RAG's experiment.
5. **GraphRAG's final version was not scored.** The last scores are for commit a1e7cf7 (11/13). The graph-arm re-run on Gold Set v2.2 with score files was not done.
6. **The UI was not tested.** The browser smoke test ran only against a mock page.
7. **Cost and latency are RAG's own logs**, not measured independently by Eval.
8. **The two seeds for objective sets A and C2 are not published yet.** Both seed files reached RAG by mistake (disclosed by RAG, recorded in the manifests); the first Set C was retired for that reason.
9. **Known defects in test questions**, all reported next to the scores and left unchanged after the runs: HA-034 (a required point the question does not ask for), HB-004 (question says revenue fell; only true currency-neutral), objective sets (a question says "net income" where the gold cell is the "attributable to the company" line: all 7 wrong values on A, B and C2).
10. **Sets D and E were run before RAG's index persistence fix.** The re-run on the fixed index differs on 5 of 264 number questions.
11. **Small samples.** Holdout A has 30 number questions and batch B 6; set C2 and set B differ in mix, so the 11-point gap between them is an indication.
12. **One filing is missing from round 1** (NetApp's 10-Q), so 3 development questions cannot be answered and are counted separately.
13. **Week folders repeat code and data** (each week is a self-contained snapshot). Week 8 is the library to use; Weeks 4 to 7 are history.
14. **Requirements are unpinned**, and the from-scratch steps above were checked on Linux with Python 3.13 only.

## Weekly folders

| Folder | Contents |
|---|---|
| [`Week 4/`](Week%204/) | Metric library, benchmark v0, test harness, results and charts ([README](Week%204/README.md)) |
| [`Week 5/`](Week%205/) | Gold Set v1 (100 questions shared with RAG/GraphRAG), RAG's real retriever scored on the real 10-Q, end-to-end floor, 5 new metrics ([README](Week%205/README.md)) |
| [`Week 6/`](Week%206/) | Data's 10 companies (139-question round-1 set, facts read twice from SEC), GraphRAG wiring + XBRL-dimension fix, RAG anchor review, provenance/version keys, relationship draft ([README](Week%206/README.md)) |
| [`Week 7/`](Week%207/) | Gold Set v2 on Data's ten companies only (155 questions, pinned to the 11/03 DB snapshot), filing-list match, Exhibit 21 relationship questions, answer/clarify/abstain/block rules and routing evaluation for Agents, RAG anchor fixes, fixed-reader adapter ([README](Week%207/README.md)) |
| [`Week 8/`](Week%208/) | RAG vs GraphRAG side by side on the same filing with each team's own code, where each does better (incl. Exhibit 21 traversal), routing chart and unneeded-call definition, demo routing examples, typo and messy-wording suite, RAG's end-to-end round 1 graded, Gold Set v2.2, narrative judge; after 11/12: GraphRAG re-scored after its ranking changes ([README](Week%208/README.md)) |
| [`Week 9/`](Week%209/) | RAG's two narrative runs (final_v1 and a retrieval variant) scored with the judge on the same 38 questions; holdout batch A for RAG's frozen `final_v1`, sealed, with its SHA-256 published ([README](Week%209/README.md)) |
| [`Week 10/`](Week%2010/) | Both sealed-holdout scores: RAG's frozen `final_v1` on batch A (numeric 28/30) and `final_v2` on batch B (narrative 17/18), with citations, cost and latency; RAG's six filter-extraction arms on the messy-wording suite, paired with the clean questions; both narrative judges checked against RAG's 126 hand labels, and the holdout narrative scores confirmed by RAG's two-rater human review (75 of 75 points); XBRL objective sets A and C built with a private seed, checked and sealed (Set C drawn again on 11/26); Set A scored on the frozen index (0.867 with gold filters, 0.753 with the pre-check) and the same questions as Set B on the 645-filing index (0.873 and 0.767; no loss from the larger index) and Set C2 on 100 other companies (0.760 and 0.750); RAG's pre-registered 11/17 runs of the messy-wording set (0.788 with no filters) and the abstention set (51/51 declined, 5/5 false premises corrected) ([README](Week%2010/README.md)) |

**Current gold set:** Gold Set v2.2 (155 questions, ten companies, 21 filings; v2's questions and answers with corrected anchors (v2.1, 11/9) and the grading fixes from RAG's end-to-end round 1 (v2.2, 11/11)), see [`Week 8/GOLD_SET_V2.md`](Week%208/GOLD_SET_V2.md). Gold Set v1 (100 questions) stays frozen in every week folder.

**Slides:** each week's Eval slides (pptx and PDF) are in `Week N/deck/` (Weeks 6–8). **Check-ins** for the course are in [`Check-ins/`](Check-ins/). The team's **Benchmark & Experimental Protocol** report is in [`Assignments/`](Assignments/). **Messages** sent to other teams start in `Week 8/COMMS_W8.md`.

## What this work demonstrates

I own the Evaluation & Testing workstream: deciding how we know whether a SEC-filings Q&A system is
actually right, building the measurement, and giving KPMG numbers they can act on. Everything under
`kpmg_eval/`, `scripts/`, `tests/` and `data/` is my work. Code under `vendor/` and snapshots under
`upstream/` belong to the Retrieval and GraphRAG teams, kept unchanged and attributed so results reproduce.

| Skill | Where to look |
|---|---|
| **Measurement design** — turning "is this answer good?" into metrics that hold up: numeric accuracy, evidence recall, citation support, abstention, premise checking, routing, graph traversal, robustness to messy wording | [`Week 8/kpmg_eval/metrics/`](Week%208/kpmg_eval/metrics/) — 15 metric modules |
| **Statistical honesty** — Wilson intervals on every rate, bootstrap confidence intervals, and a paired bootstrap when two systems answer the same questions, so a 5-point gap on 40 questions is never reported as a win | [`Week 8/kpmg_eval/stats.py`](Week%208/kpmg_eval/stats.py) |
| **Benchmark construction** — a 155-question gold set (143 answerable) over 21 real filings from ten companies, built from XBRL facts read twice from SEC, versioned v0 → v1 → v2.2 with the reason for every change recorded | [`Week 8/GOLD_SET_V2.md`](Week%208/GOLD_SET_V2.md), [`scripts/build_gold_v2.py`](Week%208/scripts/build_gold_v2.py) |
| **Experiment design** — oracle, refuse-all and no-LLM reference systems to bound what a score means; fault injection; held-out sets; metric-selection runs | [`Week 8/results/scorecard.md`](Week%208/results/scorecard.md), [`scripts/run_fault_injection_v1.py`](Week%208/scripts/run_fault_injection_v1.py) |
| **Data engineering** — SEC EDGAR and XBRL extraction, filing parsing, JSONL pipelines, DuckDB, pinned data snapshots and content-hash version keys stamped on every result | [`scripts/extract_xbrl_facts.py`](Week%208/scripts/extract_xbrl_facts.py), [`kpmg_eval/keys.py`](Week%208/kpmg_eval/keys.py) |
| **Reproducibility and testing** — one command rebuilds every number in a week from the data in its folder; unit tests in every week folder | [`Week 8/scripts/run_all.sh`](Week%208/scripts/run_all.sh), [`Week 8/tests/`](Week%208/tests/) |
| **Working across teams** — written interfaces and decision policies that the Retrieval, GraphRAG and Agents teams build against, so evaluation is agreed up front rather than argued after | [`Week 8/POLICY_answer_clarify_abstain.md`](Week%208/POLICY_answer_clarify_abstain.md), [`Week 8/FOR_TEAMS_W8.md`](Week%208/FOR_TEAMS_W8.md) |
| **Communicating to a client** — weekly slides and check-in notes generated from the results files rather than retyped, so the deck can never drift from the numbers | [`Week 8/scripts/build_deck_w8.py`](Week%208/scripts/build_deck_w8.py), [`Week 8/deck/`](Week%208/deck/), [`Check-ins/`](Check-ins/) |

**Stack:** Python (pandas, numpy, matplotlib, DuckDB, BeautifulSoup/lxml, pytest, python-pptx), JSONL
data pipelines, SEC EDGAR/XBRL, Git. **Domain:** LLM and RAG evaluation, financial filings.

The judgement call this workstream keeps coming back to: a benchmark is only worth the care taken over
its gold answers, and a number is only worth the interval around it. Most of the work here is making
both of those defensible to a client who will act on them.

Each week's folder is self-contained: `cd` into it and follow its README.
