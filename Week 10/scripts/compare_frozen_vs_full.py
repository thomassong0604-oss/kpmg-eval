"""Week 10: the same 150 questions on the frozen index (Set A, 20 filings) and on the full index (Set B, 645 filings), question by question.

    python scripts/compare_frozen_vs_full.py -> results/xbrl_A_vs_B.json

Reads the two published per-question files (results/xbrl_{A,B}_final_v1_per_question.csv). Same system (RAG final_v1), same
questions, same grader; only the index differs. Exact McNemar on each filter configuration.
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(Path(__file__).resolve().parent)]
import check_objective_sets as cos  # noqa: E402
rate, mcnemar = cos.gsa.rate, cos.gsa.mcnemar_exact


def load(S):
    return {(r["config"], r["qid"]): r for r in csv.DictReader(open(ROOT / "results" / f"xbrl_{S}_final_v1_per_question.csv"))}


def main():
    A, B = load("A"), load("B")
    assert set(A) == set(B) and len(A) == 300
    ok = lambda r: r["passed"] == "True"  # noqa: E731
    out = {"_doc": __doc__.strip().split("\n")[0], "system": "RAG final_v1", "questions": 150,
           "frozen_index": "7a7ad9801f86: 20 filings, 3,736 chunks", "full_index": "37c4eb2f1628: 645 filings from 261 companies, 102,760 chunks", "configs": {}}
    for cfg in ("gold", "precheck"):
        qs = sorted(q for c, q in A if c == cfg)
        a, b = {q: A[(cfg, q)] for q in qs}, {q: B[(cfg, q)] for q in qs}
        only_a = [q for q in qs if ok(a[q]) and not ok(b[q])]
        only_b = [q for q in qs if ok(b[q]) and not ok(a[q])]
        rel = lambda X, v: rate(sum(ok(X[q]) for q in qs if X[q]["relation"] == v), sum(X[q]["relation"] == v for q in qs))  # noqa: E731
        out["configs"][cfg] = {
            "frozen": rate(sum(ok(a[q]) for q in qs), 150), "full": rate(sum(ok(b[q]) for q in qs), 150),
            "both_right": sum(ok(a[q]) and ok(b[q]) for q in qs), "only_frozen_right": len(only_a), "only_full_right": len(only_b),
            "neither": sum(not ok(a[q]) and not ok(b[q]) for q in qs), "mcnemar_exact_p": mcnemar(len(only_a), len(only_b)),
            "same_label_on_both": sum(a[q]["label"] == b[q]["label"] for q in qs),
            "labels_frozen": dict(Counter(a[q]["label"] for q in qs)), "labels_full": dict(Counter(b[q]["label"] for q in qs)),
            "lost_on_full_by_label": dict(Counter(b[q]["label"] for q in only_a)), "gained_on_full_was": dict(Counter(a[q]["label"] for q in only_b)),
            "by_relation": {"current": {"frozen": rel(a, "current"), "full": rel(b, "current")}, "prior": {"frozen": rel(a, "prior"), "full": rel(b, "prior")}},
            "declined": {"frozen": sum(a[q]["response"] != "answered" for q in qs), "full": sum(b[q]["response"] != "answered" for q in qs)},
            "declined_without_an_api_call": {"frozen": sum(a[q]["api_call"] == "False" for q in qs), "full": sum(b[q]["api_call"] == "False" for q in qs)},
            "declined_by_relation": {"frozen": dict(Counter(a[q]["relation"] for q in qs if a[q]["response"] != "answered")),
                                     "full": dict(Counter(b[q]["relation"] for q in qs if b[q]["response"] != "answered"))},
            "precheck_status": {"frozen": dict(Counter(a[q]["precheck_status"] or "not used" for q in qs)), "full": dict(Counter(b[q]["precheck_status"] or "not used" for q in qs))},
            "answers_citing_only_other_filings": {"frozen": sum(a[q]["cites_gold_filing"] == "False" for q in qs), "full": sum(b[q]["cites_gold_filing"] == "False" for q in qs)},
            "wrong_values": {"frozen": sum(a[q]["label"] == "wrong_value" for q in qs), "full": sum(b[q]["label"] == "wrong_value" for q in qs)},
            "wrong_sign": {"frozen": sum(a[q]["label"] == "wrong_sign" for q in qs), "full": sum(b[q]["label"] == "wrong_sign" for q in qs)},
            "by_company": {t: {"frozen": sum(ok(a[q]) for q in qs if a[q]["ticker"] == t), "full": sum(ok(b[q]) for q in qs if b[q]["ticker"] == t), "of": 15}
                           for t in sorted({a[q]["ticker"] for q in qs})},
            "cost_usd": {"frozen": round(sum(float(a[q]["cost_usd"]) for q in qs), 3), "full": round(sum(float(b[q]["cost_usd"]) for q in qs), 3)},
            "prompt_tokens": {"frozen": sum(int(a[q]["prompt_tokens"]) for q in qs), "full": sum(int(b[q]["prompt_tokens"]) for q in qs)}}
        # where the pre-check's losses come from on each index
        if cfg == "precheck":
            g = {q: (A[("gold", q)], B[("gold", q)]) for q in qs}
            out["configs"][cfg]["lost_against_gold_filters"] = {
                "frozen": {"n": sum(ok(g[q][0]) and not ok(a[q]) for q in qs),
                           "by_relation": dict(Counter(a[q]["relation"] for q in qs if ok(g[q][0]) and not ok(a[q]))),
                           "by_precheck_status": dict(Counter(a[q]["precheck_status"] or "none recorded" for q in qs if ok(g[q][0]) and not ok(a[q])))},
                "full": {"n": sum(ok(g[q][1]) and not ok(b[q]) for q in qs),
                         "by_relation": dict(Counter(b[q]["relation"] for q in qs if ok(g[q][1]) and not ok(b[q]))),
                         "by_precheck_status": dict(Counter(b[q]["precheck_status"] or "none recorded" for q in qs if ok(g[q][1]) and not ok(b[q])))}}
    (ROOT / "results" / "xbrl_A_vs_B.json").write_text(json.dumps(out, indent=1))
    for cfg, x in out["configs"].items():
        print(cfg, json.dumps({k: v for k, v in x.items() if k != "by_company"}))
        print("   by company frozen/full:", {t: (v["frozen"], v["full"]) for t, v in x["by_company"].items()})


if __name__ == "__main__":
    main()
