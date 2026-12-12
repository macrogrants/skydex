"""Visual classifications (recorded after blind sheet + zoom inspection) and summary counts:
per-field/per-kind class counts, bulk disturbed fraction from the 30 controls,
A/S medians top vs control, mirrored-stamp sanity, synthetic-disturbance response.
usage: 05_summary.py"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd

CLS = {
 # 1049 (sheet 1-5, zooms at faint stretch where listed)
 "MM-1049-01": ("undisturbed", "edge-on disc, smooth isophotes"),
 "MM-1049-02": ("disturbed", "bent elongated disc, knot at SE end (zoom)"),
 "MM-1049-03": ("undisturbed", "compact round nucleus"),
 "MM-1049-04": ("disturbed", "knot chain with faint NE extension (zoom)"),
 "MM-1049-05": ("undisturbed", "edge-on disc smooth"),
 "MM-1049-06": ("undisturbed", "compact round with halo"),
 "MM-1049-07": ("disturbed", "irregular forked chain (zoom)"),
 "MM-1049-08": ("disturbed", "two parallel discs separated by dark lane at bright stretch; faint common halo only (zoom)"),
 "MM-1049-09": ("disturbed", "main elongated plus parallel secondary in faint envelope, bright gap (zoom)"),
 "MM-1049-10": ("undisturbed", "tiny compact"),
 "MM-1049-11": ("undisturbed", "elongated disc smooth"),
 "MM-1049-12": ("undisturbed", "elongated disc smooth; neighbours separate"),
 "MM-1049-13": ("artefact_blend", "bright-star spike diagonal across centre; coverage edge at top"),
 "MM-1049-14": ("undisturbed", "compact round; bright star at NE corner separate"),
 "MM-1049-15": ("undisturbed", "small elongated smooth"),
 "MM-1049-16": ("undisturbed", "tiny compact knot (zoom)"),
 "MM-1049-17": ("undisturbed", "edge-on disc smooth"),
 "MM-1049-18": ("disturbed", "elongated with SW tail extension (zoom)"),
 "MM-1049-19": ("undisturbed", "compact round"),
 "MM-1049-20": ("disturbed", "elongated disc with faint SE spur (zoom)"),
 "MM-1049-21": ("disturbed", "elongated disc with round knot touching west end (zoom)"),
 "MM-1049-22": ("disturbed", "small elongated with faint chain to south (zoom)"),
 "MM-1049-23": ("undisturbed", "elongated disc smooth"),
 "MM-1049-24": ("undisturbed", "compact round"),
 "MM-1049-25": ("undisturbed", "elongated disc smooth"),
 "MM-1049-26": ("undisturbed", "tiny compact"),
 "MM-1049-27": ("artefact_blend", "saturated star spikes from NW; target on spike"),
 "MM-1049-28": ("undisturbed", "small compact elongated"),
 "MM-1049-29": ("undisturbed", "edge-on disc smooth"),
 "MM-1049-30": ("disturbed", "elongated, clumpy west end (zoom)"),
 # 1062 (sheets 6-10)
 "MM-1062-01": ("artefact_blend", "coverage edge: top half of stamp missing, target at edge"),
 "MM-1062-02": ("undisturbed", "two elongated components in line with dark gap (projection pair note); trail separate NE"),
 "MM-1062-03": ("undisturbed", "compact round"),
 "MM-1062-04": ("disturbed", "double round nuclei with dark lane at bright stretch, both filters (zoom)"),
 "MM-1062-05": ("undisturbed", "round bright galaxy; elongated SW neighbour separate"),
 "MM-1062-06": ("undisturbed", "compact round"),
 "MM-1062-07": ("disturbed", "chain of elongated components, faint knot at target between them (zoom)"),
 "MM-1062-08": ("clear_merger", "two comparable components overlapping in a distorted common envelope with connecting light, F158 and F106 (zoom)"),
 "MM-1062-09": ("disturbed", "curved/bent elongated disc (zoom)"),
 "MM-1062-10": ("undisturbed", "compact point"),
 "MM-1062-11": ("disturbed", "faint knot in SW chain below bright round galaxy (zoom)"),
 "MM-1062-12": ("artefact_blend", "two saturated spiky stars N-S; target between them"),
 "MM-1062-13": ("clear_merger", "peanut double nucleus N-S joined by neck at bright stretch, F158 and F106 (zoom)"),
 "MM-1062-14": ("undisturbed", "tiny elongated"),
 "MM-1062-15": ("artefact_blend", "saturated spiky source at centre (radial spikes)"),
 "MM-1062-16": ("undisturbed", "compact point"),
 "MM-1062-17": ("artefact_blend", "coverage edge: bottom of stamp missing, target at edge of bright galaxy"),
 "MM-1062-18": ("disturbed", "east oval plus west thin disc, dark gap at bright stretch (zoom)"),
 "MM-1062-19": ("undisturbed", "small compact knot"),
 "MM-1062-20": ("undisturbed", "elongated disc plus round galaxy south, separated gap (projection pair note)"),
 "MM-1062-21": ("undisturbed", "chain of three separated round galaxies (projection note)"),
 "MM-1062-22": ("undisturbed", "elongated vertical disc smooth"),
 "MM-1062-23": ("disturbed", "two components with bright-stretch gap, faint halos touch (zoom)"),
 "MM-1062-24": ("undisturbed", "oval smooth"),
 "MM-1062-25": ("artefact_blend", "coverage edge: right side of stamp missing, galaxy cut off"),
 "MM-1062-26": ("undisturbed", "compact point"),
 "MM-1062-27": ("disturbed", "thin edge-on disc with separate east spur knot (zoom)"),
 "MM-1062-28": ("undisturbed", "compact; bright star at NW corner separate"),
 "MM-1062-29": ("disturbed", "irregular triangular clump (zoom)"),
 "MM-1062-30": ("undisturbed", "large edge-on disc smooth"),
 # 1084 (sheets 11-15)
 "MM-1084-01": ("artefact_blend", "diagonal spike/trail through centre, no galaxy"),
 "MM-1084-02": ("artefact_blend", "diagonal trail; target at edge of bright blob SW"),
 "MM-1084-03": ("undisturbed", "compact round"),
 "MM-1084-04": ("artefact_blend", "knot on diagonal trail"),
 "MM-1084-05": ("artefact_blend", "double trail, no source at centre"),
 "MM-1084-06": ("artefact_blend", "saturated star NW with spikes; target on spike"),
 "MM-1084-07": ("artefact_blend", "trails and circular ghost halo at centre"),
 "MM-1084-08": ("artefact_blend", "crossing trails at centre, no galaxy"),
 "MM-1084-09": ("artefact_blend", "diagonal trail through centre"),
 "MM-1084-10": ("undisturbed", "compact elongated"),
 "MM-1084-11": ("artefact_blend", "spikes from bright star north of stamp"),
 "MM-1084-12": ("artefact_blend", "diagonal trail at target"),
 "MM-1084-13": ("artefact_blend", "bright-star spikes from SW; target on spike"),
 "MM-1084-14": ("undisturbed", "round bright galaxy"),
 "MM-1084-15": ("artefact_blend", "no visible source at centre between NW oval and SE elongated galaxy"),
 "MM-1084-16": ("undisturbed", "oval smooth"),
 "MM-1084-17": ("artefact_blend", "thin vertical trail at target; galaxy NW separate"),
 "MM-1084-18": ("undisturbed", "elongated smooth galaxy SE; catalogue centroid at its NW tip"),
 "MM-1084-19": ("clear_merger", "peanut double: round SW nucleus plus elongated NE component joined by neck, F158 and F106 (zoom)"),
 "MM-1084-20": ("artefact_blend", "spikes from saturated star south of stamp"),
 "MM-1084-21": ("artefact_blend", "vertical trail with bright elongated source on trail to north"),
 "MM-1084-22": ("artefact_blend", "saturated star west spikes plus coverage edge at right"),
 "MM-1084-23": ("artefact_blend", "diagonal trail at target"),
 "MM-1084-24": ("artefact_blend", "compact knot on diagonal trail"),
 "MM-1084-25": ("artefact_blend", "double diagonal trail at target"),
 "MM-1084-26": ("undisturbed", "small compact elongated"),
 "MM-1084-27": ("artefact_blend", "diagonal trail through centre"),
 "MM-1084-28": ("undisturbed", "elongated vertical galaxy smooth; trail passes SE of it"),
 "MM-1084-29": ("artefact_blend", "double diagonal trails at target; coverage edge west"),
 "MM-1084-30": ("artefact_blend", "diagonal trail at target; elongated galaxy SE separate"),
}
T = pd.read_csv("work/muse_mergers/targets.csv")
P = pd.read_csv("work/muse_mergers/pixstats.csv")
M = T.merge(P, on="code", how="left", suffixes=("", "_pix"))
M["prog"] = M.code.str.split("-").str[1]
M["class"] = M.code.map(lambda c: CLS[c][0]); M["comment"] = M.code.map(lambda c: CLS[c][1])
M.to_csv("work/muse_mergers/classifications.csv", index=False)
pd.set_option("display.width", 250)
print(pd.crosstab([M.prog, M.kind], M["class"]).to_string())
print()
for (prog, kind), g in M.groupby(["prog", "kind"]):
    print(prog, kind, "n=%d" % len(g), g["class"].value_counts().to_dict(),
          "A_med=%.3f S_med=%.3f nvis158_med=%s" % (g.A.median(), g.S.median(), g.nvis158.median()))
ctl = M[M.kind == "control"]
top = M[M.kind == "top"]
for lab, g in [("top", top), ("control", ctl)]:
    nd = (g["class"].isin(["disturbed", "clear_merger"])).sum()
    print("%s disturbed+clear: %d/%d = %.3f" % (lab, nd, len(g), nd / len(g)))
print("mirror max |A-Amirror| =", M.A_mirror_err.max())
# synthetic disturbance response on controls: A_inject vs control A 90th percentile
thr = ctl.A.quantile(0.9)
print("control A 90th pct = %.3f; injected controls crossing it: %d/%d" % (thr, (ctl.A_inject > thr).sum(), len(ctl)))
print("control A median %.3f, top A median %.3f" % (ctl.A.median(), top.A.median()))
print("nvis158 distribution (top):", top.nvis158.value_counts().sort_index().to_dict())
print("nvis158 distribution (control):", ctl.nvis158.value_counts().sort_index().to_dict())
print()
print("CLEAR cases:")
print(M[M["class"] == "clear_merger"][["code", "prog", "kind", "rank", "ra", "dec", "m158", "semimajor", "segment_area",
                                      "nn_distance", "ellipticity", "growth", "nvis158", "nvis106", "A", "S", "score"]].to_string(index=False))
print()
print("parents: 1049=64073 1062=90041 1084=217586 (from 01_build_parent.py logs; see HANDOFF)")
