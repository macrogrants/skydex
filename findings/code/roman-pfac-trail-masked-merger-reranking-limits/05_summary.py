"""Classifications (recorded after blind sheet + zoom inspection) and summary counts
for the A1-masked top-20. usage: 05_summary.py"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd

CLS = {
 "MM2-1084-01": ("artefact_blend", "saturated spiky star east of centre; target on its spike"),
 "MM2-1084-02": ("artefact_blend", "knot on diagonal bright-star trail (zoom)"),
 "MM2-1084-03": ("artefact_blend", "diagonal trail pair through centre [wave4 rank 4 = MM-1084-25, artefact there too]"),
 "MM2-1084-04": ("artefact_blend", "vertical trail at target; coverage edge along bottom of stamp"),
 "MM2-1084-05": ("artefact_blend", "diagonal trail pair through centre"),
 "MM2-1084-06": ("artefact_blend", "knot on diagonal trail (zoom) [wave4 rank 15 = MM-1084-04, artefact there too]"),
 "MM2-1084-07": ("artefact_blend", "faint vertical trail, knot at target (zoom)"),
 "MM2-1084-08": ("artefact_blend", "thick diagonal trail through centre"),
 "MM2-1084-09": ("artefact_blend", "vertical trail through centre; single F158 visit"),
 "MM2-1084-10": ("artefact_blend", "multiple spikes converging from saturated star south of stamp (zoom)"),
 "MM2-1084-11": ("artefact_blend", "diagonal double trail at target; coverage edge west (zoom)"),
 "MM2-1084-12": ("artefact_blend", "spikes radiating from saturated star SE outside stamp; target on spike"),
 "MM2-1084-13": ("artefact_blend", "diagonal trails fanning from south; target on trail"),
 "MM2-1084-14": ("artefact_blend", "diagonal trail pair at target"),
 "MM2-1084-15": ("artefact_blend", "diagonal trails at target [wave4 rank 24 = MM-1084-05, artefact there too]"),
 "MM2-1084-16": ("artefact_blend", "knot on diagonal trail between two galaxies (zoom)"),
 "MM2-1084-17": ("artefact_blend", "vertical trail at target; separate galaxy east"),
 "MM2-1084-18": ("artefact_blend", "diagonal trail through centre [wave4 rank 9 = MM-1084-11, artefact there too]"),
 "MM2-1084-19": ("artefact_blend", "no visible source at centre between NW oval and SE elongated galaxy (zoom); single F158 visit [wave4 rank 21 = MM-1084-15, artefact there too]"),
 "MM2-1084-20": ("artefact_blend", "knot on vertical trail (zoom)"),
}
T = pd.read_csv("work/muse_mergers2/targets.csv")
P = pd.read_csv("work/muse_mergers2/pixstats.csv")
M = T.merge(P, on="code", how="left", suffixes=("", "_pix"))
M["class"] = M.code.map(lambda c: CLS[c][0]); M["comment"] = M.code.map(lambda c: CLS[c][1])
cols = ["code", "new_rank", "rank", "ra", "dec", "m158", "semimajor", "ellipticity", "segment_area",
        "nn_distance", "growth", "nrows", "nvis", "nvis158", "nvis106", "A", "S", "bright_sep",
        "bright_m", "masked_a1", "class", "comment"]
M[cols].to_csv("work/muse_mergers2/classifications.csv", index=False)
cnt = M["class"].value_counts().to_dict()
lines = []
lines.append("muse_mergers2 A1-masked top-20 (1084) class counts: %s (n=%d)" % (cnt, len(M)))
lines.append("wave4 1084 top-20 classes for comparison: artefact_blend 19, undisturbed 1, clear_merger 0, disturbed 0 (n=20)")
lines.append("overlap with wave4 inspected 1084 set (<=2 arcsec): 5/20, all wave4 top-20 artefacts (ranks 4,9,15,21,24)")
lines.append("MM-1084-19 (263.624168,+73.132090) in new top-20: no (min separation in overlap_wave4.csv)")
lines.append("mirror max |A-Amirror| = %.3g" % M.A_mirror_err.max())
lines.append("nvis158 distribution: %s" % M.nvis158.value_counts().sort_index().to_dict())
lines.append("clear cases: none; disturbed cases: none; zooms made for centred-knot cases 02,06,07,10,11,16,19,20 - all artefact_blend")
import json
ms = json.load(open("work/muse_mergers2/mask_stats.json"))
lines.append("A1 mask: bright %d (m<15 %d, 15-17 %d, 17-19 %d); parent %d; masked core %d, corridor %d, any %d (%.1f%%), unmasked %d" % (
    ms["bright"], ms["bright_m_lt15"], ms["bright_15_17"], ms["bright_17_19"], ms["parent"],
    ms["masked_core_a1"], ms["masked_corr_a1"], ms["masked_any_a1"],
    100 * ms["masked_any_a1"] / ms["parent"], ms["unmasked_a1"]))
lines.append("A1 masks wave4 top20 %d/20, wave4 controls %d/10; MM-1084-19 masked: %s" % (
    sum(ms["wave4_top20_masked_a1"]), sum(ms["wave4_controls_masked_a1"]), ms["mm1084_19_masked_a1"]))
lines.append("v1 superseded mask: masked 217097/217586 (99.8%), top20 wave4 ranks 4730-46497 - see mask_stats_v1superseded.json")
lines.append("new top20 wave4 ranks (A1): %s" % ms["new_top20_wave4_ranks"])
open("work/muse_mergers2/summary.txt", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
