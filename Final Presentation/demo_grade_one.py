"""Live demo for the final presentation: grade two answers to one gold question with the real grader.

    python3 "Final Presentation/demo_grade_one.py"
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "Week 8"))
from kpmg_eval.metrics.numeric import score_numeric  # noqa: E402

QID = "EV1-030"
ANSWERS = [("Agent", "MSFT revenue grew 18.3% year over year"), ("Correct", "Revenue grew 17.80% year over year")]


def lines():
    q = next(q for q in map(json.loads, open(ROOT / "Week 8/data/benchmark_v2_2.jsonl")) if q["qid"] == QID)
    out = [f"Question  {q['question']}", f"Gold      {q['answer']['display']}  (computed from SEC XBRL)"]
    for who, ans in ANSWERS:
        r = score_numeric(q, ans)
        out.append(f"{who:<9} \"{ans}\"  ->  {r.label}")
    return out


if __name__ == "__main__":
    out = lines()
    assert out[2].endswith("wrong_period") and out[3].endswith("correct"), out   # self-check: the demo must show one miss and one pass
    print("\n".join(out))
