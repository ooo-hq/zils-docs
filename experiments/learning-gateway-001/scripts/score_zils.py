"""Ask a Zils model the topic question for calibration and test rows through `zils decide`. Rerun-safe.
Usage: score_zils.py <model> <out.jsonl> [limit]"""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import common

model, out = sys.argv[1], Path(sys.argv[2])
limit = int(sys.argv[3]) if len(sys.argv) > 3 else None
rows = [r for r in map(json.loads, open("rows.jsonl")) if r["split"] in ("calibration", "test")][:limit]
done = {json.loads(l)["id"] for l in open(out)} if out.exists() else set()


def ask(row):
    if row["id"] in done:
        return None
    case = common.zils_case({**row, "teacher": None})
    body = json.dumps({"model": model, "state": case["state"], "questions": {"topic": case["question"]}})
    run = subprocess.run(["zils", "decide", "--json", "--body", "-"], input=body, capture_output=True, text=True)
    try:
        reply = json.loads(run.stdout)
        a = reply["answers"]["topic"]
        return {"id": row["id"], "split": row["split"], "choice": a["choice"], "confidence": a["confidence"],
                "billable_input_tokens": reply["usage"]["billable_input_tokens"]}
    except (ValueError, KeyError, TypeError):
        return {"id": row["id"], "error": (run.stderr or run.stdout)[:200]}


ok = bad = 0
with open(out, "a") as f, ThreadPoolExecutor(4) as pool:
    for r in pool.map(ask, rows):
        if r is None:
            continue
        if "error" in r:
            bad += 1; print("failed:", r["error"], file=sys.stderr); continue
        f.write(json.dumps(r) + "\n"); f.flush(); ok += 1
print(f"{ok} scored, {bad} failed, {len(done)} already there")
