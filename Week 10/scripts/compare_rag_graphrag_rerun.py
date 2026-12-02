"""After the freeze (12/02): RAG and GraphRAG again on the same questions, with GraphRAG's updated structured search.

    python scripts/compare_rag_graphrag_rerun.py --new <dir of new-code runs> --old <dir of 11/13-code runs> --commit <new commit>
        -> results/rag_vs_graphrag_rerun.json, results/rag_vs_graphrag_rerun_per_question.csv

Same rule as Week 9's comparison: is the evidence the gold answer needs in the top k results (every needed figure for a
number question, every text anchor for a prose question). Gold Set v2.2, the 20 round-1 filings.
  RAG                  RAG's own retriever at 5bfafeb (BM25), over the 3,736 round-1 chunks, gold filters. Unchanged since Week 9.
  GraphRAG structured  re-run by Eval: old = main a1e7cf7 (11/13), new = the commit given, both on the SAME 20-filing fact store
                       (Data's raw sets, 24,533 facts), translated filters. So old against new shows the code change alone.
  GraphRAG graph       NOT re-run: Eval cannot reach GraphRAG's Neo4j. The figures are still GraphRAG's own run of 11/11.
Each run directory holds graphrag_round1_*k<k>.csv for k = 1, 5, 10, 20, 50 from Week 8's run_graphrag_round1.py.
The updated system on GraphRAG's 313-filing build is not scored here; that needs GraphRAG's store or their own run of the script.
"""
import argparse
import csv
import json
import re
import sys
import warnings
from collections import defaultdict
from pathlib import Path

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
W8, W9 = ROOT.parent / "Week 8", ROOT.parent / "Week 9"
sys.path[:0] = [str(W8), str(W8 / "scripts"), str(W9 / "scripts")]
import run_side_by_side as sbs  # noqa: E402
from compare_by_type import GROUP, tf  # noqa: E402
from kpmg_eval.stats import wilson  # noqa: E402

KS = (1, 5, 10, 20, 50)
NAMED = ["GSv0-MSFT-015", "EV1-007", "EV1-023", "EV1-026", "EV1-031", "EV1-041", "EV1-012"]   # GraphRAG's "in the top 50 but below 8"


def load_runs(d, mode="translated"):
    out = {}
    for f in Path(d).glob("graphrag_round1_*.csv"):
        k = int(re.search(r"k(\d+)\.csv$", f.name).group(1))
        out[k] = {r["qid"]: r for r in csv.DictReader(open(f)) if r["arm"] == "structured" and r["filters_mode"] == mode}
    assert set(out) == set(KS), sorted(out)
    return out


def rate(k, n):
    return {"k": k, "n": n, "rate": round(k / n, 3) if n else None, "ci95": [round(x, 3) for x in wilson(k, n)] if n else None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--new", required=True)
    ap.add_argument("--old", required=True)
    ap.add_argument("--commit", required=True)
    a = ap.parse_args()
    gold = [q for q in map(json.loads, open(W8 / "data" / "benchmark_v2_2.jsonl")) if q["answerable"]]
    new, old = load_runs(a.new), load_runs(a.old)
    new_gold_filters = load_runs(a.new, "gold")
    week9 = {r["qid"]: r for r in csv.DictReader(open(W9 / "results" / "rag_vs_graphrag_by_type.csv"))}
    retr = sbs.build_rag(W8 / "private" / "chunks_C1.jsonl", ROOT / "private" / "_rag_index_c1")
    rows = []
    for q in gold:
        row = {"qid": q["qid"], "company": "|".join(q["tickers"]), "group": GROUP.get(q["type"], q["type"]), "kind": sbs.kind(q), "msft": q["tickers"] == ["MSFT"]}
        for k in KS:
            sbs.K = k
            try:
                texts, _ = sbs.rag_run(retr, q, "bm25")
                row[f"rag_bm25@{k}"] = sbs.score_rag(q, texts).get("needed_in_evidence")
            except Exception:  # noqa: BLE001 - a filter RAG's retriever does not take: not scored, as in Week 9
                row[f"rag_bm25@{k}"] = None
            row[f"graphrag_structured_old@{k}"] = tf(old[k].get(q["qid"], {}).get("needed_in_evidence", ""))
            row[f"graphrag_structured_new@{k}"] = tf(new[k].get(q["qid"], {}).get("needed_in_evidence", ""))
        row["graphrag_structured_new_rank1_right"] = tf(new[10].get(q["qid"], {}).get("top1_right", ""))
        row["graphrag_structured_old_rank1_right"] = tf(old[10].get(q["qid"], {}).get("top1_right", ""))
        row["graphrag_graph_1111@10"] = tf(week9[q["qid"]]["graphrag_graph"])
        v = [row["rag_bm25@10"], row["graphrag_structured_new@10"]]
        row["either_new@10"] = None if all(x is None for x in v) else any(x is True for x in v)
        v = [row["rag_bm25@10"], row["graphrag_structured_old@10"]]
        row["either_old@10"] = None if all(x is None for x in v) else any(x is True for x in v)
        rows.append(row)
    # consistency with what Week 9 published at k = 10
    same_rag = sum(str(r["rag_bm25@10"]) == week9[r["qid"]]["rag_bm25"] or (r["rag_bm25@10"] is None and week9[r["qid"]]["rag_bm25"] == "") for r in rows)
    same_old = sum(str(r["graphrag_structured_old@10"]) == week9[r["qid"]]["graphrag_structured"] or
                   (r["graphrag_structured_old@10"] is None and week9[r["qid"]]["graphrag_structured"] == "") for r in rows)

    def col(rs, c):
        s = [r[c] for r in rs if r[c] is not None]
        return rate(sum(s), len(s))

    def block(rs):
        b = {"questions": len(rs), "rag_bm25": col(rs, "rag_bm25@10"), "graphrag_structured_old": col(rs, "graphrag_structured_old@10"),
             "graphrag_structured_new": col(rs, "graphrag_structured_new@10"), "graphrag_graph_1111_not_rerun": col(rs, "graphrag_graph_1111@10"),
             "either_old": col(rs, "either_old@10"), "either_new": col(rs, "either_new@10")}
        both = [r for r in rs if r["rag_bm25@10"] is not None and r["graphrag_structured_new@10"] is not None]
        b["rag_vs_graphrag_structured_new"] = {"scored_by_both": len(both), "both": sum(r["rag_bm25@10"] and r["graphrag_structured_new@10"] for r in both),
                                               "only_rag": sum(r["rag_bm25@10"] and not r["graphrag_structured_new@10"] for r in both),
                                               "only_graphrag": sum(r["graphrag_structured_new@10"] and not r["rag_bm25@10"] for r in both),
                                               "neither": sum(not r["rag_bm25@10"] and not r["graphrag_structured_new@10"] for r in both)}
        return b

    by = defaultdict(list)
    for r in rows:
        by[r["group"]].append(r)
    num = [r for r in rows if r["kind"] == "number"]
    sc = [r for r in num if r["graphrag_structured_new@10"] is not None and r["graphrag_structured_old@10"] is not None]
    out = {"_doc": __doc__.strip().split("\n")[0], "date": "2026-12-02", "gold": "benchmark_v2_2.jsonl", "answerable_questions": len(rows),
           "rag_commit": "5bfafeb", "graphrag_structured_old_commit": "a1e7cf7", "graphrag_structured_new_commit": a.commit,
           "store": "the same 20-filing fact store for old and new (corpus_facts_postgres.duckdb, data-api:raw, 24,533 facts)",
           "not_rerun": ["GraphRAG graph search (no access to Neo4j from Eval's workspace; 11/11 figures kept)",
                         "anything on GraphRAG's 313-filing build (store not received)", "graph_neighbours on the relationship questions"],
           "matches_week9_at_k10": {"rag_bm25": f"{same_rag}/{len(rows)}", "graphrag_structured_old": f"{same_old}/{len(rows)}"},
           "at_k10": {"all": block(rows), "by_question_type": {g: block(v) for g, v in sorted(by.items(), key=lambda x: -len(x[1]))},
                      "by_evidence_kind": {k: block([r for r in rows if r["kind"] == k]) for k in ("number", "prose")},
                      "by_company": {"Microsoft": block([r for r in rows if r["msft"]]), "other": block([r for r in rows if not r["msft"]])}},
           "number_questions_by_cutoff": {str(k): {"rag_bm25": col(num, f"rag_bm25@{k}"), "graphrag_structured_old": col(num, f"graphrag_structured_old@{k}"),
                                                   "graphrag_structured_new": col(num, f"graphrag_structured_new@{k}")} for k in KS},
           "graphrag_structured_number_questions": {
               "scored": len(sc),
               "rank1_right": {"old": sum(bool(r["graphrag_structured_old_rank1_right"]) for r in sc), "new": sum(bool(r["graphrag_structured_new_rank1_right"]) for r in sc)},
               "rank1_known_wrong_period": {"old": sum(old[10][r["qid"]]["top1_wrong_period"] == "True" for r in sc), "new": sum(new[10][r["qid"]]["top1_wrong_period"] == "True" for r in sc)},
               "top10_gained": sorted(r["qid"] for r in sc if r["graphrag_structured_new@10"] and not r["graphrag_structured_old@10"]),
               "top10_lost": sorted(r["qid"] for r in sc if r["graphrag_structured_old@10"] and not r["graphrag_structured_new@10"]),
               "found_by_50_but_not_by_10_new": sorted(r["qid"] for r in sc if r["graphrag_structured_new@50"] and not r["graphrag_structured_new@10"]),
               "not_found_by_50_new": sorted(r["qid"] for r in sc if not r["graphrag_structured_new@50"]),
               "with_gold_filters_as_written_top10": {"old_published": "63/93", "new": rate(sum(tf(v["needed_in_evidence"]) is True for v in new_gold_filters[10].values() if v["kind"] == "number" and v["filing_in_store"] != "False"),
                                                                                           sum(v["kind"] == "number" and v["filing_in_store"] != "False" for v in new_gold_filters[10].values()))}},
           "questions_graphrag_named": {q: {f"new@{k}": next(r[f"graphrag_structured_new@{k}"] for r in rows if r["qid"] == q) for k in KS} for q in NAMED}}
    (ROOT / "results" / "rag_vs_graphrag_rerun.json").write_text(json.dumps(out, indent=1))
    with open(ROOT / "results" / "rag_vs_graphrag_rerun_per_question.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(json.dumps(out, indent=0))


if __name__ == "__main__":
    main()
