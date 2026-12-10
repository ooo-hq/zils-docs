"""Not pre-registered. The live Zils gateway fits the 0.99 promise at a stricter 0.995 bar; this reruns the
0.99 comparison with that bar (cutoff fitted on calibration, applied to test)."""
import sys
sys.argv = ["analyze.py"]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import analyze as a
import common
for target in (0.995,):
    cuts = {arm: common.pick_cutoff(a.pairs(arm, "calibration"), target) for arm in a.loaded}
    print(f"== fit bar {target}")
    for arm in a.loaded:
        cal = a.pairs(arm, "calibration")
        above = sum(c >= cuts[arm] for c, _ in cal) if cuts[arm] is not None else 0
        m = common.measure(a.pairs(arm, "test"), cuts[arm])
        aa = "-" if m["agreement_answered"] is None else f"{m['agreement_answered']:.3f}"
        print(f"{arm:8s} cutoff {cuts[arm]}  calibration rows at/above {above}  answers {m['answered']:.3f}  agreement on answered {aa}")
    for arm in ("zero_shot", "tfidf"):
        lo, mid, hi = common.paired_diff_ci(a.pairs("adapter", "test"), a.pairs(arm, "test"), cuts["adapter"], cuts[arm], "answered")
        print(f"adapter minus {arm} answered {mid:+.3f} [{lo:+.3f}, {hi:+.3f}]")
