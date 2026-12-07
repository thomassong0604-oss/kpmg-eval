"""Week 11: turn a file written by run_kit/run_eval_questions.py into the one-response-per-line form that
Week 8/scripts/grade_agent_run.py reads, and split off the wording-test questions (qids starting with W).

    python scripts/flatten_agent_run.py --run private/returns/<name>.jsonl
        -> private/returns/<name>.gold.jsonl (155 gold questions), private/returns/<name>.wording.jsonl
"""
import argparse
import json
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    a = ap.parse_args()
    src = Path(a.run)
    rows = [json.loads(line) for line in open(src) if line.strip()]
    gold, word, failed = [], [], []
    for r in rows:
        if r.get("response") is None:
            failed.append({"qid": r["qid"], "http": r.get("http"), "error": r.get("error")})
            continue
        (word if r["qid"].startswith("W") else gold).append({**r["response"], "qid": r["qid"], "seconds": r.get("seconds")})
    for name, part in (("gold", gold), ("wording", word)):
        with open(src.with_suffix(f".{name}.jsonl"), "w") as f:
            f.writelines(json.dumps(x) + "\n" for x in part)
    print(json.dumps({"rows": len(rows), "gold": len(gold), "wording": len(word), "no_response": failed}))


if __name__ == "__main__":
    main()
