"""Per arm: agreement with the teacher on test; cutoff fitted on calibration at each target; share of
test the arm would answer itself and agreement on that share. Paired bootstrap: adapter minus each arm."""
import json, sys
from pathlib import Path
import common

ARMS = {"adapter": "scored-adapter.jsonl", "stock": "scored-stock.jsonl", "zero_shot": "scored-zero_shot.jsonl",
        "tfidf": "scored-tfidf.jsonl"}
excluded = set(json.load(open("excluded.json")))
teacher = {r["id"]: r for r in map(json.loads, open("teacher.jsonl")) if r["id"] not in excluded}
loaded = {a: {json.loads(l)["id"]: json.loads(l) for l in open(p)} for a, p in ARMS.items() if Path(p).exists()}
ids = {s: sorted(i for i, r in teacher.items() if r["split"] == s and all(i in d for d in loaded.values()))
       for s in ("calibration", "test")}
print("rows scored by every arm:", {s: len(v) for s, v in ids.items()},
      "of", {s: sum(r["split"] == s for r in teacher.values()) for s in ("calibration", "test")})


def pairs(arm, split):
    return [(loaded[arm][i]["confidence"], loaded[arm][i]["choice"] == teacher[i]["teacher"]) for i in ids[split]]


cuts = {}
for target in (0.99, 0.98, 0.95):
    print(f"\n== target {target}")
    for arm in loaded:
        cut = cuts[arm, target] = common.pick_cutoff(pairs(arm, "calibration"), target)
        m = common.measure(pairs(arm, "test"), cut)
        aa = "-" if m["agreement_answered"] is None else f"{m['agreement_answered']:.3f}"
        print(f"{arm:8s} agreement {m['agreement']:.3f}  cutoff {cut}  answers {m['answered']:.3f}  agreement on answered {aa}")
if "adapter" in loaded:
    print("\n== adapter minus arm, test, target 0.99 (95% paired bootstrap, cutoffs fixed)")
    for arm in loaded:
        if arm == "adapter":
            continue
        for key in ("answered", "agreement"):
            lo, mid, hi = common.paired_diff_ci(pairs("adapter", "test"), pairs(arm, "test"),
                                                cuts["adapter", 0.99], cuts[arm, 0.99], key)
            print(f"vs {arm:7s} {key:9s} {mid:+.3f} [{lo:+.3f}, {hi:+.3f}]")
