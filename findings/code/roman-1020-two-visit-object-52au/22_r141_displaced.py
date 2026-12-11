"""Rules (a) and (b) of work/movers/r141/RULES_r141_vetting_2026-12-11.txt: displaced-track control with the static sky masked,
and reference photometry at the other visit, from the products of 19_r141_pixels.py.
usage: 22_r141_displaced.py -> work/movers/r141/displaced_masked.txt, displaced_offsets_v1.csv, displaced_offsets_v2.csv, displaced.png"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlib
OUT = mlib.W + "/r141"; F = pd.read_csv(OUT + "/pixels_forced.csv"); Z = np.load(OUT + "/pixels_cutouts.npz"); CFG = mlib.stares(); L = []; H = 64; yy, xx = np.mgrid[:2 * H + 1, :2 * H + 1]
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); L.append(s)
RINGS = (8, 12, 16, 20, 24, 30, 36, 42, 48); OFF = np.array([(0.0, 0.0)] + [(0.11 * r * np.sin(a), 0.11 * r * np.cos(a)) for r in RINGS for a in np.linspace(0, 2 * np.pi, 24, endpoint=False)])    # sky offsets (E, N) arcsec; first = on-track
def ap(im, cx, cy):
    m = np.hypot(xx - cx, yy - cy) <= 2.0; v = im[m]; return np.nansum(v) if (len(v) and np.isfinite(v).mean() > 0.8) else np.nan
def fluxes(setname):
    """(n_exp, 217) aperture sums at the on-track position and the 216 displaced sky offsets, non-F213 exposures; returns k, array"""
    g = F[(F.set == setname) & (F.filt != "f213")].sort_values("k"); A = []
    for r in g.itertuples():
        im = Z["%s|%02d|%s" % (setname, r.k, r.filt)].astype(float); im = im - np.nanmedian(im); dx = r.jxE * OFF[:, 0] + r.jxN * OFF[:, 1]; dy = r.jyE * OFF[:, 0] + r.jyN * OFF[:, 1]
        A.append([ap(im, H + r.fx + a, H + r.fy + b) for a, b in zip(dx, dy)])
    return g, np.array(A)
def norm(A, use):
    """per-exposure normalisation by the median and robust scatter of the displaced offsets flagged in `use` (bool, 217; index 0 ignored)"""
    u = use.copy(); u[0] = False; med = np.nanmedian(A[:, u], axis=1); sg = 1.4826 * np.nanmedian(np.abs(A[:, u] - med[:, None]), axis=1); return (A - med[:, None]) / sg[:, None]
def stack(S, minfrac=0.8):
    n = np.isfinite(S).sum(0); st = np.nansum(S, axis=0) / np.sqrt(np.maximum(n, 1)); st[n < max(2, minfrac * S.shape[0])] = np.nan; return st
def catmask(vtrack, vother):
    """offsets farther than max(1.0", 3 FWHM) from every catalogue source (S/N >= 10 in >= 3 non-F213 exposures of the other visit)"""
    c = CFG[{1: "1020_1024_r141", 2: "1020_1101_r141"}[vother]]; g = F[(F.set == "v%d_track" % vtrack)].sort_values("k"); ra0, dec0 = g.ra.mean(), g.dec.mean(); rows = []
    for e in c["exps"]:
        if e["filt"] == "f213": continue
        d = pd.read_parquet("%s/%s_%s.parquet" % (c["catdir"], e["exp"], e["filt"]), columns=["ra", "dec", "psf_flux", "psf_flux_err", "fwhm", "kron_flux"] if False else ["ra", "dec", "psf_flux", "psf_flux_err", "fwhm"])
        x, y = mlib.tan_project(d.ra.values, d.dec.values, ra0, dec0); m = (np.hypot(x, y) < 12) & (d.psf_flux / d.psf_flux_err >= 10).values; rows.append(pd.DataFrame(dict(x=x[m], y=y[m], fwhm=d.fwhm.values[m], flux=d.psf_flux.values[m], sn=(d.psf_flux / d.psf_flux_err).values[m])))
    A = pd.concat(rows, ignore_index=True); src = []; used = np.zeros(len(A), bool)
    for i in np.argsort(-A.flux.values):
        if used[i]: continue
        j = np.where((np.hypot(A.x - A.x[i], A.y - A.y[i]) < 0.3) & ~used)[0]; used[j] = True
        if len(j) >= 3: src.append((A.x[j].median(), A.y[j].median(), max(1.0, 3 * float(np.nanmedian(A.fwhm[j]))), float(A.flux[j].median()), len(j), float(np.nanmedian(A.fwhm[j]))))
    tx, ty = mlib.tan_project(g.ra.values, g.dec.values, ra0, dec0); ok = np.ones(len(OFF), bool)
    for sx, sy, rad, fl, n, fw in src: ok &= np.array([(np.hypot(tx + o[0] - sx, ty + o[1] - sy) > rad).all() for o in OFF])
    return ok, src, (tx.mean(), ty.mean())
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(2, 3, figsize=(12, 8)); verdict = {}
for v, vo in ((1, 2), (2, 1)):
    date = {1: "2026-10-24", 2: "2026-11-01"}; P("== visit %d (%s); reference = visit %d (%s) at the same sky positions" % (v, date[v], vo, date[vo]))
    gt, At = fluxes("v%d_track" % v); gr, Ar = fluxes("v%dpos_on_v%d" % (v, vo)); allu = np.ones(len(OFF), bool)
    # (b) reference photometry
    fr = F[(F.set == "v%dpos_on_v%d" % (v, vo))]; q = fr[fr.filt != "f213"]; ft = F[F.set == "v%d_track" % v]; qt = ft[ft.filt != "f213"]
    P("(b) forced photometry, non-F213: on the track in visit %d: %d exposures, S/N %s; >= 3 sigma in %d, stacked %.1f" % (v, len(qt), " ".join("%.1f" % s for s in qt.sn), (qt.sn >= 3).sum(), qt.sn.sum() / np.sqrt(len(qt))))
    P("    same sky positions in visit %d: %d exposures cover them (F213: %d), S/N %s; >= 3 sigma in %d, >= 5 sigma in %d, stacked %.2f; largest %.1f; median flux %.0f nJy against %.0f nJy on the track" % (
        vo, len(q), len(fr) - len(q), " ".join("%.1f" % s for s in q.sn), (q.sn >= 3).sum(), (q.sn >= 5).sum(), q.sn.sum() / np.sqrt(max(len(q), 1)), q.sn.max() if len(q) else np.nan, q.flux.median(), qt.flux.median()))
    if len(q) < 6: vb = "not possible"
    else: vb = "PASS" if ((q.sn >= 5).sum() == 0 and (q.sn >= 3).mean() < 0.15 and q.sn.sum() / np.sqrt(len(q)) < 3) else "FAIL"
    P("    rule (b): %s" % vb)
    # (a) displaced control
    Sr = norm(Ar, allu); st_r = stack(Sr); clean = np.isfinite(st_r) & (np.abs(st_r) < 3); on_clean = bool(clean[0]); cd = clean.copy(); cd[0] = False
    S_un = norm(At, allu); st_un = stack(S_un); S_m = norm(At, cd if cd.sum() >= 10 else allu); st_m = stack(S_m); dm = st_m[1:][cd[1:]]; du = st_un[1:]
    P("(a) unmasked, 216 offsets: on-track stack %.1f; displaced max %.1f, %d of %d >= on-track; per-exposure on-track S/N %s" % (st_un[0], np.nanmax(du), int((du >= st_un[0]).sum()), int(np.isfinite(du).sum()), " ".join("%.1f" % s for s in S_un[:, 0])))
    P("    static-sky mask from visit %d (%d exposures): reference stack at the on-track position %.2f (clean: %s); offsets evaluated %d, masked %d (|ref stack| >= 3; largest %.1f), clean %d" % (
        vo, Ar.shape[0], st_r[0], on_clean, int(np.isfinite(st_r[1:]).sum()), int((np.abs(st_r[1:]) >= 3).sum()), np.nanmax(np.abs(st_r[1:])), int(cd.sum())))
    P("    masked: on-track stack %.1f; clean displaced: max %.1f, median %.2f, robust rms %.2f, %d of %d >= on-track; per-exposure on-track S/N %s (>= 3 in %d of %d)" % (
        st_m[0], np.nanmax(dm), np.nanmedian(dm), 1.4826 * np.nanmedian(np.abs(dm - np.nanmedian(dm))), int((dm >= st_m[0]).sum()), int(np.isfinite(dm).sum()), " ".join("%.1f" % s for s in S_m[:, 0]), (S_m[:, 0] >= 3).sum(), S_m.shape[0]))
    masked_hi = st_un[1:][~cd[1:] & np.isfinite(st_un[1:])]; P("    the masked offsets on the track cut-outs (unmasked normalisation): %d, of which %d >= on-track; the offsets >= on-track that are NOT masked: %d" % (len(masked_hi), int((masked_hi >= st_un[0]).sum()), int((st_un[1:][cd[1:]] >= st_un[0]).sum())))
    va = "PASS" if (cd.sum() >= 100 and on_clean and st_m[0] >= 5 and (dm >= st_m[0]).sum() == 0) else "FAIL"; P("    rule (a): %s%s" % (va, "" if cd.sum() >= 100 else " (fewer than 100 clean offsets)"))
    okc, src, tc = catmask(v, vo); okd = okc.copy(); okd[0] = False; S_c = norm(At, okd if okd.sum() >= 10 else allu); st_c = stack(S_c); dc = st_c[1:][okd[1:]]
    P("    catalogue mask (not pass/fail): %d sources within 12 arcsec in visit %d: %s; offsets kept %d; on-track position kept: %s; on-track stack %.1f; kept displaced max %.1f, %d >= on-track" % (
        len(src), vo, "; ".join("(%+.1f, %+.1f) arcsec, %.0f nJy, FWHM %.2f, n=%d" % (s[0] - tc[0], s[1] - tc[1], s[3], s[5], s[4]) for s in sorted(src, key=lambda s: np.hypot(s[0] - tc[0], s[1] - tc[1]))[:6]), int(okd.sum()), bool(okc[0]), st_c[0], np.nanmax(dc) if len(dc) else np.nan, int((dc >= st_c[0]).sum())))
    pd.DataFrame(dict(dE=OFF[:, 0], dN=OFF[:, 1], ref_stack=st_r, clean=clean, cat_clean=okc, track_stack_unmasked=st_un, track_stack_masked=st_m)).to_csv("%s/displaced_offsets_v%d.csv" % (OUT, v), index=False); verdict[v] = (va, vb)
    for j, (nm, g_, setn) in enumerate((("track, visit %d" % v, gt, "v%d_track" % v), ("same sky positions, visit %d" % vo, gr, "v%dpos_on_v%d" % (v, vo)))):
        st = []
        for r in g_.itertuples(): im = Z["%s|%02d|%s" % (setn, r.k, r.filt)].astype(float); im = im - np.nanmedian(im); st.append(im / (1.4826 * np.nanmedian(np.abs(im)) + 1e-9))
        a = ax[v - 1, j]; a.imshow(np.nanmedian(np.array(st), 0), origin="lower", cmap="gray", vmin=-1, vmax=6, interpolation="nearest"); a.set_title("%s: median of %d cut-outs (detector frame)" % (nm, len(st)), fontsize=8)
        r0 = g_.iloc[len(g_) // 2]; dx = r0.jxE * OFF[:, 0] + r0.jxN * OFF[:, 1]; dy = r0.jyE * OFF[:, 0] + r0.jyN * OFF[:, 1]
        a.scatter(H + dx[1:][cd[1:]], H + dy[1:][cd[1:]], s=14, facecolors="none", edgecolors="tab:green", lw=0.5); a.scatter(H + dx[1:][~cd[1:]], H + dy[1:][~cd[1:]], s=14, marker="x", color="tab:red", lw=0.6); a.set_xticks([]); a.set_yticks([])
    a = ax[v - 1, 2]; a.hist(dm[np.isfinite(dm)], bins=30, color="0.6", label="clean displaced (%d)" % np.isfinite(dm).sum()); a.axvline(st_m[0], color="tab:orange", label="on track %.1f" % st_m[0]); a.set_xlabel("stacked S/N"); a.legend(fontsize=7); a.set_title("visit %d: masked displaced-track control" % v, fontsize=8)
fig.tight_layout(); fig.savefig(OUT + "/displaced.png", dpi=110)
P("verdicts: visit 1 (a) %s (b) %s ; visit 2 (a) %s (b) %s" % (verdict[1][0], verdict[1][1], verdict[2][0], verdict[2][1]))
open(OUT + "/displaced_masked.txt", "w").write("\n".join(L) + "\n")
# ---------------------------------------------------------------- added 2026-12-11 after the results above were seen (not a pre-registered rule):
# does the source move within a visit at pixel level?  In exposure k the aperture is also placed where the track is at the exposure
# of the same visit farthest away in time (same sky position at a different time, >= 0.9 arcsec away); a static source would be there.
L2 = []
for v in (1, 2):
    g = F[(F.set == "v%d_track" % v) & (F.filt != "f213")].sort_values("k").reset_index(drop=True); offs = pd.read_csv("%s/displaced_offsets_v%d.csv" % (OUT, v)); cd = offs.clean.values.copy(); cd[0] = False; S0 = []; S1 = []; seps = []
    for i, r in g.iterrows():
        im = Z["v%d_track|%02d|%s" % (v, r.k, r.filt)].astype(float); im = im - np.nanmedian(im); dx = r.jxE * OFF[:, 0] + r.jxN * OFF[:, 1]; dy = r.jyE * OFF[:, 0] + r.jyN * OFF[:, 1]
        fd = np.array([ap(im, H + r.fx + a, H + r.fy + b) for a, b in zip(dx, dy)]); med = np.nanmedian(fd[cd]); sg = 1.4826 * np.nanmedian(np.abs(fd[cd] - med))
        j = int(np.argmax(np.abs(g.mjd.values - r.mjd))); o = g.iloc[j]; sE = (o.ra - r.ra) * np.cos(np.radians(r.dec)) * 3600; sN = (o.dec - r.dec) * 3600
        S0.append((fd[0] - med) / sg); S1.append((ap(im, H + r.fx + r.jxE * sE + r.jxN * sN, H + r.fy + r.jyE * sE + r.jyN * sN) - med) / sg); seps.append(np.hypot(sE, sN))
    S0 = np.array(S0); S1 = np.array(S1); ok = np.array(seps) >= 0.9
    L2.append("moving-versus-static test, visit %d: %d exposures with the other position >= 0.9 arcsec away (%.2f-%.2f arcsec): stack at the moving position %.1f, at the position occupied at the other end of the visit %.1f (per exposure: %s)" % (
        v, ok.sum(), np.min(np.array(seps)[ok]), np.max(seps), S0[ok].sum() / np.sqrt(ok.sum()), np.nansum(S1[ok]) / np.sqrt(np.isfinite(S1[ok]).sum()), " ".join("%.1f" % s for s in S1[ok])))
for s in L2: print(s)
open(OUT + "/displaced_masked.txt", "a").write("added after the results were seen (not a pre-registered rule):\n" + "\n".join(L2) + "\n")
