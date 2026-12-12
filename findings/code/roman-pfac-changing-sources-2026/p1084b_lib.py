"""Shared definitions for the vetting of the thirteen program-1084 changing sources (p1084b_*.py).
CFG: per object the reference dates and the change dates (date ranges, inclusive, MM-DD of 2026) and the sense of the change
('gain': flux above the reference on the change dates; 'loss': the reference is the late low state and the excess is early).
The ranges were fixed in TESTS_2026-12-12.txt terms from the F158/F184 light curves at two exposures per date."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import os, glob, numpy as np, pandas as pd
W = "work/transients2/"; OUT = W + "p1084_b/"; FLOOR = 0.02
IDS = ["P1084_F04", "P1084_F07", "P1084_F11", "P1084_F13", "P1084_F15", "P1084_F19", "P1084_F23", "P1084_F00", "P1084_F03", "P1084_F21", "P1084_F10", "P1084_T71", "P1084_T73"]
CFG = {  # id: (sense, ref range, change range)
 "P1084_F04": ("gain", ("10-01", "11-06"), ("11-07", "12-07")), "P1084_F07": ("gain", ("10-01", "10-07"), ("10-10", "12-07")),
 "P1084_F11": ("gain", ("10-01", "11-06"), ("12-01", "12-07")), "P1084_F13": ("gain", ("12-01", "12-07"), ("10-05", "11-07")),
 "P1084_F15": ("gain", ("10-01", "10-10"), ("10-29", "12-07")), "P1084_F19": ("gain", ("10-01", "10-14"), ("10-29", "12-07")),
 "P1084_F23": ("gain", ("10-01", "11-07"), ("12-01", "12-07")), "P1084_F00": ("loss", ("12-01", "12-07"), ("10-01", "10-14")),
 "P1084_F03": ("loss", ("12-01", "12-07"), ("10-01", "10-14")), "P1084_F21": ("loss", ("12-01", "12-07"), ("10-01", "10-10")),
 "P1084_F10": ("loss", ("11-05", "12-07"), ("10-01", "10-07")), "P1084_T71": ("gain", ("10-01", "11-07"), ("12-01", "12-07")),
 "P1084_T73": ("gain", ("10-01", "12-01"), ("12-06", "12-07"))}
# Left out everywhere: the F129 exposures of 2026-11-05 (program 1028, 601 s).  No star could be measured on them (zp_n = 0, so the zero point is
# unchecked) and all seven objects covered read 0.66 to 0.72 of their flux on 2026-11-06, the constant ones included (see TESTS_2026-12-12.txt).
DROP = ("f129", "2026-11-05")
TAGS = ["vet_p1084_0", "vet_p1084_1", "vet_p1084_2", "p1084_b"]
def cands(): return pd.read_csv(OUT + "cands.csv").set_index("id")
def in_range(dates, rng): d = pd.Series(dates).astype(str).str[5:]; return ((d >= rng[0]) & (d <= rng[1])).values
def lc(cid):
    """per date and filter rows from cls_lightcurve.py (F158/F184 from the screening tags, other filters from p1084_b)"""
    fs = [W + "cls/%s/lc_%s.csv" % (t, cid) for t in TAGS]; L = [pd.read_csv(f) for f in fs if os.path.exists(f)]
    l = pd.concat(L, ignore_index=True).drop_duplicates(["epoch", "filt"]); l = l[np.isfinite(l.flux_nJy) & (l.err_nJy > 0)].copy()
    l = l[~((l.filt == DROP[0]) & (l.epoch.astype(str) == DROP[1]))].copy()
    l["err_fl"] = np.hypot(l.err_nJy, FLOOR * l.flux_nJy.abs()); return l.sort_values(["filt", "mjd"]).reset_index(drop=True)
_F = None
def forced(cid):
    """per detector-exposure rows"""
    global _F
    if _F is None:
        _F = pd.concat([pd.read_csv(W + "cls/%s/forced.csv" % t, low_memory=False) for t in TAGS if os.path.exists(W + "cls/%s/forced.csv" % t)], ignore_index=True).drop_duplicates(["id", "name"])
    f = _F[(_F.id == cid) & np.isfinite(_F.F_ap02) & ~((_F.filt == DROP[0]) & (_F.epoch.astype(str) == DROP[1]))].copy(); f["e_fl"] = np.hypot(f.E_ap02, FLOOR * f.F_ap02.abs()); return f.sort_values(["filt", "mjd"])
def cut_files(cid, filt):
    o = []
    for t in TAGS: o += sorted(glob.glob(W + "cls/%s/cut/%s/*_%s.npz" % (t, cid, filt)))
    return o
def wmean(f, e): w = 1 / np.asarray(e) ** 2; return float((np.asarray(f) * w).sum() / w.sum()), float(w.sum() ** -0.5)
