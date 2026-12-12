"""Pixel-level check of statistic-2 survivors: per exposure, the best fit of TWO point sources (both positions free on a 0.25-pixel grid within
+-0.165 arcsec of the track position, both fluxes free and positive) against the best single one, in the r < 0.3 arcsec core of the unregistered
image. A real blended companion gives the same relative offset (sky orientation) and flux ratio in every exposure; a model mismatch (trail
length, PSF) gives offsets along the direction of motion or scattered. The same fit is run on fake singles (star + blank + photon noise at the
target's flux) of the same exposures.
usage: A9_two_psf.py sid [sid ...] | list.txt [--tag _pop]  -> work/satellite/A9_two_psf<tag>.csv, A9_two_psf<tag>.txt"""
import sys, numpy as np, pandas as pd
tag = sys.argv[sys.argv.index("--tag") + 1] if "--tag" in sys.argv else ""; want = [a for a in sys.argv[1:] if a not in ("--tag", tag)]
if len(want) == 1 and want[0].endswith(".txt"): want = open(want[0]).read().split()
sys.argv = ["A3_companions.py", "--sid", "__none__"]; sys.path.insert(0, "code/satellite")
import A3_companions as A
from scipy import ndimage
W = "work/satellite"; out = open(W + "/A9_two_psf%s.txt" % tag, "w"); rows = []; rng = np.random.default_rng(9); SH = np.array(A.SHG)
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); out.write(s + "\n")
def two(I, e):
    v = I[A.win][A.CORE]; ok = np.isfinite(v)
    if ok.sum() < 0.8 * len(v): return None
    B = e["bank"][:, ok]; vv = v[ok]; G = B @ B.T; b = B @ vv; g = np.diag(G); s1 = np.maximum(b, 0) ** 2 / g; i1 = int(np.argmax(s1)); chi1 = (vv * vv).sum() - s1[i1]
    det = g[:, None] * g[None, :] - G ** 2; det = np.where(det > 1e-6 * g[:, None] * g[None, :], det, np.inf); a1 = (g[None, :] * b[:, None] - G * b[None, :]) / det; a2 = (g[:, None] * b[None, :] - G * b[:, None]) / det
    red = a1 * b[:, None] + a2 * b[None, :]; red = np.where((a1 > 0) & (a2 > 0) & (a1 >= a2), red, -np.inf); j = np.unravel_index(np.argmax(red), red.shape); chi2 = (vv * vv).sum() - red[j]
    d = SH[j[1]] - SH[j[0]]; return dict(chi1=chi1 / e["so"] ** 2, chi2=chi2 / e["so"] ** 2, npix=int(ok.sum()), dE=-d[1] * A.PIX, dN=d[0] * A.PIX, fr=float(a2[j] / a1[j]), amp=float(a1[j] + a2[j]))
for sid in want:
    E = A.build(sid); f0 = [A.fitpos(e["O"], e) for e in E]; r0 = E[0]["r"]; pa = np.degrees(np.arctan2(r0.rateE, r0.rateN)) % 180
    say("\n%s: %d exposures, motion (%.2f, %.2f) arcsec/h, position angle of motion %.0f deg, trail %.2f arcsec" % (sid, len(E), r0.rateE, r0.rateN, pa, np.hypot(r0.rateE, r0.rateN) * r0.exptime / 3600))
    res = []
    for e, f in zip(E, f0):
        if not np.isfinite(f[0]) or f[0] / e["Ferr"] < 8: continue
        t = two(e["O"], e)
        if t is None: continue
        fk = []
        for q in range(12):
            if not e["blank"] or not e["B"]: break
            j = rng.integers(len(e["B"])); nat, fx, fy = e["BN"][j]; pn = A.resample(rng.normal(0, 1, nat.shape) * np.sqrt(e["kap"] * np.maximum(f[0] * nat, 0)), e["J"], fx, fy); key = list(e["blank"])[rng.integers(len(e["blank"]))]
            tf = two(f[0] * ndimage.shift(e["B"][j], (rng.uniform(-1, 1), rng.uniform(-1, 1)), order=1) + np.nan_to_num(pn) + e["blank"][key], e)
            if tf: fk.append(tf)
        dchi = t["chi1"] - t["chi2"]; fd = np.array([x["chi1"] - x["chi2"] for x in fk]); ffr = np.array([x["fr"] for x in fk]); sep = np.hypot(t["dE"], t["dN"]); pac = np.degrees(np.arctan2(t["dE"], t["dN"])) % 360
        r = dict(sid=sid, exp=e["r"].exp, filt=e["r"].filt, t_h=e["r"].t_h, sn=f[0] / e["Ferr"], chi1_n=t["chi1"] / t["npix"], chi2_n=t["chi2"] / t["npix"], dchi=dchi, fake_dchi_med=float(np.median(fd)) if len(fd) else np.nan, fake_dchi_max=float(fd.max()) if len(fd) else np.nan,
                 fake_chi1_n=float(np.median([x["chi1"] / x["npix"] for x in fk])) if fk else np.nan, sep=sep, pa=pac, dE=t["dE"], dN=t["dN"], fr=t["fr"], fake_fr_med=float(np.median(ffr)) if len(ffr) else np.nan, fake_sep_med=float(np.median([np.hypot(x["dE"], x["dN"]) for x in fk])) if fk else np.nan)
        rows.append(r); res.append(r)
        say("  %s %s t %.2f S/N %5.1f | single chi2/n %6.2f (fakes %5.2f) two %6.2f | gain %7.1f (fakes median %5.1f max %6.1f) | second at %.3f arcsec PA %3.0f, flux ratio %.2f (fakes: sep %.3f, ratio %.2f)" % (
            r["exp"][-9:], r["filt"], r["t_h"], r["sn"], r["chi1_n"], r["fake_chi1_n"], r["chi2_n"], dchi, r["fake_dchi_med"], r["fake_dchi_max"], sep, pac, r["fr"], r["fake_sep_med"], r["fake_fr_med"]))
    if len(res) >= 3:
        d = pd.DataFrame(res); ang = np.radians(d.pa.values); wv = d.sep.values; cx, cy = np.mean(d.dE), np.mean(d.dN); sc = np.sqrt(np.mean((d.dE - cx) ** 2 + (d.dN - cy) ** 2)); dpa = np.abs(((d.pa % 180) - pa + 90) % 180 - 90)
        say("  summary: %d exposures with S/N >= 8; exposures where the gain exceeds every fake: %d; mean offset (%.3f, %.3f) arcsec, scatter %.3f; median |PA - PA of motion| %.0f deg (0 = along the trail); median flux ratio %.2f" % (
            len(d), int((d.dchi > d.fake_dchi_max).sum()), cx, cy, sc, np.median(dpa), d.fr.median()))
pd.DataFrame(rows).to_csv(W + "/A9_two_psf%s.csv" % tag, index=False)
