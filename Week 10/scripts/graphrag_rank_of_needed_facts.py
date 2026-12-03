"""After the freeze: where each needed fact lands in GraphRAG's structured search, and whether a score tie decides it.

    MSFT_FACT_DB_PATH=<20-filing store> python scripts/graphrag_rank_of_needed_facts.py --graphrag <checkout> --commit <hash>
        -> results/graphrag_rank_of_needed_facts_<hash>.json, .csv

For every number question (Gold Set v2.2, translated filters, top 50): the rank of the first returned fact matching each
needed value, the question's rank (the worst of its needed values: every input of a calculation must be there), and the
arm's own score at rank 1, at rank 10 and at the needed fact. "tied with rank 10" means the needed fact has the same score
as the fact at rank 10, so the order inside a score tie is what keeps it out of the top 10.
"""
import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W8 = ROOT.parent / "Week 8"
sys.path[:0] = [str(W8), str(W8 / "scripts")]
from kpmg_eval.graphrag_adapter import load_tools  # noqa: E402
from kpmg_eval.graphrag_filters import load_snapshot, translate  # noqa: E402
import run_side_by_side as sbs  # noqa: E402

NAMED = ["GSv0-MSFT-015", "EV1-007", "EV1-023", "EV1-026", "EV1-031", "EV1-041", "EV1-012"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--graphrag", required=True)
    ap.add_argument("--commit", required=True)
    a = ap.parse_args()
    _, structured = load_tools(Path(a.graphrag), mock=False)
    snap = load_snapshot(W8 / "data" / "snapshot_w7.json")
    gold = [q for q in map(json.loads, open(W8 / "data" / "benchmark_v2_2.jsonl")) if q["answerable"] and sbs.kind(q) == "number"]
    rows = []
    for q in gold:
        tr, _ = translate(q, snap)
        try:
            ev = structured(q["question"], filters=tr, top_k=50)
        except Exception as exc:  # noqa: BLE001
            rows.append({"qid": q["qid"], "error": type(exc).__name__})
            continue
        ev = ev.get("results", ev) if isinstance(ev, dict) else ev
        vals = [(i + 1, e["metadata"].get("value_num"), e.get("score")) for i, e in enumerate(ev)]
        need = sbs.needed_values(q)
        ranks = []
        for n in need:
            hit = next(((r, s) for r, v, s in vals if v is not None and sbs.same(abs(v), abs(n))), None)
            ranks.append(hit)
        found = [h for h in ranks if h]
        qrank = max(h[0] for h in ranks) if len(found) == len(need) and need else None
        s1 = vals[0][2] if vals else None
        s10 = vals[9][2] if len(vals) >= 10 else None
        worst = max(found, key=lambda h: h[0]) if found else None
        grp = [r for r, _, sc in vals if worst and sc is not None and abs(sc - worst[1]) < 1e-9]
        top_grp = [r for r, _, sc in vals if sc is not None and s1 is not None and abs(sc - s1) < 1e-9]
        first = min((h for h in found), key=lambda h: h[0]) if found else None
        rows.append({"qid": q["qid"], "type": q["type"], "company": "|".join(q["tickers"]), "needed_values": len(need), "needed_found_in_top50": len(found),
                     "question_rank": qrank, "ranks_of_needed_values": "|".join(str(h[0]) if h else "-" for h in ranks), "returned": len(vals),
                     "score_rank1": s1, "score_rank10": s10, "score_of_worst_needed": worst[1] if worst else None,
                     "results_tied_with_rank1": len(top_grp),
                     "a_needed_value_has_the_top_score": bool(first and s1 is not None and any(abs(h[1] - s1) < 1e-9 for h in found)),
                     "a_needed_value_is_rank_1": bool(first and first[0] == 1),
                     "score_group_of_worst_needed": f"{min(grp)}-{max(grp)}" if grp else None,
                     "needed_tied_with_rank10": (worst is not None and s10 is not None and abs(worst[1] - s10) < 1e-9) if qrank and qrank > 10 else None,
                     "needed_tied_with_rank1": (worst is not None and s1 is not None and abs(worst[1] - s1) < 1e-9) if qrank and qrank > 10 else None})
    ok = [r for r in rows if "error" not in r]
    bucket = lambda r: ("top 10" if r["question_rank"] and r["question_rank"] <= 10 else "rank 11 to 20" if r["question_rank"] and r["question_rank"] <= 20  # noqa: E731
                        else "rank 21 to 50" if r["question_rank"] else "some needed value not in the top 50" if r["needed_found_in_top50"] else "no needed value in the top 50")
    near = sorted((r for r in ok if r["question_rank"] and r["question_rank"] > 10), key=lambda r: r["question_rank"])
    top10 = [r for r in ok if r["question_rank"] and r["question_rank"] <= 10]
    out = {"_doc": __doc__.strip().split("\n")[0], "graphrag_commit": a.commit, "store": "20-filing fact store (data-api:raw), translated filters, top 50",
           "number_questions": len(rows), "errors": [r["qid"] for r in rows if "error" in r], "by_bucket": dict(Counter(bucket(r) for r in ok)),
           "rank1_all_needed": sum(r["question_rank"] == 1 for r in ok),
           "near_misses": [{"qid": r["qid"], "rank": r["question_rank"], "ranks_of_needed_values": r["ranks_of_needed_values"],
                            "score_rank_1": r["score_rank1"], "score_rank_10": r["score_rank10"], "score_of_needed": r["score_of_worst_needed"],
                            "ranks_sharing_its_score": r["score_group_of_worst_needed"],
                            "same_score_as_rank_10": r["needed_tied_with_rank10"], "same_score_as_rank_1": r["needed_tied_with_rank1"]} for r in near],
           "near_misses_with_the_same_score_as_rank_10": sum(bool(r["needed_tied_with_rank10"]) for r in near),
           "near_misses_with_the_same_score_as_rank_1": sum(bool(r["needed_tied_with_rank1"]) for r in near),
           "ties_at_rank_1": {"questions_where_two_or_more_results_share_the_top_score": sum(r["results_tied_with_rank1"] > 1 for r in ok), "of": len(ok),
                              "median_results_sharing_the_top_score": sorted(r["results_tied_with_rank1"] for r in ok)[len(ok) // 2],
                              "more_than_10_share_the_top_score": sum(r["results_tied_with_rank1"] > 10 for r in ok),
                              "a_needed_value_has_the_top_score": sum(r["a_needed_value_has_the_top_score"] for r in ok),
                              "of_those_the_tie_breaks_put_a_needed_value_at_rank_1": sum(r["a_needed_value_has_the_top_score"] and r["a_needed_value_is_rank_1"] for r in ok),
                              "of_those_a_needed_value_is_in_the_top_10": sum(r["a_needed_value_has_the_top_score"] and any(x != "-" and int(x) <= 10 for x in r["ranks_of_needed_values"].split("|")) for r in ok)},
           "questions_graphrag_named": {q: next(({"rank": r["question_rank"], "ranks_of_needed_values": r["ranks_of_needed_values"], "needed_values": r["needed_values"],
                                                  "same_score_as_rank_10": r["needed_tied_with_rank10"]} for r in ok if r["qid"] == q), None) for q in NAMED}}
    (ROOT / "results" / f"graphrag_rank_of_needed_facts_{a.commit}.json").write_text(json.dumps(out, indent=1))
    with open(ROOT / "results" / f"graphrag_rank_of_needed_facts_{a.commit}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ok[0]), extrasaction="ignore")
        w.writeheader()
        w.writerows(ok)
    print(json.dumps(out, indent=0))


if __name__ == "__main__":
    main()
