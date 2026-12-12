"""Channel A step 4: Roman view of each excess star. For every candidate (csv with id, ra, dec, pmra, pmdec at Gaia
epoch 2016.0) finds the imaging exposures whose real detector footprint (wcsinfo.s_region of the _wcs.asdf) contains
the star at epoch 2026.8, downloads the L4 per-exposure catalogue (all sources within 60 arcsec are kept), and for up
to NIMG exposures (longest first, one per filter and visit) downloads the L2 cal image, keeps a 301x301 pixel stamp
(data, dq) and deletes the image. Measures per stamp: r_blind (radius inside which more than 20 percent of the pixels
in an annulus are flagged saturated / do-not-use / NaN, floor 0.5 arcsec) and the 5 sigma point-source limit versus
radius after subtracting the azimuthal median profile (aperture r = 0.2 arcsec, encircled energy from the catalogue
metadata). Writes work/dyson/chanA/roman/<id>_{exposures.csv,neighbours.csv,contrast.csv,stamps.npz,<exp>.png}.
usage: a07_roman_neighbours.py <candidates.csv> [NIMG=2] [nworkers=2]"""
import sys, os, re, json, warnings, numpy as np, pandas as pd, asdf, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "code/dyson"); sys.path.insert(0, "code"); from a_lib import *; import s3util
warnings.simplefilter("ignore")
RO = OUT + "/roman"; TMP = OUT + "/tmp"; os.makedirs(RO, exist_ok=True); os.makedirs(TMP, exist_ok=True); HALF = 150; PXS = 0.11
V = pd.read_csv("work/transients/followup/CT1_third_roman_visits.csv"); V = V[(V.exposure_type == "WFI_IMAGE") & ~V.filt.isin(["grism", "prism"])].drop_duplicates("exp").reset_index(drop=True)
V["ra1"] = V.ra_ref; V["dec1"] = V.dec_ref; V["roll"] = V.roll_ref
_keys = None
def keys():
    global _keys
    if _keys is None:
        _keys = {}
        for l in open(OUT + "/l4_cat_keys.tsv"):
            k = l.split("\t")[0]; m = re.match(r"roman/public/(\d+)/L4/(r\d{19})_(\d{4})_wfi(\d\d)_(f\d{3})_cat\.parquet", k)
            if m: _keys.setdefault((m.group(2), int(m.group(4))), []).append((m.group(1), m.group(2) + "_" + m.group(3), m.group(5)))
    return _keys
def inpoly1(x, y, P): return bool(_inpoly_arr(np.array([x]), np.array([y]), P)[0])
from a_lib import _inpoly as _inpoly_arr
def exposures_for(ra, dec, F=None):
    """all (prog, exp, det, filt) whose s_region contains the position; candidates from the modelled layout with 90 arcsec tolerance"""
    F = F or Footprint(V); pts = [(ra, dec)] + [(ra + dx / 3600 / np.cos(np.radians(dec)), dec + dy / 3600) for dx, dy in ((90, 0), (-90, 0), (0, 90), (0, -90), (64, 64), (-64, 64), (64, -64), (-64, -64))]
    cand = set(); L = F.L
    d0 = sep_arcsec(V.ra1.values, V.dec1.values, ra, dec) / 3600.0
    for j in np.where(d0 < 0.8)[0]:
        r = V.iloc[j]; t = np.radians(r.roll)
        for (a, d) in pts:
            xi, eta = tp(np.array([a]), np.array([d]), r.ra1, r.dec1); u = xi * np.cos(t) - eta * np.sin(t); v = xi * np.sin(t) + eta * np.cos(t)
            for det, P in L.items():
                if _inpoly_arr(u, v, P)[0]: cand.add((r.visit, det))
    out = []; K = keys()
    for (visit, det) in sorted(cand):
        for (prog, exp, filt) in K.get((visit, det), []):
            wk = "roman/public/%s/L2/%s_wfi%02d_%s_wcs.asdf" % (prog, exp, det, filt); wf = s3util.get(wk, OUT + "/wcs/" + os.path.basename(wk))
            # s_region, exposure time and start time are read from the YAML header as text (opening the gwcs object of
            # every candidate exposure with asdf was the bottleneck); the full WCS is opened only for the stamps
            hd = open(wf, "rb").read(200000).decode("utf-8", "replace"); m1 = re.search(r"s_region: (?:'|\")?(POLYGON[^\n'\"]*(?:\n\s+[-\d. ]+)*)", hd)
            if not m1: continue
            c = np.array([float(x) for x in re.findall(r"[-+]?\d+\.\d+", m1.group(1))]).reshape(-1, 2); xi, eta = tp(c[:, 0], c[:, 1], ra, dec)
            if _inpoly_arr(np.array([0.0]), np.array([0.0]), np.c_[xi, eta])[0]:
                me = re.search(r"\n\s+exposure_time: ([\d.]+)", hd); ms = re.search(r"exposure:(?:\n\s+.*)*?\n\s+start_time: !time/time-[\d.]+ ([\dT:.-]+)", hd) or re.search(r"start_time: !time/time-[\d.]+ ([\dT:.-]+)", hd)
                out.append(dict(prog=prog, exp=exp, det=det, filt=filt, exptime=float(me.group(1)) if me else np.nan, start=ms.group(1) if ms else "", visit=visit))
    return pd.DataFrame(out)
def cat_near(e, ra, dec, rad=60.0):
    k = "roman/public/%s/L4/%s_wfi%02d_%s_cat.parquet" % (e.prog, e.exp, e.det, e.filt); f = s3util.get(k, TMP + "/" + os.path.basename(k)); t = pq.read_table(f); md = {a.decode(): b.decode(errors="replace") for a, b in (t.schema.metadata or {}).items()}; t = t.to_pandas(); os.remove(f)
    t["ab"] = 31.4 - 2.5 * np.log10(t.kron_flux.clip(lower=1e-3)); st = (t.ab > 16.5) & (t.ab < 20) & (t.warning_flags == 0) & (t.psf_flags == 0)
    r50 = t.fluxfrac_radius_50[st]; med = float(np.median(r50)) if st.sum() > 20 else np.nan; sig = float(1.4826 * np.median(np.abs(r50 - med))) if st.sum() > 20 else np.nan
    ok = (t.kron_flux / t.kron_flux_err > 4.5) & (t.kron_flux / t.kron_flux_err < 5.5); depth = float(np.median(t.ab[ok])) if ok.sum() > 5 else np.nan
    t["sep"] = sep_arcsec(t.ra.values, t.dec.values, ra, dec); n = t[t.sep < rad].copy(); n["r50_locus"] = med; n["r50_sig"] = sig; n["extended_rule"] = n.fluxfrac_radius_50 > med + 3 * sig
    n["exp"] = e.exp; n["det"] = e.det; n["filt"] = e.filt; n["depth5_kron_ab"] = depth
    n["pa"] = np.degrees(np.arctan2((n.ra - ra) * np.cos(np.radians(dec)), n.dec - dec)) % 360
    cols = ["exp", "det", "filt", "sep", "pa", "ra", "dec", "x_centroid", "y_centroid", "ab", "kron_flux", "kron_flux_err", "psf_flux", "aper02_flux", "aper04_flux", "aper08_flux", "fwhm", "fluxfrac_radius_50", "sharpness", "is_extended", "extended_rule", "r50_locus", "r50_sig", "image_flags", "psf_flags", "warning_flags", "depth5_kron_ab"]
    ee = md.get("source_catalog.ee_fractions", ""); return n[cols].sort_values("sep"), depth, ee
def stamp(e, ra, dec):
    """301x301 stamp of data and dq. Pixels are read with HTTP range requests (a_range, verified identical to a full
    download on a test star); the WCS is the wcs_l2 of the small _wcs.asdf. Falls back to downloading the whole file."""
    import a_range, requests
    k = "roman/public/%s/L2/%s_wfi%02d_%s_cal.asdf" % (e.prog, e.exp, e.det, e.filt); wk = k.replace("_cal.asdf", "_wcs.asdf"); wf = s3util.get(wk, OUT + "/wcs/" + os.path.basename(wk)); out = {}
    with asdf.open(wf) as a:
        w = a["roman"]["wcs_l2"]; x, y = w.invert(ra, dec); xn, yn = w.invert(ra, dec + 1 / 3600.0); xe, ye = w.invert(ra + 1 / 3600.0 / np.cos(np.radians(dec)), dec)
    ix, iy = int(round(float(x))), int(round(float(y)))
    try:
        size = int(requests.head(a_range.B + k, headers=a_range.UA, timeout=60).headers["Content-Length"]); o = a_range.rows(k, size, iy - HALF, iy + HALF + 1); arr = {kk: (o[kk][0], o[kk][1]) for kk in ("data", "dq")}; out["how"] = "range"
    except Exception as ex:
        p = TMP + "/" + os.path.basename(k); s3util.get(k, p)
        with asdf.open(p) as af: arr = {kk: (np.asarray(af["roman"][kk]).copy(), 0) for kk in ("data", "dq")}
        os.remove(p); out["how"] = "full (%s)" % type(ex).__name__
    for kk in ("data", "dq"):
        a, r0 = arr[kk]; s = np.zeros((2 * HALF + 1, 2 * HALF + 1), np.uint32 if kk == "dq" else np.float32)
        if kk == "data": s[:] = np.nan
        else: s[:] = 1
        y0, y1, x0, x1 = max(iy - HALF, r0), min(iy + HALF + 1, r0 + a.shape[0]), max(ix - HALF, 0), min(ix + HALF + 1, a.shape[1])
        if y1 > y0 and x1 > x0: s[y0 - (iy - HALF):y1 - (iy - HALF), x0 - (ix - HALF):x1 - (ix - HALF)] = a[y0 - r0:y1 - r0, x0:x1]
        out[kk] = s
    out["north"] = np.array([float(xn) - float(x), float(yn) - float(y)]); out["east"] = np.array([float(xe) - float(x), float(ye) - float(y)]); out["xy"] = np.array([float(x) - (ix - HALF), float(y) - (iy - HALF)]); out["pixarea_sr"] = np.nan
    return out
def calfactor(st, nb):
    """nJy per (data unit x pixel), from the pipeline catalogue's aper04 fluxes of neighbours 3-16 arcsec away (S/N>20,
    r=0.4 arcsec sum, sky in the 2.4-2.8 arcsec annulus, same as the catalogue). Fallback: 51.6 (measured on a test stamp)."""
    d = st["data"].astype(float); yy, xx = np.mgrid[:d.shape[0], :d.shape[1]]; no, ea, xy = st["north"], st["east"], st["xy"]; f = []
    for r in nb.itertuples():
        if r.sep < 3 or r.sep > 16 or not np.isfinite(r.aper04_flux) or r.aper04_flux < 2000 or r.warning_flags != 0: continue
        dn = r.sep * np.cos(np.radians(r.pa)); de = r.sep * np.sin(np.radians(r.pa)); x = xy[0] + dn * no[0] + de * ea[0]; y = xy[1] + dn * no[1] + de * ea[1]
        if not (26 < x < d.shape[1] - 26 and 26 < y < d.shape[0] - 26): continue
        rr = np.hypot(xx - x, yy - y); sky = np.nanmedian(d[(rr > 21.8) & (rr < 25.5)]); s = np.nansum((d - sky)[rr < 3.636])
        if s > 0: f.append(r.aper04_flux / s)
    return (float(np.median(f)), len(f)) if len(f) >= 2 else (51.6, 0)
def contrast(st, ee02=0.70, cal=51.6):
    d = st["data"].astype(float); dq = st["dq"]; yy, xx = np.mgrid[:d.shape[0], :d.shape[1]]; r = np.hypot(xx - st["xy"][0], yy - st["xy"][1]) * PXS
    bad = ~np.isfinite(d) | ((dq & 0b11) != 0)       # bit 0 do-not-use, bit 1 saturated
    rows = []; res = np.full(d.shape, np.nan); edges = np.concatenate([np.arange(0, 3, 0.25), np.arange(3, 16.01, 0.5)])
    for a, b in zip(edges[:-1], edges[1:]):
        m = (r >= a) & (r < b); g = m & ~bad; fb = bad[m].mean() if m.sum() else 1.0
        if g.sum() > 10:
            med = np.median(d[g]); res[g] = d[g] - med; sig = 1.4826 * np.median(np.abs(d[g] - med))
        else: med = np.nan; sig = np.nan
        # pixel units are calibrated empirically against the pipeline catalogue (calfactor)
        f = cal; npix = np.pi * (0.2 / PXS) ** 2; lim = 5 * sig * np.sqrt(npix) * f / ee02
        rows.append(dict(r_in=a, r_out=b, frac_bad=fb, median_dn=med, sigma_dn=sig, cal_njy_per_dn=cal, lim5_ab=31.4 - 2.5 * np.log10(lim) if lim > 0 else np.nan))
    c = pd.DataFrame(rows); blind = c[c.frac_bad > 0.2]; rb = max(0.5, float(blind.r_out.max()) if len(blind) else 0.5); return c, rb, res
def png(st, res, fn, title, nb=None):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(11, 5.6)); d = st["data"]; x0, y0 = st["xy"]
    for a, im, lab in ((ax[0], d, "cal image (asinh)"), (ax[1], res, "azimuthal median removed")):
        v = im[np.isfinite(im)]; lo, hi = (np.percentile(v, 5), np.percentile(v, 99.5)) if len(v) else (0, 1)
        a.imshow(np.arcsinh((im - lo) / max(hi - lo, 1e-9) * 10), origin="lower", cmap="gray_r", vmin=0, vmax=np.arcsinh(10)); a.set_title(lab, fontsize=9)
        for rad, col in ((6, "tab:orange"), (12, "tab:red")): a.add_patch(plt.Circle((x0, y0), rad / PXS, fill=False, color=col, lw=0.8))
        n = st["north"] / np.hypot(*st["north"]); e = st["east"] / np.hypot(*st["east"]); a.plot([20, 20 + 25 * n[0]], [20, 20 + 25 * n[1]], "b-"); a.text(20 + 30 * n[0], 20 + 30 * n[1], "N", color="b", fontsize=8); a.plot([20, 20 + 25 * e[0]], [20, 20 + 25 * e[1]], "g-"); a.text(20 + 30 * e[0], 20 + 30 * e[1], "E", color="g", fontsize=8)
        a.set_xticks([]); a.set_yticks([])
    fig.suptitle(title + "   circles: 6 and 12 arcsec", fontsize=9); fig.tight_layout(); fig.savefig(fn, dpi=75); plt.close(fig)
def one(c, NIMG):
    cid = str(c.id); dt = 2026.8 - 2016.0; ra = c.ra + (c.pmra if np.isfinite(c.pmra) else 0) * dt / 3.6e6 / np.cos(np.radians(c.dec)); dec = c.dec + (c.pmdec if np.isfinite(c.pmdec) else 0) * dt / 3.6e6
    if os.path.exists(RO + "/%s_done" % cid): return cid, "cached"
    E = exposures_for(ra, dec)
    if not len(E): open(RO + "/%s_done" % cid, "w").write("no exposure"); return cid, "no exposure covers it"
    E.to_csv(RO + "/%s_exposures.csv" % cid, index=False); N = []; deps = {}
    Eu = E.sort_values("exptime", ascending=False)
    for e in Eu.groupby("filt").head(4).itertuples():        # catalogues: up to 4 exposures per filter
        try: n, dep, ee = cat_near(e, ra, dec); N.append(n); deps[e.exp + "_%02d" % e.det] = dep
        except Exception as ex: print(cid, "catalogue failed", e.exp, ex)
    if N: pd.concat(N).to_csv(RO + "/%s_neighbours.csv" % cid, index=False)
    pick = Eu.drop_duplicates(["filt", "visit"]).drop_duplicates("filt", keep="first") if NIMG <= 1 else pd.concat([Eu.drop_duplicates("filt"), Eu.drop_duplicates(["filt", "visit"])]).drop_duplicates(["exp", "det"])
    S = {}; C = []; rbs = []
    for e in pick.head(NIMG).itertuples():
        try:
            st = stamp(e, ra, dec); nb = [n for n in N if len(n) and n.exp.iloc[0] == e.exp]; cf, ncf = calfactor(st, nb[0]) if nb else (51.6, 0)
            con, rb, res = contrast(st, cal=cf); con["n_cal_stars"] = ncf; con["exp"] = e.exp; con["filt"] = e.filt; con["r_blind"] = rb; C.append(con); rbs.append(rb)
            tag = "%s_wfi%02d_%s" % (e.exp, e.det, e.filt); S[tag + "_data"] = st["data"]; S[tag + "_dq"] = st["dq"]; S[tag + "_xy"] = st["xy"]; S[tag + "_north"] = st["north"]; S[tag + "_east"] = st["east"]
            png(st, res, RO + "/%s_%s.png" % (cid, tag), "%s  %s  %s  t=%.0fs  r_blind=%.2f\"" % (cid, tag, e.start[:10], e.exptime, rb))
        except Exception as ex: print(cid, "stamp failed", e.exp, repr(ex))
    if S: np.savez_compressed(RO + "/%s_stamps.npz" % cid, **S)
    if C: pd.concat(C).to_csv(RO + "/%s_contrast.csv" % cid, index=False)
    open(RO + "/%s_done" % cid, "w").write("ok"); return cid, "%d exposures, filters %s, %d stamps, r_blind %s" % (len(E), ",".join(sorted(E.filt.unique())), len(rbs), ["%.2f" % x for x in rbs])
if __name__ == "__main__":
    Cd = pd.read_csv(sys.argv[1], dtype={"id": str}); NIMG = int(sys.argv[2]) if len(sys.argv) > 2 else 2; nw = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    keys()
    with ThreadPoolExecutor(nw) as ex:
        for cid, msg in ex.map(lambda c: one(c, NIMG), list(Cd.itertuples())): print(cid, msg, flush=True)
