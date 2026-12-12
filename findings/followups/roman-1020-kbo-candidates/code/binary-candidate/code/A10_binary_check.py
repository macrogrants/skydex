"""Checks C1, C3, C4 of amendment 9 for a target whose single-source fits fail (default 1020_1024_r156_S5_003 = SH-R1020-007), with two
comparison targets. Two point sources with a common relative offset: for every exposure and every relative offset on a 0.25-pixel grid
(0.01375 arcsec; both positions free within +-0.165 arcsec of the track position, both fluxes free and positive) the gain in chi-square
over the best single source; gains are summed over exposures (per filter, per half, per dither position, all).
The offset is that of the northern component from the southern one, so the flux ratio (north/south) keeps its meaning between exposures.
C3: single source with a free smear (length 0-0.5 arcsec, any angle) in place of the known trail.
usage: A10_binary_check.py [sid ...] -> work/satellite/A10_binary_check.txt, A10_<sid>_gainmap.npy, A10_<sid>_exposures.csv, A10_<sid>_stack.npz"""
import sys, numpy as np, pandas as pd
want = sys.argv[1:] or ["1020_1024_r156_S5_003", "1020_1024_r156_S5_000", "1020_1024_r156_S5_006"]; sys.argv = ["A3_companions.py", "--sid", "__none__"]; sys.path.insert(0, "code/satellite")
import A3_companions as A
from scipy import ndimage
from scipy.signal import fftconvolve
W = "work/satellite"; out = open(W + "/A10_binary_check.txt", "w"); SH = np.array(A.SHG); q = np.round(SH / 0.25).astype(int); nq = 25
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); out.write(s + "\n")
dy = q[None, :, 0] - q[:, None, 0]; dx = q[None, :, 1] - q[:, None, 1]; half = (dy > 0) | ((dy == 0) & (dx > 0)); key = ((dy + 24) * 49 + (dx + 24))          # pair (i, j): offset of j from i
def gains(I, e):
    v = I[A.win][A.CORE]; ok = np.isfinite(v)
    if ok.sum() < 0.8 * len(v): return None
    B = e["bank"][:, ok]; vv = v[ok]; G = B @ B.T; b = B @ vv; g = np.diag(G); s1 = np.maximum(b, 0) ** 2 / g; red1 = s1.max()
    det = g[:, None] * g[None, :] - G ** 2; det = np.where(det > 1e-6 * g[:, None] * g[None, :], det, np.inf); a1 = (g[None, :] * b[:, None] - G * b[None, :]) / det; a2 = (g[:, None] * b[None, :] - G * b[:, None]) / det
    red = np.where((a1 > 0) & (a2 > 0) & half, a1 * b[:, None] + a2 * b[None, :], -np.inf); gm = np.full(49 * 49, -np.inf); np.maximum.at(gm, key.ravel(), red.ravel())
    # flux ratio (north/south) at the best pair of each offset
    order = np.argsort(red.ravel()); rk = np.full(49 * 49, np.nan); rk[key.ravel()[order]] = (a2 / np.maximum(a1, 1e-30)).ravel()[order]
    return dict(gm=(gm - red1).reshape(49, 49) / e["so"] ** 2, ratio=rk.reshape(49, 49), chi1=((vv * vv).sum() - red1) / e["so"] ** 2, npix=int(ok.sum()), vv=vv, ok=ok)
OFFY, OFFX = np.mgrid[-24:25, -24:25]; SEP = np.hypot(OFFY, OFFX) * 0.25 * A.PIX; PA = np.degrees(np.arctan2(-OFFX, OFFY)) % 360          # east = -x
def best(gsum):
    g = np.where(np.isfinite(gsum), gsum, -np.inf); j = np.unravel_index(np.argmax(g), g.shape); return j, float(g[j]), float(SEP[j]), float(PA[j] % 180)
kern_cache = {}
def smear_fit(I, e):
    """best single source with a free smear: returns chi2, length, angle"""
    v = I[A.win][A.CORE]; ok = np.isfinite(v); vv = v[ok]; bestc = (np.inf, 0, 0); P0 = e["P0"]
    for L in np.arange(0, 0.501, 0.05):
        for ang in (np.arange(0, 180, 15) if L > 0 else [0]):
            K = A.trail_kernel(np.sin(np.radians(ang)), np.cos(np.radians(ang)), L) if L > 0 else None; M = fftconvolve(P0, K, mode="same") if K is not None else P0; M = M / M[A.RR < 0.6].sum()
            sub = M[A.NH - A.WB - 4:A.NH + A.WB + 5, A.NH - A.WB - 4:A.NH + A.WB + 5]
            for sy in np.arange(-1.5, 1.51, 0.5):
                for sx in np.arange(-1.5, 1.51, 0.5):
                    m = ndimage.shift(sub, (sy, sx), order=1)[4:-4, 4:-4][A.CORE][ok]; a = max(m @ vv / (m @ m), 0); c = ((vv - a * m) ** 2).sum()
                    if c < bestc[0]: bestc = (c, L, ang)
    return bestc[0] / e["so"] ** 2, bestc[1], bestc[2]
for sid in want:
    E = A.build(sid); r0 = E[0]["r"]; pam = np.degrees(np.arctan2(r0.rateE, r0.rateN)) % 180; rows = []; GM = []
    say("\n=== %s: %d exposures; motion %.3f arcsec/h at position angle %.1f deg; trail %.3f arcsec" % (sid, len(E), np.hypot(r0.rateE, r0.rateN), pam, np.hypot(r0.rateE, r0.rateN) * r0.exptime / 3600))
    for e in E:
        f = A.fitpos(e["O"], e)
        if not np.isfinite(f[0]) or f[0] / e["Ferr"] < 8: continue
        gdict = gains(e["O"], e)
        if gdict is None: continue
        j, gmax, sep, pa = best(gdict["gm"]); c3 = smear_fit(e["O"], e) if sid == want[0] else (np.nan, np.nan, np.nan)
        rows.append(dict(exp=e["r"].exp, filt=e["r"].filt, t_h=e["r"].t_h, x=e["r"].x, y=e["r"].y, sn=f[0] / e["Ferr"], npix=gdict["npix"], chi1=gdict["chi1"], chi2=gdict["chi1"] - gmax, gain=gmax, sep=sep, pa=pa, ratio_ns=float(gdict["ratio"][j]),
                         chi_smear=c3[0], smear_len=c3[1], smear_pa=c3[2])); GM.append(gdict)
    d = pd.DataFrame(rows); d.to_csv("%s/A10_%s_exposures.csv" % (W, sid), index=False)
    if len(d) < 3: say("  fewer than 3 exposures with S/N >= 8"); continue
    tot = sum(g["gm"] for g in GM); j, gmax, sep, pa = best(tot); np.save("%s/A10_%s_gainmap.npy" % (W, sid), tot.astype(np.float32)); reg = np.isfinite(tot) & (tot >= gmax - 9.0)
    rat = np.array([g["ratio"][j] for g in GM]); gj = np.array([g["gm"][j] for g in GM])
    say("  all %d exposures: best common offset %.3f arcsec at PA %.1f deg (mod 180); summed gain in chi-square %.0f; offsets within 9 of the maximum: separation %.3f-%.3f, PA %.0f-%.0f" % (len(d), sep, pa, gmax, SEP[reg].min(), SEP[reg].max(), (PA[reg] % 180).min(), (PA[reg] % 180).max()))
    say("  chi-square per pixel, single source: median %.2f (range %.2f-%.2f); two sources at the common offset: median %.2f (range %.2f-%.2f)" % ((d.chi1 / d.npix).median(), (d.chi1 / d.npix).min(), (d.chi1 / d.npix).max(), ((d.chi1 - gj) / d.npix).median(), ((d.chi1 - gj) / d.npix).min(), ((d.chi1 - gj) / d.npix).max()))
    say("  flux ratio north/south at the common offset: median %.2f, 16-84%% %.2f-%.2f; per-exposure free offsets: separation median %.3f (scatter %.3f), PA median %.0f (scatter %.0f)" % (np.median(rat), np.percentile(rat, 16), np.percentile(rat, 84), d.sep.median(), d.sep.std(), d.pa.median(), d.pa.std()))
    say("  angle between the pair and the direction of motion: %.0f deg" % (abs((pa - pam + 90) % 180 - 90)))
    say("  C1 per filter:")
    npass = 0
    for f in sorted(d.filt.unique(), key=lambda f: d[d.filt == f].t_h.mean()):
        ii = np.where(d.filt.values == f)[0]; jf, gf, sf, pf = best(sum(GM[i]["gm"] for i in ii)); okf = abs(sf - sep) <= 0.05 and abs((pf - pa + 90) % 180 - 90) <= 20; npass += okf
        say("    %s (%d exposures, S/N %.0f-%.0f): %.3f arcsec, PA %.0f, gain %.0f, ratio N/S %.2f  %s" % (f, len(ii), d.sn.values[ii].min(), d.sn.values[ii].max(), sf, pf, gf, np.median([GM[i]["ratio"][jf] for i in ii]), "agrees" if okf else "DIFFERS"))
    say("    -> %d of %d filters agree with the common offset (rule: at least 6 of 7)" % (npass, d.filt.nunique()))
    h = np.arange(len(d)) < len(d) // 2; r1 = best(sum(GM[i]["gm"] for i in np.where(h)[0])); r2 = best(sum(GM[i]["gm"] for i in np.where(~h)[0]))
    say("  C4 halves in time: first %.3f arcsec PA %.0f (gain %.0f); second %.3f arcsec PA %.0f (gain %.0f)  -> %s" % (r1[2], r1[3], r1[1], r2[2], r2[3], r2[1], "agree" if abs(r1[2] - r2[2]) <= 0.03 and abs((r1[3] - r2[3] + 90) % 180 - 90) <= 15 else "DIFFER"))
    d["dith"] = (d.x > 2500).astype(int) * 2 + (d.y > 2300).astype(int)
    for k, g in d.groupby("dith"):
        ii = np.where(d.dith.values == k)[0]; rk = best(sum(GM[i]["gm"] for i in ii)); say("    detector position x~%.0f y~%.0f (%d exposures): %.3f arcsec PA %.0f (gain %.0f)" % (g.x.mean(), g.y.mean(), len(ii), rk[2], rk[3], rk[1]))
    if sid == want[0]:
        say("  C3 single source with a free smear: chi-square per pixel median %.2f against %.2f for two sources and %.2f for the known trail; fitted smear length median %.2f arcsec, angle median %.0f deg; exposures where the smear fits within 10%% of the two-source fit: %d of %d" % (
            (d.chi_smear / d.npix).median(), (d.chi2 / d.npix).median(), (d.chi1 / d.npix).median(), d.smear_len.median(), d.smear_pa.median(), int((d.chi_smear <= 1.1 * d.chi2).sum()), len(d)))
    # registered stacks for the figure: data, single-source model, residual
    f0 = [A.fitpos(e["O"], e) for e in E]; keep = [i for i, f in enumerate(f0) if np.isfinite(f[0]) and f[0] / E[i]["Ferr"] >= 8]; Ek = [E[i] for i in keep]
    for e, i in zip(Ek, keep): e["Ff"] = f0[i][0]; e["w"] = 1.0
    imgs = [A.fshift(e["O"], -f0[i][1], -f0[i][2]) for e, i in zip(Ek, keep)]; St = np.nanmean([im / e["Ff"] for im, e in zip(imgs, Ek)], axis=0); Mo = np.mean([e["M"] for e in Ek], axis=0); a = np.nansum(St[A.FITR] * Mo[A.FITR]) / np.sum(Mo[A.FITR] ** 2)
    np.savez_compressed("%s/A10_%s_stack.npz" % (W, sid), S=St.astype(np.float32), M=(a * Mo).astype(np.float32), P0=np.mean([e["P0"] for e in Ek], axis=0).astype(np.float32))
    print(d[["exp", "filt", "sn", "chi1", "chi2", "gain", "sep", "pa", "ratio_ns", "chi_smear", "smear_len", "smear_pa"]].round(2).to_string(index=False))
