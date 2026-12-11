"""Two-epoch selection, noise floor, brightening/fading counts and controls.
Reads work/bulge/twoepoch/field?.parquet (07_twoepoch.py); writes
  twoepoch/selected_all.parquet   every matched star in the two-epoch sample with z and selection flags
  twoepoch/candidates.csv         selected sources
  twoepoch/noise.csv              robust sigma of dm versus magnitude and field (the systematic floor)
  twoepoch/cutflow.csv            real / night-1-split control / night-2-split control, brighter vs fainter
dm > 0 = brighter on night 2 (2026-09-29/30) than on night 1 (2026-09-15)."""
import os, sys, glob, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import lcproc as L
C = L.CUTS
OUT = os.path.join(WORK, "twoepoch")
pd.set_option("display.width", 220)
T = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(os.path.join(OUT, "field?.parquet")))], ignore_index=True)
n0 = len(T)
T = T.sort_values("sep").drop_duplicates(["field", "det2", "i2"]).reset_index(drop=True)
e = C["te_edge_px"]
samp = ((T.m2_aper04 >= C["mag_min"]) & (T.m2_aper04 <= C["mag_max"]) & (T.nfrac2 >= C["te_nfrac2_min"]) & (T.nok_aper04 >= C["te_n1_min"])
        & T.x1.between(e, 4088 - e) & T.y1.between(e, 4088 - e) & T.x2.between(e, 4088 - e) & T.y2.between(e, 4088 - e) & np.isfinite(T.dm_aper04))
print(f"matched night1-night2 pairs: {n0} (unique night-2 stars {len(T)}); in two-epoch sample: {samp.sum()}")
T = T[samp].reset_index(drop=True)
# masked-core / abnormal-profile veto (amendment, see cuts.json): ln(psf flux / 0.4" aperture flux) of each night must lie
# within te_R2_max (night 2) and te_R1_max (night 1) of the median locus at the star's magnitude and field
T["mb"] = np.floor(T.m2_aper04 / 0.25) * 0.25
for c in ("R1", "R2"):
    T[c + "d"] = T[c] - T.groupby(["field", "mb"])[c].transform("median")
prof = (T.R2d.abs() <= C["te_R2_max"]) & (T.R1d.abs() <= C["te_R1_max"])
print(f"profile veto removes {int((~prof).sum())} of {len(T)} stars from the two-epoch sample")
T_all = T
T = T[prof].reset_index(drop=True)


def rsig(a):
    a = a[np.isfinite(a)]
    return 1.4826 * np.median(np.abs(a - np.median(a))) if len(a) > 10 else np.nan


# noise floor: robust sigma of dm vs magnitude (0.25 mag bins) per field; also of the controls
T["mb"] = np.floor(T.m2_aper04 / 0.25) * 0.25
N = T.groupby(["field", "mb"]).agg(n=("dm_aper04", "size"), sig_dm=("dm_aper04", rsig), sig_ctl1=("ctl1", rsig), sig_ctl2=("ctl2", rsig),
                                   p99=("dm_aper04", lambda s: np.nanpercentile(np.abs(s), 99))).reset_index()
N.to_csv(os.path.join(OUT, "noise.csv"), index=False)
T = T.merge(N[["field", "mb", "sig_dm", "sig_ctl1", "sig_ctl2"]], on=["field", "mb"], how="left")
T["z"] = T.dm_aper04 / T.sig_dm
print("\nSystematic floor: robust sigma (mag) of the night1-night2 difference after calibration, all fields:")
A = T.groupby("mb").agg(n=("z", "size"), sig_dm=("dm_aper04", rsig), sig_ctl1_n1split=("ctl1", rsig), sig_ctl2_n2split=("ctl2", rsig)).round(4)
print(A.to_string())
print("per field (all magnitudes):"); print(T.groupby("field").agg(n=("z", "size"), sig_dm=("dm_aper04", rsig), sig_ctl1=("ctl1", rsig), sig_ctl2=("ctl2", rsig)).round(4).to_string())


def cuts(dm, sig, extra=None):
    big = (np.abs(dm) >= C["te_z_min"] * sig) & (np.abs(dm) >= C["te_dm_min"])
    return big if extra is None else big & extra


fr = C["te_consistency_frac"]
sgn = np.sign(T.dm_aper04)
cons_exp = (np.sign(T.dmmin_aper04) == sgn) & (np.sign(T.dmmax_aper04) == sgn) & (np.minimum(T.dmmin_aper04.abs(), T.dmmax_aper04.abs()) >= fr * T.dm_aper04.abs())
cons_ap = (np.sign(T.dm_aper08) == sgn) & (np.sign(T.dm_aper02) == sgn) & (T.dm_aper08.abs() >= fr * T.dm_aper04.abs()) & (T.dm_aper02.abs() >= fr * T.dm_aper04.abs())
big = cuts(T.dm_aper04, T.sig_dm)
T["sel_big"] = big; T["sel_exp"] = big & cons_exp; T["sel"] = big & cons_exp & cons_ap
rows = []
for name, m in (("E1 |dm|>=5sig & >=0.25", T.sel_big), ("E2 + consistent in every night-1 exposure", T.sel_exp), ("E3 + consistent in 0.2\" and 0.8\" apertures", T.sel)):
    rows.append(dict(cut=name, real_total=int(m.sum()), brighter_on_n2=int((m & (T.dm_aper04 > 0)).sum()), fainter_on_n2=int((m & (T.dm_aper04 < 0)).sum())))
c1 = np.isfinite(T.ctl1) & (T.ctl1_na >= 1) & (T.ctl1_nb >= 1)
c1big = c1 & cuts(T.ctl1, T.sig_dm); c2big = cuts(T.ctl2, T.sig_dm)
rows[0].update(ctl_n1split=int(c1big.sum()), ctl_n1split_pos=int((c1big & (T.ctl1 > 0)).sum()), ctl_n1split_neg=int((c1big & (T.ctl1 < 0)).sum()), ctl_n1split_stars=int(c1.sum()),
               ctl_n2split=int(c2big.sum()), ctl_n2split_stars=int(np.isfinite(T.ctl2).sum()))
CF = pd.DataFrame(rows)
print("\nTwo-epoch selection (sample of %d stars):" % len(T)); print(CF.to_string(index=False))
print("controls use the same thresholds (5 x sigma_dm(mag, field) and 0.25 mag) on (i) first half minus second half of the usable night-1 exposures [no 14-day signal possible]"
      " and (ii) first minus second half of night 2. The E2/E3 consistency cuts have no control analogue.")
CF.to_csv(os.path.join(OUT, "cutflow.csv"), index=False)
for thr in (0.25, 0.5, 0.75, 1.0, 1.5, 2.0):
    s = T.sel & (T.dm_aper04.abs() >= thr)
    print(f"  selected with |dm| >= {thr:4.2f}: {int(s.sum()):6d}  brighter {int((s & (T.dm_aper04 > 0)).sum()):6d}  fainter {int((s & (T.dm_aper04 < 0)).sum()):6d}")
print("selected per field:", T[T.sel].groupby("field").size().to_dict(), " sample per field:", T.groupby("field").size().to_dict())
T.drop(columns=["mb"]).to_parquet(os.path.join(OUT, "selected_all.parquet"), index=False)
T[T.sel].sort_values("dm_aper04").to_csv(os.path.join(OUT, "candidates.csv"), index=False)

# target list for the other-band test (12_multiband.py): the selected sources plus an equal number of magnitude- and
# field-matched control stars that are not selected and have |z| < 1
_T = pd.read_parquet(os.path.join(OUT, "selected_all.parquet"))
_sel = _T[_T.sel].copy(); _sel["id"] = ["S%05d" % i for i in range(len(_sel))]; _sel["kind"] = "selected"
_rng = np.random.default_rng(42)
_pool = _T[(~_T.sel_big) & (_T.z.abs() < 1)]
_ctl = []
for (_f, _mb), _g in _sel.groupby(["field", np.floor(_sel.m2_aper04 / 0.5)]):
    _p = _pool[(_pool.field == _f) & (np.floor(_pool.m2_aper04 / 0.5) == _mb)]
    _ctl.append(_p.sample(min(len(_g), len(_p)), random_state=int(_rng.integers(1e9))))
_ctl = pd.concat(_ctl); _ctl["id"] = ["C%05d" % i for i in range(len(_ctl))]; _ctl["kind"] = "control"
pd.concat([_sel, _ctl], ignore_index=True)[["id", "ra", "dec", "kind", "field", "det2", "i2", "m2_aper04", "dm_aper04", "z"]].to_csv(os.path.join(OUT, "multiband_targets.csv"), index=False)
print("wrote multiband_targets.csv:", len(_sel), "selected +", len(_ctl), "controls")
