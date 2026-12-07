# Eval run kit for the Agents' server (12/07)

Two files: `run_eval_questions.py` (Python standard library only) and `eval_questions.jsonl` (197 questions: the 155 of
Gold Set v2.2, then 42 wording-test questions, which are your six demo use cases in the exact preset wording, with other
companies, and reworded five ways each).

The script posts `{"query": "<question>"}` to `<url>/query`, one at a time, and saves the full JSON response per question.
It reads no key and no file path and sends nothing anywhere else. It can be stopped and re-run; finished questions are skipped.

## Three runs, please

| Run | Server | Command |
|---|---|---|
| 1. Baseline, retrieval mode | `ebcfa34`, LLM stages off (your 8769 server) | `python run_eval_questions.py --url http://127.0.0.1:8769 --out baseline_retrieval.jsonl` |
| 2. Candidate, retrieval mode | `2f0b72f`, LLM stages off | `python run_eval_questions.py --url http://127.0.0.1:<port> --out candidate_retrieval.jsonl` |
| 3. Candidate, Full mode | `2f0b72f`, both LLM stages on (your bounded server) | `python run_eval_questions.py --url http://127.0.0.1:<port> --out candidate_full.jsonl` |

- Time: 197 requests per run. At the latencies in your records (1 to 12 s) a run takes about 5 to 30 minutes.
- Full mode cost: your usage logs show under USD 0.001 per request, so about USD 0.20 for the run. The usage bound of your
  meter needs room for 197 requests. If that is a problem, `--limit 155` runs the gold questions only.
- `--pause 1` adds a second between questions if the server needs it.

## What to send back

The three `.jsonl` files, to Thomas privately (not GitHub: they hold filing text). Please also tell us the GraphRAG commit
each server was running, and anything that went wrong during a run. We keep the files in a git-ignored folder and publish
counts only.

## How we score them

- Decision: answered on the 143 answerable questions, declined on the 12 without an answer.
- Evidence: the needed figure or text is in the returned evidence; the cited filing is the right one.
- Answers (Full mode): the number matches the gold answer; an `evidence_only` response counts as evidence found and no answer.
- Wording test: whether the reworded demo questions reach the same use case as the preset wording.
