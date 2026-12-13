"""Longer demo for the final presentation, three parts, all computed when it runs:
1. the real grader labels five answers to one gold question; 2. a whole run recounted from its per-question file;
3. the three systems side by side from the result files.

    python3 "Final Presentation/demo_grader_tour.py"
"""
import collections
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "Week 8"))
from kpmg_eval.metrics.numeric import score_numeric  # noqa: E402

J = lambda p: json.load(open(ROOT / p))  # noqa: E731
QID = "EV1-030"
ANSWERS = ["Revenue grew 17.80% year over year", "MSFT revenue grew 18.3% year over year", "Revenue declined by -17.80%", "Revenue grew 25.10%",
           "The filings do not contain this information."]
bar = lambda k, n, width=40: "█" * max(1, round(width * k / n))  # noqa: E731


def parts():
    """-> [(title, caption, [(text, tag)])]; tag is good / bad / None and only picks the colour in the video."""
    q = next(q for q in map(json.loads, open(ROOT / "Week 8/data/benchmark_v2_2.jsonl")) if q["qid"] == QID)
    p1 = [(f"Question  Microsoft revenue growth, nine months to March 31, 2026?   Gold  {q['answer']['display']}", None), ("", None)]
    for a in ANSWERS:
        lab = score_numeric(q, a).label
        p1.append((f"{lab:<14} <-  \"{a}\"", "good" if lab == "correct" else "bad"))

    rows = [r for r in csv.DictReader(open(ROOT / "Week 10/results/xbrl_B_final_v1_per_question.csv")) if r["config"] == "gold"]
    tally = collections.Counter(r["label"] for r in rows)
    p2 = [(f"{len(rows)} questions generated from SEC XBRL, RAG on a 645-filing index", None), ("", None)]
    p2 += [(f"{lab:<14} {n:>4}  {bar(n, len(rows))}", "good" if lab == "correct" else "bad") for lab, n in tally.most_common()]
    cited = sum(r["cites_gold_filing"] == "True" for r in rows)
    p2 += [("", None), (f"answers citing the right filing   {cited} of {sum(r['response'] == 'answered' for r in rows)}", None)]

    rr, ag = J("Week 10/results/rag_vs_graphrag_rerun.json")["at_k10"]["all"], J("Week 11/results/agents_runs_1207.json")["runs"]["candidate-full"]["gold"]["answerable"]
    n = rr["either_new"]["n"]
    p3 = [(f"Needed evidence in the top 10, of {n} questions", None)]
    p3 += [(f"{name:<14} {rr[key]['k']:>4}  {bar(rr[key]['k'], n)}", tag) for name, key, tag in (("RAG", "rag_bm25", None), ("GraphRAG", "graphrag_structured_new", None), ("Either", "either_new", "good"))]
    p3 += [("", None), (f"Full agent, {ag['n']} answerable questions", None)]
    steps = [("right filing", ag["gold_filing_among_returned_evidence"]["k"], None), ("evidence", ag["needed_evidence_returned"]["k"], None),
             ("answer written", ag["outcome"]["answered"], None), ("answer correct", ag["answers_graded"]["correct_on_what_was_asked"], "good")]
    p3 += [(f"{name:<14} {k:>4}  {bar(k, ag['n'])}", tag) for name, k, tag in steps]
    return [("1/3  One question, five answers", "Every miss gets a cause, not just a zero", p1),
            ("2/3  One whole run, recounted", "Most misses are refusals or sign errors, not wrong values", p2),
            ("3/3  Three systems, same rules", "Evidence is found; the agent answers only when it can verify", p3)]


if __name__ == "__main__":
    ps = parts()
    labels = [t.split()[0] for t, _ in ps[0][2][2:]]
    assert labels == ["correct", "wrong_period", "wrong_sign", "wrong_value", "false_refusal"], labels   # self-check: one of each cause
    for title, caption, lines in ps:
        print(f"\n== {title} ==")
        print("\n".join(t for t, _ in lines))
        print(f"-> {caption}")
