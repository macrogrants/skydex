"""muse_m13flatpix 03_analyze: frozen verdicts from 02_measure group rows.

Applies RULES decision gates verbatim, computes cross-detector r_xdet
from stride-4 full-primary HP maps, writes verdicts.csv + analyze_report.txt.
No threshold is adjusted here."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, "code/muse_m13flatpix")
import numpy as np, pandas as pd

W = "work/muse_m13flatpix"
df = pd.read_csv(f"{W}/group_rows.csv", dtype={"det": str})
dets = [f"wfi{d:02d}" for d in range(1, 19)]
df = df.set_index("det").reindex(dets).reset_index()

maps = {}
for det in dets:
    p = f"{W}/maps_stride4/{det}.npz"
    maps[det] = np.load(p)["fullPH4"] if os.path.exists(p) else None


def pearson(a, b):
    m = np.isfinite(a) & np.isfinite(b)
    if int(m.sum()) < 1000:
        return np.nan
    return float(np.corrcoef(a[m].astype(np.float64), b[m].astype(np.float64))[0, 1])


def fnum(x):
    try:
        v = float(x)
        return v if np.isfinite(v) else np.nan
    except Exception:
        return np.nan


rows = []
for _, r in df.iterrows():
    det = str(r["det"])
    meas = bool(str(r.get("measurable", "")).lower() in ("true", "1")) if not isinstance(r.get("measurable"), (bool, np.bool_)) else bool(r["measurable"])
    covrms = fnum(r.get("covRMS_hp_1e3")) / 1000.0
    shmax = fnum(r.get("shmaxRMS_1e3")) / 1000.0
    sigcov = fnum(r.get("sigma_cov"))
    covhp = fnum(r.get("cov_hp"))
    repoch = fnum(r.get("r_epoch"))
    covrms_b = fnum(r.get("covRMS_hp_b_1e3")) / 1000.0
    r_b = fnum(r.get("r_epoch_b"))
    r_bc = fnum(r.get("r_brightcorr"))
    covrms_c = fnum(r.get("covRMS_hp_core_1e3")) / 1000.0
    r_core = fnum(r.get("r_core"))
    g1a = np.isfinite(covrms) and np.isfinite(shmax) and covrms >= 2 * shmax
    g1b = np.isfinite(covrms) and covrms >= 1e-3
    g1c = np.isfinite(covhp) and np.isfinite(sigcov) and covhp > 10 * sigcov
    g1 = bool(g1a and g1b and g1c)
    g2 = bool(np.isfinite(repoch) and repoch >= 0.01)
    g3 = bool(meas and np.isfinite(covrms) and np.isfinite(covrms_b) and covrms_b >= 0.5 * covrms
              and np.isfinite(r_bc) and r_bc >= 0.5 and np.isfinite(r_b) and r_b >= 0.01)
    g4 = bool(np.isfinite(covrms) and np.isfinite(covrms_c) and covrms_c >= 0.5 * covrms
              and np.isfinite(r_core) and np.isfinite(repoch) and r_core >= 0.5 * repoch)
    passed = bool(meas and g1 and g2 and g3 and g4)
    # cross-detector (descriptive)
    rx = []
    if maps.get(det) is not None:
        for other in dets:
            if other != det and maps.get(other) is not None:
                v = pearson(maps[det], maps[other])
                if np.isfinite(v):
                    rx.append(v)
    r_xdet = float(np.median(rx)) if rx else np.nan
    r_rot = fnum(r.get("r_rot"))
    flags = []
    if passed:
        if np.isfinite(r_xdet) and r_xdet >= 0.5:
            flags.append("COMMON-GEOMETRY")
        if np.isfinite(r_rot) and r_rot >= 0.5:
            flags.append("SYMMETRIC")
    rows.append(dict(det=det, measurable=meas, gate1=g1, gate1a=bool(g1a), gate1b=bool(g1b),
                     gate1c=bool(g1c), gate2=g2, gate3=g3, gate4=g4, passed=passed,
                     flags=";".join(flags), r_xdet=r_xdet,
                     covRMS_hp=f"{covrms:.6e}" if np.isfinite(covrms) else "",
                     shmaxRMS=f"{shmax:.6e}" if np.isfinite(shmax) else "",
                     sigma_cov=f"{sigcov:.6e}" if np.isfinite(sigcov) else "",
                     r_epoch=f"{repoch:.6f}" if np.isfinite(repoch) else ""))

out = pd.DataFrame(rows)
full = df.merge(out, on="det", suffixes=("", "_v"))
full.to_csv(f"{W}/verdicts.csv", index=False)

n_meas = int(out["measurable"].sum())
n_pass = int(out["passed"].sum())
lines = []
lines.append(f"detectors measured rows: {len(df)}; measurable: {n_meas}/18; REPRODUCIBLE-PER-PIXEL-FLAT: {n_pass}")
for g in ("gate1", "gate1a", "gate1b", "gate1c", "gate2", "gate3", "gate4"):
    sel = out[out["measurable"]]
    lines.append(f"{g}: {int(sel[g].sum())}/{len(sel)} measurable")
lines.append("per-detector verdicts:")
for _, r in out.iterrows():
    lines.append(f"{r['det']} meas={r['measurable']} pass={r['passed']} gates "
                 f"{int(r['gate1'])}{int(r['gate2'])}{int(r['gate3'])}{int(r['gate4'])} "
                 f"(1a={int(r['gate1a'])} 1b={int(r['gate1b'])} 1c={int(r['gate1c'])}) "
                 f"covRMS1e3={float(r['covRMS_hp'])*1000 if r['covRMS_hp']!='' else float('nan'):.3f} "
                 f"shmax1e3={float(r['shmaxRMS'])*1000 if r['shmaxRMS']!='' else float('nan'):.3f} "
                 f"r={r['r_epoch']} r_xdet={r['r_xdet']:.3f} flags={r['flags']}")
pdesc = out[out["passed"]]
lines.append(f"ensemble majority (>=5/18): {'YES' if n_pass >= 5 else 'no'} (n_pass={n_pass})")
# control false-rival count (descriptive): controls whose amplitude rivals gate-1a threshold
n_rival = 0
n_ctrl = 0
for _, r in df.iterrows():
    covrms = fnum(r.get("covRMS_hp_1e3")) / 1000.0
    s = str(r.get("shcovs", ""))
    for tok in s.split(";"):
        tok = tok.strip()
        if tok:
            n_ctrl += 1
            try:
                c = float(tok)
            except Exception:
                continue
            if c > 0 and np.sqrt(c) >= covrms / 2 and np.isfinite(covrms):
                n_rival += 1
lines.append(f"control amplitudes >= covRMS/2 (gate-1a rival scale): {n_rival}/{n_ctrl} control realisations (descriptive)")
passers = ",".join(out[out["passed"]]["det"].astype(str))
lines.append(f"passers: {passers if passers else '(none)'}")
with open(f"{W}/analyze_report.txt", "w") as fh:
    fh.write("\n".join(lines) + "\n")
print("\n".join(lines))
