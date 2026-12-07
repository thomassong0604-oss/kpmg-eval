"""Week 11: what the response records in the Agents' evaluation package (12/06) show, counted by Eval.

    python -I scripts/rescore_agents_records.py --package private/agents_final_candidate_1206
        -> results/agents_package_records.json   (counts only; no evidence text)

The package holds the Agents' own runs, not a run by Eval. This script recounts them from the raw lines and checks the
parts that can be checked from the records: route against the expected route, status, whether returned evidence is from
the period asked, whether each figure in a generated answer appears in the evidence returned with it, and LLM calls.
The free-text records carry no evidence text, so verdicts that depend on reading the excerpts cannot be re-checked.
"""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GOLD = ROOT.parent / "Week 8" / "data" / "benchmark_v2_2.jsonl"
load = lambda p: [json.loads(line) for line in open(p) if line.strip()]  # noqa: E731
THEIR_VERDICT = {"retrieval": {"graph-4", "structured-1", "structured-2", "paraphrase-2"}, "full": {"graph-4"}}


def asked_period(q):
    m = re.search(r"(?:ended|ending|as of)\s+([A-Z][a-z]+ \d{1,2}, \d{4})", q, re.I)
    if not m:
        return None
    import datetime
    return datetime.datetime.strptime(m.group(1), "%B %d, %Y").date().isoformat()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--package", required=True)
    a = ap.parse_args()
    P = Path(a.package)
    out = {"_doc": __doc__.strip().split("\n")[0], "source": "the Agents' own records in KPMG_EVALUATION_FINAL_CANDIDATE.zip; recounted by Eval, not re-run"}

    # 1. the eight preset questions, retrieval mode
    pres = load(P / "cross-team-candidate-browser-final.jsonl")
    out["presets_retrieval_mode"] = {
        "questions": len(pres), "http_200": sum(r["http"] == 200 for r in pres), "by_route": dict(Counter(r["tool"] for r in pres)),
        "answered_with_sec_links": sum(r["status"] == "SUCCESS" and bool(r["links"]) and all("sec.gov" in u for u in r["links"]) for r in pres),
        "declined_as_expected": [r["id"] for r in pres if r["status"] == "NO_EVIDENCE" and r["tool"] == "direct_reply"],
        "graph_aggregates_marked_complete": sum(all(x.get("complete") for x in r.get("aggregates") or [None] if x) and bool(r.get("aggregates")) for r in pres),
        "has_generated_answer": 0, "note": "LLM stages were off: graph questions return a rule-built summary, the vector question returns excerpts only"}

    # 2. presets in Full mode: two batches
    def full_batch(name):
        rows = load(P / name)
        gen = [r for r in rows if r.get("llm_calls") and r.get("answer") and r.get("answer_mode") != "evidence_only" and r["route"] not in ("graph_usecases", "direct_reply")]
        return rows, {"requests": len(rows), "by_route": dict(Counter(r["route"] for r in rows)),
                      "llm_written_answers": len(gen), "evidence_only_after_rejected_answer": sum(r.get("answer_mode") == "evidence_only" for r in rows),
                      "rule_built_graph_summaries": sum(r["route"] == "graph_usecases" and r["status"] == "SUCCESS" for r in rows),
                      "declined": sum(r["route"] == "direct_reply" for r in rows), "errors": sum(r["status"] == "ERROR" for r in rows),
                      "median_browser_ms": sorted(r["browser_ms"] for r in rows)[len(rows) // 2]}
    comp_rows, comp = full_batch("comparative-final-browser.jsonl")
    fb_rows, fb = full_batch("fallback-final-browser.jsonl")
    cloud = [r for r in fb_rows if r["route"] == "vector"]
    fb["cloud_growth_repeats"] = {"requests": len(cloud), "llm_answer_passed_validation": sum(bool(r.get("answer")) for r in cloud),
                                  "evidence_only": sum(r.get("answer_mode") == "evidence_only" for r in cloud)}
    out["presets_full_mode_first_batch"] = comp
    out["presets_full_mode_latest_batch"] = fb

    # 3. the one LLM-written answer: is every figure in the evidence returned for that question, and does it match the gold set?
    ev_text = " ".join(e["text"] for r in pres if r["id"] == "vector" for e in r["evidence"])
    ans = next(r["answer"] for r in comp_rows if r["route"] == "vector")
    figs = list(dict.fromkeys(m.strip() for m in re.findall(r"\$[\d,.]+ (?:million|billion)|\d+%", ans)))
    gold_ic = next(q for q in map(json.loads, open(GOLD)) if q["qid"] == "EV1-017")
    out["cloud_growth_generated_answer"] = {"figures_in_answer": figs, "figures_found_in_the_retrieved_evidence": sum(f.replace("$", "").split(" ")[0] in ev_text for f in figs),
                                            "segment_revenue_matches_gold_EV1_017": gold_ic["answer"]["required_points"][0] in ans,
                                            "note": "evidence text taken from the retrieval-mode record of the same question (same filing, 3 excerpts)"}

    # 4. free-text generalization, 12 questions
    ret, full = load(P / "generalization-retrieval-share.jsonl"), {r["id"]: r for r in load(P / "generalization-full-share.jsonl")}
    per = []
    for r in ret:
        f = full[r["id"]]
        want = asked_period(r["question"])
        periods = [e.get("reporting_period_end") for e in r.get("evidence") or []]
        per.append({"id": r["id"], "origin": r["origin"], "expected_route": r["expected"], "retrieval_route": r["tool"], "retrieval_status": r["status"],
                    "route_as_expected": r["tool"] == r["expected"], "evidence_rows": len(periods), "period_asked": want,
                    "evidence_rows_from_period_asked": sum(p == want for p in periods) if want else None,
                    "full_status": f["status"], "full_has_answer": bool(f.get("answer")), "full_answer_written_by_llm": bool(f.get("answer")) and bool(f.get("model")),
                    "full_error": f.get("error"), "agents_verdict_retrieval": r["id"] in THEIR_VERDICT["retrieval"], "agents_verdict_full": r["id"] in THEIR_VERDICT["full"]})
    usage = load(P / "generalization-full-usage.jsonl")
    out["free_text_generalization"] = {
        "questions": len(per), "agents_strict_pass_retrieval": sum(p["agents_verdict_retrieval"] for p in per), "agents_strict_pass_full": sum(p["agents_verdict_full"] for p in per),
        "route_as_expected": sum(p["route_as_expected"] for p in per), "retrieval_status": dict(Counter(p["retrieval_status"] for p in per)),
        "dated_questions": sum(p["period_asked"] is not None for p in per),
        "dated_questions_with_all_evidence_from_that_period": sum(p["period_asked"] is not None and p["evidence_rows"] > 0 and p["evidence_rows_from_period_asked"] == p["evidence_rows"] for p in per),
        "full_mode": {"successful_answers": sum(p["full_has_answer"] and p["full_status"] == "SUCCESS" for p in per), "answers_written_by_the_llm": sum(p["full_answer_written_by_llm"] for p in per),
                      "errors": dict(Counter(p["full_error"] for p in per if p["full_error"])),
                      "answer_generation_requests_logged": sum(u["stage"] == "answer_generation" for u in usage)},
        "every_agents_pass_has_expected_route_and_success_status": all(p["route_as_expected"] and p["retrieval_status"] == "SUCCESS" for p in per if p["agents_verdict_retrieval"]),
        "agents_fails_with_expected_route_success_and_clean_period": [p["id"] for p in per if not p["agents_verdict_retrieval"] and p["route_as_expected"] and p["retrieval_status"] == "SUCCESS"
                                                                      and (p["period_asked"] is None or p["evidence_rows_from_period_asked"] == p["evidence_rows"])],
        "cannot_be_rechecked": "verdicts that rest on what the excerpts say (vector-1, and content of the passes): the shared records carry ids and periods but no text",
        "per_question": per}
    cost = {n: round(sum(u.get("estimated_usd") or 0 for u in load(P / n)), 5) for n in ("comparative-final-usage.jsonl", "fallback-final-usage.jsonl", "generalization-full-usage.jsonl")}
    out["llm_usage_usd_by_batch"] = cost
    (ROOT / "results" / "agents_package_records.json").write_text(json.dumps(out, indent=1))
    out["free_text_generalization"].pop("per_question")
    print(json.dumps(out, indent=0))


if __name__ == "__main__":
    main()
