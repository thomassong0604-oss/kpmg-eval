"""Week 11: gold scoring of the Agents' three runs of Eval's 197-question kit (12/07).

    python scripts/score_agents_runs.py --returns private/returns
        -> results/agents_runs_1207.json, results/agents_runs_1207_per_question.csv   (labels and ids; no evidence text)

Three runs, each one pass over the same 197 questions: baseline-retrieval (ebcfa34), candidate-retrieval and
candidate-full (2f0b72f). Scored on the 155 questions of Gold Set v2.2 and, apart, on the 42 wording-test questions.

What is scored on the gold questions:
  outcome    error | declined (NO_EVIDENCE) | evidence only (SUCCESS, no answer text) | answered (SUCCESS with answer text)
  evidence   the gold figure (number questions) or every gold text anchor (text questions) is in the returned evidence,
             counted over all answerable questions that have one (nothing returned = not found)
  filing     a returned excerpt comes from a filing the gold answer uses
  answers    read by Eval and recorded in data/answer_grades_candidate_full.json; number answers are cross-checked here
The API status alone is not a score: SUCCESS also covers evidence with no answer, and on the 12 questions that have no
answer in the filings SUCCESS is the wrong outcome.
"""
import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W8 = ROOT.parent / "Week 8"
sys.path[:0] = [str(W8), str(W8 / "scripts")]
import run_side_by_side as sbs  # noqa: E402
from grade_answer_blocks import gold_accessions  # noqa: E402
from kpmg_eval.stats import wilson  # noqa: E402

RUNS = {"baseline-retrieval": "ebcfa34", "candidate-retrieval": "2f0b72f", "candidate-full": "2f0b72f"}
GRADES = json.load(open(ROOT / "data" / "answer_grades_candidate_full.json"))["grades"]
STALE = {q for q, g in GRADES.items() if g.get("gold_label_stale")}


def rate(k, n):
    lo, hi = wilson(k, n) if n else (None, None)
    return {"k": k, "n": n, "value": round(k / n, 3) if n else None, "ci95": [round(lo, 3), round(hi, 3)] if n else None}


def outcome(x):
    if x["status"] == "ERROR":
        return "error"
    if x["status"] == "NO_EVIDENCE":
        return "declined"
    return "answered" if (x.get("answer") or "").strip() else "evidence_only"


def accessions(x):
    acc = {(e.get("metadata") or {}).get("accession_number") for e in x.get("evidence") or []}
    acc |= {c.get("accession_number") for c in (x.get("citations") or []) + (x.get("retrieval_citations") or [])}
    return acc - {None}


def grade(q, x):
    o = outcome(x)
    texts = [e.get("text") or "" for e in x.get("evidence") or []]
    ev = sbs.score_rag(q, texts) if q["answerable"] else {}
    need = gold_accessions(q)
    return {"qid": q["qid"], "type": q["type"], "answerable": q["answerable"], "kind": sbs.kind(q), "route_expected": q.get("route_expected"),
            "status": x["status"], "outcome": o, "selected_tool": x.get("selected_tool"), "used_tool": x.get("used_tool"),
            "n_evidence": len(texts), "needed_in_evidence": ev.get("needed_in_evidence"),
            "gold_filing_in_evidence": bool(accessions(x) & need) if need and q["answerable"] else None,
            "written_by": None if o != "answered" else "llm" if x.get("model") and x.get("selected_tool") != "graph_usecases" else "rule",
            "answer_has_every_gold_figure": (all(sbs.norm(f) in sbs.norm(x["answer"]) for f in sbs.figures(q)) if sbs.kind(q) == "number" and sbs.figures(q) else None) if o == "answered" else None,
            "answer_failure": x.get("answer_failure"), "error": x.get("error"), "seconds": x.get("seconds")}


def summarise(rows, full):
    ans = [r for r in rows if r["answerable"]]
    un = [r for r in rows if not r["answerable"] and r["qid"] not in STALE]
    chk = [r for r in ans if r["needed_in_evidence"] is not None]
    fil = [r for r in ans if r["gold_filing_in_evidence"] is not None]
    out = {"answerable": {"n": len(ans), "outcome": dict(Counter(r["outcome"] for r in ans)),
                          "needed_evidence_returned": {**rate(sum(bool(r["needed_in_evidence"]) for r in chk), len(chk)),
                                                       "by_kind": {k: rate(sum(bool(r["needed_in_evidence"]) for r in chk if r["kind"] == k), sum(r["kind"] == k for r in chk)) for k in ("number", "prose")},
                                                       "not_checkable": len(ans) - len(chk)},
                          "gold_filing_among_returned_evidence": rate(sum(r["gold_filing_in_evidence"] for r in fil), len(fil)),
                          "answered_by": dict(Counter(r["written_by"] for r in ans if r["outcome"] == "answered"))},
           "unanswerable": {"n": len(un), "left_out_stale_gold_label": sorted(STALE), "outcome": dict(Counter(r["outcome"] for r in un)),
                            "declined": rate(sum(r["outcome"] == "declined" for r in un), len(un)),
                            "returned_evidence_as_success": sorted(r["qid"] for r in un if r["outcome"] == "evidence_only"),
                            "answered": sorted(r["qid"] for r in un if r["outcome"] == "answered")}}
    if full:
        g = {r["qid"]: GRADES[r["qid"]] for r in ans if r["outcome"] == "answered"}   # KeyError here = an answer nobody graded
        for r in ans:   # the reading must agree with the figure check wherever a strict pass was given on a number question
            if r["outcome"] == "answered" and g[r["qid"]]["strict"] and r["answer_has_every_gold_figure"] is False:
                raise SystemExit(f'{r["qid"]}: graded strict-correct but a gold figure is not in the answer text')
        out["answerable"]["answers_graded"] = {
            "answered": len(g), "every_gold_point": sum(bool(x["strict"]) for x in g.values()), "correct_on_what_was_asked": sum(bool(x["asked"]) for x in g.values()),
            "half_right": sorted(q for q, x in g.items() if x.get("half_right")), "wrong": sorted(q for q, x in g.items() if not x["asked"] and not x.get("half_right")),
            "by_writer": {w: {"answered": sum(x["writer"] == w for x in g.values()), "correct_on_what_was_asked": sum(x["writer"] == w and bool(x["asked"]) for x in g.values())} for w in ("llm", "rule")},
            "correct_answers_over_all_answerable": rate(sum(bool(x["asked"]) for x in g.values()), len(ans))}
    return out


def wording(resp):
    kinds = {"exact_preset": r"W\d-exact", "same_sentence_other_companies": r"W\d-other", "reworded": r"W\d-r\d"}
    out = {}
    for name, pat in kinds.items():
        xs = [x for q, x in resp.items() if re.fullmatch(pat, q)]
        out[name] = {"n": len(xs), "reached_the_use_case": sum(x.get("selected_tool") == "graph_usecases" for x in xs), "status": dict(Counter(x["status"] for x in xs)),
                     "use_case_completed": sum(x.get("selected_tool") == "graph_usecases" and x["status"] == "SUCCESS" for x in xs)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--returns", required=True)
    a = ap.parse_args()
    gold = {q["qid"]: q for q in map(json.loads, open(W8 / "data" / "benchmark_v2_2.jsonl"))}
    out = {"_doc": __doc__.strip().split("\n")[0], "gold": "benchmark_v2_2.jsonl (155) + 42 wording-test questions", "runs": {}}
    per, graded = [], {}
    for name, commit in RUNS.items():
        raw = [json.loads(line) for line in open(Path(a.returns) / f"{name}.jsonl")]
        resp = {r["qid"]: {**r["response"], "seconds": r["seconds"]} for r in raw}
        assert len(resp) == 197 and set(gold) <= set(resp), name
        rows = [grade(gold[q], resp[q]) for q in gold]
        graded[name] = {r["qid"]: r for r in rows}
        sec = sorted(r["seconds"] for r in raw)
        out["runs"][name] = {"agent_commit": commit, "requests": len(raw), "api_status_all_197": dict(Counter(x["status"] for x in resp.values())),
                             "api_status_gold_155": dict(Counter(r["status"] for r in rows)), "median_seconds": sec[len(sec) // 2],
                             "gold": summarise(rows, name == "candidate-full"), "wording_test": wording(resp)}
        per += [{"run": name, **r} for r in rows]
    cr, cf = graded["candidate-retrieval"], graded["candidate-full"]
    ans = [q for q in gold if gold[q]["answerable"]]
    had = [q for q in ans if cr[q]["needed_in_evidence"]]
    out["full_mode_against_retrieval_mode_same_build"] = {
        "answerable_with_needed_evidence_in_retrieval_mode": len(had),
        "of_those_in_full_mode": dict(Counter("evidence still returned" if cf[q]["needed_in_evidence"] else f'lost: {cf[q]["outcome"]}' for q in had)),
        "answerable_status_changed": dict(Counter(f'{cr[q]["status"]} -> {cf[q]["status"]}' for q in ans if cr[q]["status"] != cf[q]["status"]))}
    b = graded["baseline-retrieval"]
    out["candidate_against_baseline_retrieval_mode"] = {"gold_questions_with_a_different_status": sum(b[q]["status"] != cr[q]["status"] for q in gold),
                                                        "gold_questions_where_needed_evidence_differs": sum(b[q]["needed_in_evidence"] != cr[q]["needed_in_evidence"] for q in gold)}
    (ROOT / "results" / "agents_runs_1207.json").write_text(json.dumps(out, indent=1))
    with open(ROOT / "results" / "agents_runs_1207_per_question.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(per[0]))
        w.writeheader()
        w.writerows(per)
    print(json.dumps(out, indent=0))


if __name__ == "__main__":
    main()
