"""Zils training splits whose labels are the teacher's answers (train/calibration/test).
A calibration or test story whose text (lower-cased, spaces collapsed) already appears in an earlier
split is dropped (reposts), and listed in excluded.json so every arm is scored on the same rows."""
import json, re
from pathlib import Path
import common

out = Path("splits"); out.mkdir(exist_ok=True)
rows = [json.loads(l) for l in open("teacher.jsonl")]
norm = lambda t: re.sub(r"\s+", " ", t.lower()).strip()
seen, excluded = set(), []
for name in ("train", "calibration", "test"):
    part = sorted((r for r in rows if r["split"] == name), key=lambda r: r["id"])
    kept = [r for r in part if norm(r["text"]) not in seen]
    excluded += [r["id"] for r in part if norm(r["text"]) in seen]
    seen |= {norm(r["text"]) for r in part}
    with open(out / f"{name}.jsonl", "w") as f:
        for r in kept:
            f.write(json.dumps(common.zils_case(r)) + "\n")
    print(name, len(kept), "rows,", len(part) - len(kept), "dropped as repeats of an earlier split")
Path("excluded.json").write_text(json.dumps(sorted(excluded)))
