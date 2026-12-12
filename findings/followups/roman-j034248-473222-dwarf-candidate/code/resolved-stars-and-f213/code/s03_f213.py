"""Item 2, the low F213 flux of N1433_r_0392: tests F1-F3 of RULES_followup_2026-12-12.md.
F1 sky-annulus scale; F2 recovery of smooth models with the object's F184 flux injected into the F213 (and F184) cells;
F3 F213/F184 and F158/F184 of the other extended objects on the NGC 1433 vetting list, same apertures.
usage: s03_f213.py     output: work/dwarfgal/sbf/f213_tests.txt, f213_other_objects.csv, f213_injections.csv"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, json, warnings, numpy as np, pandas as pd
from scipy import ndimage as ndi
warnings.simplefilter("ignore"); sys.path.insert(0, "code/dwarfgal"); import dwlib; from s01_sbf import PIX, UJY, smooth_model
O = "work/dwarfgal/sbf"; RE = 4.27; V = {"e1": dict(f158="03032001001001", f184="03032001002001", f213="03032001004001"), "e2": dict(f158="05033001001001", f184="05033001002001", f213="05033001004001")}; L = []
def P(s=""): L.append(s); print(s, flush=True)
def rmap(shape, x, y): yy, xx = np.ogrid[:shape[0], :shape[1]]; return np.hypot(yy - y, xx - x)
def phot(im, x, y, re_px, rin=3, rout=5, plane=False, mask=None):
    """flux inside 2 Re minus sky from the annulus (median, or a plane fitted to the unmasked annulus pixels); uJy"""
    h = int(rout * re_px) + 3; xi, yi = int(round(x)), int(round(y)); c = im[yi - h:yi + h + 1, xi - h:xi + h + 1]
    if c.shape != (2 * h + 1, 2 * h + 1): return np.nan
    r = rmap(c.shape, h + x - xi, h + y - yi) / re_px; g = np.isfinite(c) if mask is None else np.isfinite(c) & ~mask[yi - h:yi + h + 1, xi - h:xi + h + 1]; a = (r < 2) & g; s = (r > rin) & (r < rout) & g
    if a.sum() < 0.5 * (r < 2).sum() or s.sum() < 100: return np.nan
    if plane:
        yy, xx = np.nonzero(s); v = c[s]; k = np.abs(v - np.median(v)) < 3 * 1.4826 * np.median(np.abs(v - np.median(v))); A = np.c_[xx[k], yy[k], np.ones(k.sum())]; co = np.linalg.lstsq(A, v[k], rcond=None)[0]; ya, xa = np.nonzero(a); sky = co[0] * xa + co[1] * ya + co[2]; return float((c[a] - sky).mean() * (r < 2).sum())
    return float((c[a].mean() - np.median(c[s])) * (r < 2).sum())
im = {}; pos = None
for e in V:
    for f, v in V[e].items(): im[e, f] = np.load("%s/cand_%s_%s.npy" % (O, f, v)).astype("f4") * UJY; im[e, f][im[e, f] == 0] = np.nan; J = json.load(open("%s/cand_%s_%s.json" % (O, f, v))); pos = (J["x"], J["y"])
x0, y0 = pos; re_px = RE / PIX
# compact-source mask from the F158 image of each epoch (sources brighter than 25.5 AB in 0.2 arcsec apertures, grown by 0.5 arcsec)
mask = {}
for e in V:
    z = np.nan_to_num(im[e, "f158"]); H = z - ndi.gaussian_filter(z, 1.5 / PIX); A = ndi.uniform_filter(H, 7) * 49; mask[e] = ndi.binary_dilation(A > 3631e6 * 10 ** (-0.4 * 25.5) * 0.6, iterations=9)
P("F1  flux of the object inside 2 Re (uJy) for different sky estimates; compact sources masked from the F158 image of the same epoch")
P("    epoch filter   annulus 3-5 Re   5-8 Re   8-12 Re   plane 3-8 Re   unmasked 3-5 Re")
T1 = {}
for e in V:
    for f in ("f158", "f184", "f213"):
        v = [phot(im[e, f], x0, y0, re_px, 3, 5, mask=mask[e]), phot(im[e, f], x0, y0, re_px, 5, 8, mask=mask[e]), phot(im[e, f], x0, y0, re_px, 8, 12, mask=mask[e]), phot(im[e, f], x0, y0, re_px, 3, 8, plane=True, mask=mask[e]), phot(im[e, f], x0, y0, re_px, 3, 5)]
        T1[e, f] = v; P("    %s    %s   %8.2f %8.2f %8.2f %8.2f %8.2f" % (e, f, *v))
# F2 injections of a smooth model with the F184 flux of the object, measured the same way (annulus 3-5 Re, masked)
rows = []; n = int(14 * re_px) // 2 * 2
for e in V:
    ftot = T1[e, "f184"][0] / 0.848; mod = smooth_model(n, re_px, ftot, 0.87, 0.8); g = np.arange(-12, 13) * 5.0 * re_px
    for a in g:
        for b in g:
            x, y = x0 + a, y0 + b
            if np.hypot(a, b) < 12 * re_px or not (n < x < 5000 - n and n < y < 5000 - n) or len([1 for r_ in rows if r_["epoch"] == e]) >= 40: continue
            xi, yi = int(round(x)), int(round(y)); out = dict(epoch=e, x=xi, y=yi, f_in_2re=ftot * 0.848)
            for f in ("f184", "f213"):
                c = im[e, f][yi - n // 2:yi + n // 2, xi - n // 2:xi + n // 2]; b0 = phot(im[e, f], xi, yi, re_px, mask=mask[e]); im[e, f][yi - n // 2:yi + n // 2, xi - n // 2:xi + n // 2] = c + mod; b1 = phot(im[e, f], xi, yi, re_px, mask=mask[e]); im[e, f][yi - n // 2:yi + n // 2, xi - n // 2:xi + n // 2] = c; out[f + "_blank"] = b0; out[f + "_inj"] = b1
            if np.isfinite(out["f213_inj"]) and np.isfinite(out["f184_inj"]): rows.append(out)
I = pd.DataFrame(rows); I.to_csv(O + "/f213_injections.csv", index=False); P(); P("F2  smooth models with the object's F184 flux injected at comparison positions, same photometry")
for e in V:
    k = I[I.epoch == e]; obj213, obj184 = T1[e, "f213"][0], T1[e, "f184"][0]
    P("    %s: %d positions; injected %.2f uJy; recovered F213 mean %.2f rms %.2f (blank apertures mean %+.2f rms %.2f); F184 mean %.2f rms %.2f; object F213 %.2f, F184 %.2f" % (e, len(k), k.f_in_2re.iloc[0], k.f213_inj.mean(), k.f213_inj.std(), k.f213_blank.mean(), k.f213_blank.std(), k.f184_inj.mean(), k.f184_inj.std(), obj213, obj184))
    exp213 = 0.7 * obj184; P("        deficit of the object against F184 flux: %.2f uJy = %.1f sigma of the F213 blank-aperture scatter; fraction of injections recovered as low as the object: %.3f" % (obj184 - obj213, (obj184 - obj213) / k.f213_blank.std(), float((k.f213_inj <= obj213).mean())))
# F3 other extended objects of the vetting list (classes G and D), epoch 1, apertures of 2 Re, unmasked, annulus 3-5 Re
K = pd.read_csv("work/dwarfgal/N1433/vet_class.csv"); F = pd.read_csv("work/dwarfgal/N1433/fits_b16.csv").set_index("id"); rows = []
for cid in K[K.cls.isin(["G", "D"])].id:
    f = F.loc[cid]; out = dict(id=cid, cls=K.set_index("id").cls[cid], re_as=f.re_as, mu_e=f.mu_e_mean)
    for filt, v in V["e1"].items():
        c, cell, (x, y) = dwlib.coadd_cutout(1089, v, f.fit_ra, f.fit_dec, 5.6 * f.re_as)
        out[filt] = phot(c * UJY, x, y, f.re_as / PIX) if c is not None else np.nan
    rows.append(out); print(out, flush=True)
T = pd.DataFrame(rows); T["r213_184"] = T.f213 / T.f184; T["r158_184"] = T.f158 / T.f184; T.to_csv(O + "/f213_other_objects.csv", index=False); g = T[(T.f184 > 5) & np.isfinite(T.r213_184)]; o = g[g.id != "N1433_r_0392"]
P(); P("F3  other extended objects of the NGC 1433 vetting list (classes G and D, F184 flux > 5 uJy), epoch 1, unmasked 2 Re apertures: %d objects" % len(o))
P("    F213/F184: median %.2f, 16-84%% %.2f to %.2f, minimum %.2f; F158/F184: median %.2f; this object: F213/F184 %.2f, F158/F184 %.2f" % (o.r213_184.median(), *np.percentile(o.r213_184, [16, 84]), o.r213_184.min(), o.r158_184.median(), float(g[g.id == "N1433_r_0392"].r213_184.iloc[0]) if (g.id == "N1433_r_0392").any() else np.nan, float(g[g.id == "N1433_r_0392"].r158_184.iloc[0]) if (g.id == "N1433_r_0392").any() else np.nan))
lo = o[o.mu_e >= 24.5]; P("    the %d with <mu>e(F158) >= 24.5: F213/F184 median %.2f, range %.2f to %.2f" % (len(lo), lo.r213_184.median(), lo.r213_184.min(), lo.r213_184.max()))
open(O + "/f213_tests.txt", "w").write("\n".join(L) + "\n")
