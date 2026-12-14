"""muse_1061flatpix 01_manifest: frozen-sample manifest from the
read-only muse_1061skyflat tables (RULES.md). Asserts 45 exposures /
810 detector-exposures / 90 groups (5 filters x 9 pointings x 18 dets),
halves early=P01-P05 late=P06-P09. Writes frames1061.csv + report."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, "code/muse_1061flatpix")
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import pandas as pd

sample = pd.read_csv("work/muse_1061skyflat/sample.csv", dtype={"exp": str})
frames = pd.read_csv("work/muse_1061skyflat/frames_new.csv", dtype={"exp": str})
assert len(sample) == 45, len(sample)
assert set(sample.filt) == {"F062", "F106", "F146", "F158", "F213"}
assert sorted(sample.pointing_index.unique()) == list(range(1, 10))
assert len(frames) == 810, len(frames)
assert (frames.status == "OK").all()
sample = sample.copy()
sample["half"] = ["early" if int(p) <= 5 else "late" for p in sample.pointing_index]
sample["pointing"] = ["P%02d" % int(p) for p in sample.pointing_index]
# every (exp,det) present in frames
keys = set(zip(frames.exp.astype(str), frames.det.astype(str)))
dets = [f"wfi{i:02d}" for i in range(1, 19)]
missing = [(e, d) for e in sample.exp.astype(str) for d in dets if (e, d) not in keys]
assert not missing, missing[:5]
os.makedirs("work/muse_1061flatpix", exist_ok=True)
sample.sort_values(["filt", "pointing_index", "start"]).to_csv(
    "work/muse_1061flatpix/frames1061.csv", index=False)
lines = [
    "muse_1061flatpix manifest (from muse_1061skyflat sample/frames, read-only)",
    f"exposures=45 filters={sorted(set(sample.filt))} pointings=P01..P09",
    f"detector_exposures=810 groups=90 (5 filters x 18 detectors x 9 pointings)",
    f"frames status OK: {(frames.status=='OK').sum()}/{len(frames)}; BADQ rows: {frames.badq.notna().sum()}",
    "halves: early=P01-P05 (5/filter), late=P06-P09 (4/filter)",
    "expected frames per group: 9 (5 early + 4 late); expected det-exp total 810",
]
with open("work/muse_1061flatpix/manifest_report.txt", "w") as fh:
    fh.write("\n".join(lines) + "\n")
print("\n".join(lines))
print("MANIFEST_PASS")
