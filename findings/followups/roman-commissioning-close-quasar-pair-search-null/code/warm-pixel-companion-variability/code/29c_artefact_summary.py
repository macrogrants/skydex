import pandas as pd
O = "work/qsopair/sel/open_cases/"
D = pd.read_csv(O + "detector_check.csv"); P = pd.read_csv(O + "pixel_spread.csv"); H = pd.read_csv(O + "hotpixel_verdicts.csv")
H["tag"] = H.tag.str.replace("var_", "g1_")
m = D[["tag", "open", "result"]].merge(P[["tag", "result", "max_pixel_spread_one_detector", "detectors"]], on="tag", how="left", suffixes=("_det", "_pix")).merge(H[["tag", "verdict"]], on="tag", how="left")
def final(r):
    if r.result_det == "DETECTOR-BOUND": return "detector artefact (detector-bound; hot pixel in unrelated pointings)"
    if r.result_det == "consistent across detectors": return "real: same flux on two or more detectors"
    if r.result_pix == "several detectors": return "real: search detections on two detectors"
    if str(r.result_pix).startswith("fixed pixel excluded"): return "real: detections at pixel positions >= 2 px apart"
    if r.verdict == "clean": return "not a hot pixel: clean in 3 unrelated pointings"
    if r.verdict == "undecided": return "undecided: one unrelated image of three bright at that pixel (single event)"
    return "unresolved"
m["final"] = m.apply(final, axis=1)
m.to_csv(O + "artefact_summary.csv", index=False)
print(m.groupby(["open", "final"]).size())
print(m[m.final.str.startswith(("undecided", "detector", "unresolved"))][["tag", "open", "final"]].to_string(index=False))
