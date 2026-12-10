"""Rebuild the inputs analyze.py and sensitivity.py read (teacher.jsonl, excluded.json, scored-*.jsonl)
from ../evidence/predictions.jsonl, so the published numbers can be rerun without any API key.
Run from this folder: python from_evidence.py && python analyze.py"""
import json
from pathlib import Path

rows = [json.loads(l) for l in open(Path(__file__).parent.parent / "evidence" / "predictions.jsonl")]
with open("teacher.jsonl", "w") as f:
    for r in rows:
        if r["provider"] is not None:
            f.write(json.dumps({"id": r["id"], "split": r["split"], "teacher": r["provider"]}) + "\n")
Path("excluded.json").write_text(json.dumps(sorted(r["id"] for r in rows if r["excluded"])))
for arm in ("adapter", "stock", "zero_shot", "tfidf"):
    with open(f"scored-{arm}.jsonl", "w") as f:
        for r in rows:
            if arm in r:
                f.write(json.dumps({"id": r["id"], "split": r["split"], **r[arm]}) + "\n")
print(len(rows), "stories")
