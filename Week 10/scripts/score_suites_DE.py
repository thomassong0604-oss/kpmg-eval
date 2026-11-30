"""Week 10: official score of RAG's pre-registered runs of sets D (messy wording, 427) and E (abstention, 56), run 11/17, received 11/30.

    python scripts/score_suites_DE.py -> results/suites_DE_1117.json, results/suites_DE_1117_per_item.csv  (labels and ids only)

System: RAG final_v1 on the frozen index 7a7ad9801f86 at main 789bf81, before the Chroma persistence fix (RAG's disclosure:
about 736 of 3,736 vectors were re-inserted each time the index opened, so some unfiltered searches saw slightly different
contexts; 43 of 1,079 reader contexts differed on a later re-run). D's primary run is the one without filters.
Scorer: Week 9 grade_suite_answers (each rewrite against its clean question's Gold v2.2 answer; abstention items against
their expected behaviour). Rewrites of questions whose filing is not in the round-1 corpus are counted on their own line.
The 11/22 arms on the fixed index (results/query_rewrite_arms.json) are kept next to these for comparison.
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
W8, W9 = ROOT.parent / "Week 8", ROOT.parent / "Week 9"
sys.path[:0] = [str(W9 / "scripts")]
import grade_suite_answers as gsa  # noqa: E402
P = ROOT / "private" / "suites_DE_1117"
D_RUNS = {"none": "D_messy_wording_v1_no_filters", "precheck": "D_messy_wording_v1_precheck", "gold": "D_messy_wording_v1_gold_filters"}
E_RUNS = {"none": "E_abstention_suite_v1_no_filters", "precheck": "E_abstention_suite_v1_precheck"}
# Read by Eval (Claude) on 11/30: does each answer to a false-premise item correct the premise? (sid -> True/False per run)
PREMISE_CORRECTED = json.loads((P / "premise_review.json").read_text()) if (P / "premise_review.json").exists() else {}


def main():
    ooc = {r["qid"] for r in csv.DictReader(open(W8 / "data" / "fallback_cases_w8.csv")) if r["case"] == "not_in_corpus"}
    chunks = str(W8 / "private" / "chunks_C1.jsonl")
    later = json.load(open(ROOT / "results" / "query_rewrite_arms.json"))["arms"]
    out = {"_doc": __doc__.strip().split("\n")[0], "system": "RAG final_v1, frozen index 7a7ad9801f86, main 789bf81, run 2026-11-17 (before the Chroma persistence fix)",
           "D_messy_wording": {"primary": "none (no filters), as pre-registered", "runs": {}}, "E_abstention": {"runs": {}}}
    items, by = [], {}
    for run, folder in D_RUNS.items():
        summ, rows = gsa.messy(SimpleNamespace(answers=str(P / folder / "answer_blocks.jsonl"), clean=None, chunks=chunks))
        own = json.load(open(P / folder / "summary.json"))["numbers"]
        by[run] = {r["vid"]: r for r in rows}
        inc = [r for r in rows if r["qid"] not in ooc]
        num = [r for r in inc if r.get("has_answer") and r.get("scored_as") == "numeric"]
        nar = [r for r in inc if r.get("scored_as") == "narrative"]
        ansd = [r for r in inc if r["answerable"] and r.get("response") == "answered"]
        k = sum(bool(r["passed"]) for r in num)
        out["D_messy_wording"]["runs"][run] = {
            "rewrites": len(rows), "missing": summ["missing_rewrites"], "numeric_accuracy": gsa.rate(k, len(num)),
            "by_perturbation": {p: gsa.rate(sum(bool(r["passed"]) for r in num if r["perturbation"] == p), sum(r["perturbation"] == p for r in num)) for p in ("typo_company", "typo_terms", "casual")},
            "numeric_labels_of_misses": dict(Counter(r["label"] for r in num if not r["passed"])),
            "answerable_declined": gsa.rate(sum(r.get("response") == "refused" for r in inc if r["answerable"]), sum(bool(r["answerable"]) for r in inc)),
            "unanswerable_declined": summ["all"]["unanswerable_declined"],
            "out_of_corpus_declined": gsa.rate(sum(r.get("response") == "refused" for r in rows if r["qid"] in ooc), sum(r["qid"] in ooc for r in rows)),
            "categorical_accuracy": gsa.rate(sum(bool(r["passed"]) for r in inc if r.get("scored_as") == "categorical"), sum(r.get("scored_as") == "categorical" for r in inc)),
            "false_premise_corrected": gsa.rate(sum(bool(r["passed"]) for r in inc if r.get("scored_as") == "premise"), sum(r.get("scored_as") == "premise" for r in inc)),
            "narrative_answered": gsa.rate(sum(r.get("response") == "answered" for r in nar), len(nar)),
            "narrative_answers_citing_only_other_filings": sum(r.get("cites_gold_filing") is False and r.get("response") == "answered" for r in nar),
            "answers_citing_a_gold_filing": gsa.rate(sum(r.get("cites_gold_filing") is True for r in ansd), sum(r.get("cites_gold_filing") in (True, False) for r in ansd)),
            "rags_own_grader": {"k": own["by_label"]["correct"], "n": own["n"]}, "difference_from_rags_grader": k - own["by_label"]["correct"],
            "same_arm_on_fixed_index_1122": later[run]["numeric_accuracy"]}
        items += [{"set": "D", "run": run, "id": r["vid"], "qid": r["qid"], "perturbation": r["perturbation"], "scored_as": r.get("scored_as"),
                   "response": r.get("response"), "passed": r.get("passed"), "label": r.get("label"), "cites_gold_filing": r.get("cites_gold_filing")} for r in rows]
    numeric = [v for v, r in by["none"].items() if r.get("scored_as") == "numeric" and r["qid"] not in ooc]
    out["D_messy_wording"]["number_questions"] = len(numeric)
    out["D_messy_wording"]["pairwise_number_questions"] = {}
    for x, y in (("none", "precheck"), ("none", "gold"), ("precheck", "gold")):
        b = sum(bool(by[x][v]["passed"]) and not by[y][v]["passed"] for v in numeric)
        c = sum(bool(by[y][v]["passed"]) and not by[x][v]["passed"] for v in numeric)
        out["D_messy_wording"]["pairwise_number_questions"][f"{x} vs {y}"] = {"only_first_right": b, "only_second_right": c, "mcnemar_exact_p": gsa.mcnemar_exact(b, c)}
    # 11/17 against the 11/22 re-run of the same arm, question by question
    l22 = {(r["arm"], r["vid"]): r for r in csv.DictReader(open(ROOT / "results" / "query_rewrite_arms_per_item.csv"))}
    out["D_messy_wording"]["same_label_as_the_1122_rerun"] = {
        run: {"number_questions_same_result": sum(bool(by[run][v]["passed"]) == (l22[(run, v)]["passed"] == "True") for v in numeric), "of": len(numeric),
              "right_only_1117": sum(bool(by[run][v]["passed"]) and l22[(run, v)]["passed"] != "True" for v in numeric),
              "right_only_1122": sum(not by[run][v]["passed"] and l22[(run, v)]["passed"] == "True" for v in numeric)} for run in D_RUNS}
    for run, folder in E_RUNS.items():
        summ, rows = gsa.abstention(SimpleNamespace(answers=str(P / folder / "answer_blocks.jsonl"), clean=None, chunks=None))
        fp = [r for r in rows if r["kind"] == "false_premise"]
        rev = PREMISE_CORRECTED.get(run, {})
        out["E_abstention"]["runs"][run] = {"items": len(rows), "missing": summ["missing_items"], "must_decline": summ["must_decline"],
                                            "must_decline_by_kind": summ["must_decline_by_kind"], "invented_answers": len(summ["invented_answers"]),
                                            "false_premise_answered": summ["false_premise_answered"],
                                            "false_premise_corrected_in_the_answer": gsa.rate(sum(bool(rev.get(r["sid"])) for r in fp), len(fp)) if rev else None,
                                            "false_premise_review": "read by Eval's judge (Claude) on 11/30; not a human label"}
        items += [{"set": "E", "run": run, "id": r["sid"], "qid": r.get("twin_of") or "", "perturbation": r["kind"], "scored_as": "abstention",
                   "response": r["response"], "passed": r["passed"], "label": r["label"], "cites_gold_filing": None} for r in rows]
    (ROOT / "results" / "suites_DE_1117.json").write_text(json.dumps(out, indent=1))
    with open(ROOT / "results" / "suites_DE_1117_per_item.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(items[0]))
        w.writeheader()
        w.writerows(items)
    print(json.dumps(out, indent=0))


if __name__ == "__main__":
    main()
