"""Send Eval's questions to a running Agent server and save every response. Python standard library only.

    python run_eval_questions.py --url http://127.0.0.1:8769 --out baseline_retrieval.jsonl

Posts {"query": <question>} to <url>/query, one question at a time, and writes one line per question:
{"qid", "question", "http", "seconds", "response" | "error"}. Safe to stop and re-run: questions already in --out are skipped.
Nothing is sent anywhere else, and no key or path is read or written.
"""
import argparse
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent


def call(url, payload, timeout):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    t = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read().decode()), None, time.perf_counter() - t
    except urllib.error.HTTPError as e:
        return e.code, None, e.read().decode(errors="replace")[:2000], time.perf_counter() - t
    except Exception as e:  # noqa: BLE001 - recorded, the run goes on
        return None, None, f"{type(e).__name__}: {e}"[:2000], time.perf_counter() - t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True, help="server root, for example http://127.0.0.1:8769")
    ap.add_argument("--out", required=True)
    ap.add_argument("--questions", default=str(HERE / "eval_questions.jsonl"))
    ap.add_argument("--timeout", type=float, default=90)
    ap.add_argument("--pause", type=float, default=0.0, help="seconds to wait between questions")
    ap.add_argument("--limit", type=int, default=0, help="only the first N questions (0 = all)")
    a = ap.parse_args()
    root = a.url.rstrip("/")
    with urllib.request.urlopen(root + "/health", timeout=15) as r:
        print("health:", r.read().decode()[:200])
    qs = [json.loads(line) for line in open(a.questions) if line.strip()]
    qs = qs[: a.limit] if a.limit else qs
    out = Path(a.out)
    done = {json.loads(line)["qid"] for line in open(out)} if out.exists() else set()
    with open(out, "a") as f:
        for i, q in enumerate(qs, 1):
            if q["qid"] in done:
                continue
            http, resp, err, sec = call(root + "/query", {"query": q["question"]}, a.timeout)
            row = {"qid": q["qid"], "question": q["question"], "http": http, "seconds": round(sec, 2)}
            row.update({"response": resp} if resp is not None else {"error": err})
            f.write(json.dumps(row) + "\n")
            f.flush()
            status = (resp or {}).get("status") if resp else err
            print(f"{i}/{len(qs)} {q['qid']} http={http} {sec:.1f}s {status} {(resp or {}).get('selected_tool', '')}")
            time.sleep(a.pause)
    print("saved", out)


if __name__ == "__main__":
    main()
