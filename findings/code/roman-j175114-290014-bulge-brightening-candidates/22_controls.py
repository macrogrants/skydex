"""Controls pushed through the later stages (VVV baseline S3, pixels S4, grade), 2026-12-11 follow-up.
  list   control survivors of the catalogue stage (class A: split-date, inverted, scrambled; class C: inverted,
         scrambled), both channels, with the known-variable match (S2)  -> control/ctrl_survivors.csv, s3 inputs
  s3     the S3 rule of 15_s3s4.py, unchanged, on control/ctrl_virac_<channel>.csv -> control/ctrl_s3.csv, pixel targets
  (pixel stage and grade: 23_control_grade.py)
The F213 measurements of every control star are its real ones, so S3 applies as written.  Usage: 22_controls.py list|s3"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
CT = os.path.join(WORK, "control"); os.makedirs(CT, exist_ok=True)


def build():
    V = pd.read_csv(os.path.join(WORK, "known_variables.csv"), low_memory=False); vt = cKDTree(np.c_[V.ra * C0, V.dec] * 3600)
    P = []
    for ch, sel in (("main", "select"), ("bright", "select_bright")):
        A = pd.read_csv(os.path.join(WORK, sel, "pass_A.csv"), low_memory=False); A = A[A["mode"].isin(["split", "inv", "scr"]) & A.a6].assign(cls="A")
        C = pd.read_csv(os.path.join(WORK, sel, "pass_C.csv"), low_memory=False); C = C[C["mode"].isin(["inv", "scr"])].assign(cls="C")
        S = pd.concat([A, C], ignore_index=True).assign(channel=ch)
        S["id"] = [f"CT{c}{m}_{'BR' if ch == 'bright' else 'B2'}_{t}_{i}" for c, m, t, i in zip(S.cls, S["mode"], S.tile, S.idx)]
        P.append(S)
    S = pd.concat(P, ignore_index=True)
    d, j = vt.query(np.c_[S.ra * C0, S.dec] * 3600, distance_upper_bound=1.0); S["known_var"] = np.isfinite(d)
    S["var_cls"] = np.where(S.known_var, (V.src.values + ":" + V.cls.values.astype(str))[np.where(np.isfinite(d), j, 0)], "")
    S.to_csv(os.path.join(CT, "ctrl_survivors.csv"), index=False)
    print(pd.crosstab([S.channel, S.cls, S["mode"], S.tier], S.known_var).to_string())
    keep = ["tile", "idx", "ra", "dec", "ref_F213"] + [f"r_F213_{e}" for e in ("E1", "E2", "E3", "E5")]
    for ch in ("main", "bright"):
        S[S.channel == ch].drop_duplicates(["tile", "idx"])[keep].to_csv(os.path.join(CT, f"ctrl_s3_input_{ch}.csv"), index=False)


def s3rule(T):
    """Exactly the S3 expression of 15_s3s4.py."""
    ex = T[["exc_E2", "exc_E3", "exc_E5"]].values
    with np.errstate(all="ignore"):
        T["exc_min"] = np.nanmin(ex, 1); T["exc_max"] = np.nanmax(ex, 1)
    thr = np.maximum(0.20, 3 * T.sigma_cal)
    T["quiet"] = T.quiet_ratio <= 2.0
    T["bright_exc"] = (T.exc_min <= -thr) | (T.exc_E1 <= -np.maximum(thr, 0.45))
    T["not_faint"] = T.exc_max <= 3 * T.sigma_cal
    # mirror image of the excess test (cannot be produced by lensing): fainter than the VVV median at one date, never brighter
    T["faint_exc"] = (T.exc_max >= thr) | (T.exc_E1 >= np.maximum(thr, 0.45))
    T["not_bright"] = T.exc_min >= -3 * T.sigma_cal
    m = T.virac == "match"
    T["S3"] = np.where(T.known_var, "known variable",
               np.where(m & T.cal_off.isna(), "VVV match, no calibration",
               np.where(m & T.quiet & T.bright_exc & T.not_faint, "pass",
               np.where(m & ~T.quiet, "VVV variable",
               np.where(m & ~T.bright_exc, "not above VVV baseline",
               np.where(m, "fainter than VVV baseline at a Roman date",
               np.where(T.virac == "FAILED", "VVV query failed", np.where(T.tier == "T1", "no baseline (T1 kept)", "no baseline (T2 dropped)"))))))))
    T["S3_ignoring_catalogue"] = np.where(m & T.cal_off.notna() & T.quiet & T.bright_exc & T.not_faint, "pass", "no")
    T["S3_mirror"] = np.where(~T.known_var & m & T.cal_off.notna() & T.quiet & T.faint_exc & T.not_bright, "pass", "no")
    return T


def s3():
    S = pd.read_csv(os.path.join(CT, "ctrl_survivors.csv"), low_memory=False); P = []
    for ch in ("main", "bright"):
        V = pd.read_csv(os.path.join(CT, f"ctrl_virac_{ch}.csv")); P.append(S[S.channel == ch].merge(V, on=["tile", "idx"], how="left"))
    T = s3rule(pd.concat(P, ignore_index=True)); T.to_csv(os.path.join(CT, "ctrl_s3.csv"), index=False)
    pd.set_option("display.width", 250); print(pd.crosstab([T.channel, T.cls, T["mode"], T.tier], T.S3).to_string())
    keep = T[T.S3.isin(["pass", "no baseline (T1 kept)", "VVV match, no calibration", "VVV query failed"])]
    keep[["id", "ra", "dec", "tile", "idx", "cls", "mode", "tier", "S3", "channel"]].to_csv(os.path.join(CT, "ctrl_s4_targets.csv"), index=False)
    print("control stars to pixel stage:", len(keep))


if __name__ == "__main__":
    {"list": build, "s3": s3}[sys.argv[1]]()
