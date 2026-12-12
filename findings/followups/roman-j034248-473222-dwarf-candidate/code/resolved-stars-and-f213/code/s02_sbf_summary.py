"""Collect the fluctuation measurements (s01_sbf.py) into a table and the distance statement (rules S5-S8).
Zero point and error of each image: mean and scatter of the smooth-model injections with the object's axis ratio
(amendment S-A1). Response: point-source models of known fbar. Zero point of the distance scale: Fornax dwarfs at 19.85 Mpc.
Amendment S-A5 (2026-12-12 09:26 UTC, after seeing the calibrators): control test |zero| < 3 standard errors, and a net signal above
the brightest point-source model is reported as "mbar brighter than 27.0" (censored) instead of an extrapolated number.
usage: s02_sbf_summary.py     output: work/dwarfgal/sbf/sbf_table.csv, sbf_summary.txt"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import glob, json, numpy as np, pandas as pd
O = "work/dwarfgal/sbf"; L = []; DM = lambda d: 5 * np.log10(d * 1e5); AB = lambda f: -2.5 * np.log10(f / 3631e6); FL = lambda m: 3631e6 * 10 ** (-0.4 * m)
def P(s=""): L.append(s); print(s)
def one(csv):
    R = pd.read_csv(csv); J = json.load(open(csv.replace(".csv", ".json"))); o = R[R.kind == "object"].iloc[0]; sq = R[R.kind == "smoothq"].f.dropna(); sr = R[R.kind == "smooth"].f.dropna(); b = R[R.kind == "blank"].f.dropna()
    if len(sq) < 8: return None
    zero, err = sq.mean(), sq.std(); lev = sorted(R.f_true.dropna().unique()); med = np.array([R[R.f_true == f].f.median() - zero for f in lev]); sc = np.array([R[R.f_true == f].f.std() for f in lev])
    return dict(label=J["label"], filt=J["filt"], visit=J["visit"], re_as=J["re_as"], n_place=len(sq), ac=J["ac"], f_obj=o.f, zero=zero, err=err, net=o.f - zero, snr=(o.f - zero) / err, blank_mean=b.mean(), blank_rms=b.std(), smooth_round_mean=sr.mean(), smooth_round_rms=sr.std(),
                flux_2re=o.flux_2re, lev=lev, med=med.tolist(), sc=sc.tolist(), ctrl_z=zero / (err / np.sqrt(len(sq))), net_top=float(med[-1]), mbar_top=AB(lev[-1]))
def raw_of(f, r):
    """expected net raw statistic for a true fbar f (uJy): log-log interpolation of the point-source models, linear response beyond the faintest level"""
    lev = np.array(r["lev"]); med = np.clip(np.array(r["med"]), 1e-7, None)
    if f <= lev[0]: return med[0] * f / lev[0]
    return float(np.exp(np.interp(np.log(f), np.log(lev), np.log(med))))
def f_of(raw, r):
    g = np.logspace(-4.5, -0.8, 600); v = np.array([raw_of(x, r) for x in g]); return float(np.interp(raw, v, g)) if raw > 0 else np.nan
rows = [one(c) for c in sorted(glob.glob(O + "/*_sbf.csv"))]; rows = [r for r in rows if r]; T = pd.DataFrame(rows)
T["ctrl_ok"] = np.abs(T.ctrl_z) < 3; T["in_range"] = T.net <= T.net_top; T["censored_bright"] = (T.snr >= 3) & ~T.in_range
T["mbar"] = [AB(f_of(r["net"], r)) if (r["snr"] >= 3 and r["net"] <= r["net_top"]) else np.nan for r in rows]; T["mbar_lo"] = [AB(f_of(r["net"] + r["err"], r)) if r["snr"] >= 3 else np.nan for r in rows]; T["mbar_hi"] = [AB(f_of(max(r["net"] - r["err"], 1e-7), r)) if r["snr"] >= 3 else np.nan for r in rows]
T["mbar_limit_2sig"] = [AB(f_of(max(r["net"], 0) + 2 * r["err"], r)) for r in rows]; T["resp28"] = [raw_of(FL(28), r) / FL(28) for r in rows]; T["resp30"] = [raw_of(FL(30), r) / FL(30) for r in rows]
T.drop(columns=["lev", "med", "sc", "net_top"]).round(5).to_csv(O + "/sbf_table.csv", index=False)
P("FLUCTUATION STATISTIC PER IMAGE (uJy; zero and error from smooth models with the object's axis ratio injected at comparison positions)")
P("label    filt visit           n   object    zero     err     net   S/N | blank mean  rms | smooth round mean | response at mbar 28, 30 | mbar (>=3 sigma) or 2-sigma limit")
for r, t in zip(rows, T.itertuples()):
    P("%-8s %s %s %2d %+.5f %+.5f %.5f %+.5f %+5.1f | %+.5f %.5f | %+.5f | %.2f %.2f | %s" % (t.label, t.filt, t.visit, t.n_place, t.f_obj, t.zero, t.err, t.net, t.snr, t.blank_mean, t.blank_rms, t.smooth_round_mean, t.resp28, t.resp30, ("mbar brighter than %.2f (above the brightest model)" % t.mbar_top if t.censored_bright else "mbar %.2f (%.2f to %.2f)" % (t.mbar, t.mbar_lo, t.mbar_hi)) if t.snr >= 3 else "fainter than %.2f" % t.mbar_limit_2sig) + ("" if t.ctrl_ok else "  CONTROL FAILED: smooth-model mean %.1f standard errors from zero, not used" % t.ctrl_z))
# calibration on Fornax dwarfs
C = T[T.label.str.startswith("cal")]; cal = pd.read_csv(O + "/calibrators.csv").set_index("label"); P(); P("CALIBRATION: Fornax A field dwarfs, F158, distance 19.85 Mpc (modulus %.2f)" % DM(19.85))
Cu = C[C.ctrl_ok]; det = Cu[(Cu.snr >= 3) & Cu.in_range]; cen = Cu[Cu.censored_bright]; Mb = (det.mbar - DM(19.85)).values
for t in C.itertuples(): P("   %s %-45s Re %.1f mu %.2f : S/N %+.1f  %s%s" % (t.label, str(cal.names[t.label])[:45], t.re_as, cal.mu_e[t.label], t.snr, "" if t.ctrl_ok else "[control failed, not used] ", ("Mbar(F158) brighter than %.2f (censored)" % (t.mbar_top - DM(19.85)) if t.censored_bright else "Mbar(F158) %.2f" % (t.mbar - DM(19.85))) if t.snr >= 3 else "no detection, mbar fainter than %.2f (Mbar fainter than %.2f)" % (t.mbar_limit_2sig, t.mbar_limit_2sig - DM(19.85))))
if len(Mb) >= 3:
    allv = np.sort(np.concatenate([np.full(len(cen), -99.0), Mb])); M0 = float(np.median(allv)); sM = max(float(1.4826 * np.median(np.abs(Mb - np.median(Mb)))), 0.15)
    P("   %d of %d measured calibrators pass the control; %d detected at >= 3 sigma inside the modelled range: Mbar(F158) %s; %d more detected but brighter than the brightest model (censored)" % (len(Cu), len(C), len(Mb), ", ".join("%.2f" % v for v in sorted(Mb)), len(cen)))
    P("   zero point: censored median %.2f AB, robust scatter of the measured values %.2f, measured range %.2f to %.2f" % (M0, sM, Mb.min(), Mb.max()))
else: M0, sM = np.nan, np.nan; P("   fewer than 3 calibrators detected: no empirical zero point")
# the candidate
K = [r for r in rows if r["label"] == "cand"]; P(); P("CANDIDATE N1433_r_0392")
okc = dict(zip(zip(T.label, T.filt, T.visit), T.ctrl_ok))
for filt in ("f158", "f129", "f106"):
    k = [r for r in K if r["filt"] == filt and okc[(r["label"], r["filt"], r["visit"])]]
    if not k: continue
    w = np.array([1 / r["err"] ** 2 for r in k]); net = float(np.sum([r["net"] for r in k] * w) / w.sum()); err = float(1 / np.sqrt(w.sum())); P("   %s: %d images; net %s ; combined %+.5f +- %.5f uJy (%.1f sigma)" % (filt, len(k), ", ".join("%+.5f+-%.5f" % (r["net"], r["err"]) for r in k), net, err, net / err))
    for d in (9.04, 18.63, 50.0, 100.0):
        if filt != "f158" or not np.isfinite(M0): continue
        out = []
        for dM in (-sM, 0, sM):
            pred = float(np.sum([raw_of(FL(M0 + dM + DM(d)), r) for r in k] * w) / w.sum()); out.append((pred, (net - pred) / err))
        P("      at %6.2f Mpc: mbar %.2f, expected net %.5f (%.5f to %.5f for the calibration scatter): measurement is %+.1f sigma from it (%+.1f to %+.1f)" % (d, M0 + DM(d), out[1][0], out[2][0], out[0][0], out[1][1], out[0][1], out[2][1]))
    if filt == "f158" and np.isfinite(M0):
        lim = np.mean([f_of(max(net, 0) + 2 * err, r) for r in k]); DL = lambda M: 10 ** ((AB(lim) - M + 5) / 5) / 1e6; P("      2-sigma limit: fbar < %.5f uJy, mbar > %.2f, i.e. distance > %.1f Mpc for the zero point %.2f; > %.1f Mpc for the faintest measured calibrator (%.2f), > %.1f for the brightest (%.2f); at 9.04 Mpc the limit needs Mbar fainter than %.2f" % (lim, AB(lim), DL(M0), M0, DL(Mb.max()), Mb.max(), DL(Mb.min()), Mb.min(), AB(lim) - DM(9.04)))
        if net / err >= 3: f = np.mean([f_of(net, r) for r in k]); P("      detection: mbar %.2f -> distance %.1f Mpc" % (AB(f), 10 ** ((AB(f) - M0 + 5) / 5) / 1e6))
open(O + "/sbf_summary.txt", "w").write("\n".join(L) + "\n")
