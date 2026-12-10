"""Zero-shot arm: ask a zero-shot decision API (a /v1/systemone-style endpoint) the same question for
calibration and test rows. Set ZERO_SHOT_URL, ZERO_SHOT_MODEL and ZERO_SHOT_API_KEY. Rerun-safe."""
import json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import common

URL, MODEL, OUT = os.environ["ZERO_SHOT_URL"], os.environ["ZERO_SHOT_MODEL"], Path("scored-zero_shot.jsonl")
key = common.load_key("ZERO_SHOT_API_KEY")
limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
rows = [json.loads(l) for l in open("rows.jsonl")]
rows = [r for r in rows if r["split"] in ("calibration", "test")][:limit]
done = {json.loads(l)["id"] for l in open(OUT)} if OUT.exists() else set()


def ask(row):
    if row["id"] in done:
        return None
    req = urllib.request.Request(URL, data=json.dumps(common.zero_shot_request(row["text"], MODEL)).encode(),
                                 headers={"Authorization": "Bearer " + key, "Content-Type": "application/json",
                                          "User-Agent": "research-script"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            reply = json.load(r)
    except Exception as e:
        return {"id": row["id"], "error": f"{type(e).__name__}: {str(e)[:200]}"}
    got = common.parse_zero_shot(reply)
    if got is None:
        return {"id": row["id"], "error": "unreadable reply: " + json.dumps(reply)[:200]}
    return {"id": row["id"], "split": row["split"], "choice": got[0],
            "confidence": got[1]}


ok = bad = 0
with open(OUT, "a") as f, ThreadPoolExecutor(8) as pool:
    for r in pool.map(ask, rows):
        if r is None:
            continue
        if "error" in r:
            bad += 1; print(r["error"], file=sys.stderr); continue
        f.write(json.dumps(r) + "\n"); f.flush(); ok += 1
print(f"{ok} scored, {bad} failed, {len(done)} already there")
