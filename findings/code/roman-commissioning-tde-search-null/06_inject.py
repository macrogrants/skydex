"""Injection of point sources at galaxy nuclei, through the same stamps -> photometry -> difference chain.
usage: 06_inject.py <field> [--n 6000] [--seed 1]
1. effective PSF per filter: bright unsaturated compact sources (ext < 0.2, fwhm small, AB 18.5-21) of the field's own stamps, sky-subtracted,
   normalised to their sum within 1.0 arcsec, accumulated on a 4x oversampled grid at their registered sub-pixel positions
   -> work/tde/<field>/epsf.npz (one array per filter) and epsf_check.csv (encircled energy at 0.2/0.3/0.4/0.6 arcsec).
2. targets: random extended sample objects (ext > 0.5) with >= 2 good measurements at >= 2 epochs in some filter.  Each gets ONE injection:
   a random epoch pair (a, b), sign (source present at b only = brightening, or at a only = fading), an AB magnitude drawn uniformly in
   [20.5, 26.5] in the first search filter and a colour (blue filter minus red filter) drawn uniformly in [-2.1, 0.5] (-2.0 is the Rayleigh-Jeans limit for F062-F158); position = the object's
   position plus a random offset of up to 0.03 arcsec.  The PSF is added to every stamp of the 'on' epoch in both filters, scaled by that
   detector-exposure's zero point at the object's position (so run 04_diff.py on the un-injected data first).
3. output: stamps_inj/ (same format as stamps/), inj_truth.csv.  Then run 03_measure.py --tag inj, 04_diff.py --tag inj --model base."""
import sys, glob, argparse, tdelib as L
from tdelib import np, pd, os, json
from scipy import ndimage as ndi
ap = argparse.ArgumentParser(); ap.add_argument("field"); ap.add_argument("--n", type=int, default=6000); ap.add_argument("--seed", type=int, default=1)
ap.add_argument("--tag", default="inj"); ap.add_argument("--mag", default="20.5,26.5"); ap.add_argument("--psf-only", action="store_true")
a = ap.parse_args(); field = a.field; F = L.FIELDS[field]; OUT = L.field_dir(field); SD = OUT + "/stamps"; ID = OUT + "/stamps_" + a.tag; os.makedirs(ID, exist_ok=True)
rng = np.random.default_rng(a.seed); H = L.HALF; NS = L.NS; OS = 4; NP = NS * OS
S = pd.read_parquet(OUT + "/sample.parquet").set_index("oid"); files = sorted(glob.glob(SD + "/*.npz"))
filt_of = lambda f: os.path.basename(f)[:-4][26:]
# ---------------- 1. effective PSF
pf = OUT + "/epsf.npz"
if not os.path.exists(pf):
    # version 2 (2026-12-12): the first version averaged a handful of stars per cell in fields with few clean stars (c1020: 5-12, hltds1062:
    # 4-13 per cell) and took any positive total as normalisation, which let single bad stamps through (hltds1062 F129: encircled energy 0.36
    # at 0.2 arcsec, cells of -6 to +4).  Now: more stars (AB 17.5-21.5), only stamps whose flux within 1 arcsec is measured at S/N > 40,
    # flagged pixels are left out one by one instead of rejecting the stamp (the core within 3 pixels must be clean), and each cell is the
    # MEDIAN of its samples.
    star = set(S.index[(S.ext < 0.2) & (S.fwhm < 0.45) & (S.m04 > 17.5) & (S.m04 < 21.5) & (S.nn > 3.0)]); acc = {}; nst = {}; rows = []
    yy, xx = np.mgrid[0:NS, 0:NS]
    for f in files:
        fl_ = filt_of(f); z = np.load(f); m = np.isin(z["oid"], list(star))
        if fl_ not in acc: acc[fl_] = [[], []]; nst[fl_] = 0
        st = z["stamp"][m].astype(float); fg = z["flag"][m]; x = z["x"][m]; y = z["y"][m]
        for k in range(len(st)):
            cx = x[k] - np.rint(x[k]) + H; cy = y[k] - np.rint(y[k]) + H; r = np.hypot(xx - cx, yy - cy); flg = (fg[k] & (L.BAD | L.SUSPECT | L.F_JUMP)) > 0
            if flg[r < 3].any() or not np.isfinite(st[k]).all(): continue
            sky, rms = L.clipped(st[k][(r >= L.RING_IN) & (r <= L.RING_OUT) & ~flg]); v = st[k] - sky; ap = (r <= 1.0 / L.PIX) & ~flg; tot = v[ap].sum()
            if not np.isfinite(tot) or not np.isfinite(rms) or tot <= 40 * rms * np.sqrt(ap.sum()) or v.max() > 5e4 or v.max() > 0.6 * tot: continue
            ix = np.rint((xx - cx) * OS + NP // 2).astype(int); iy = np.rint((yy - cy) * OS + NP // 2).astype(int); ok = (ix >= 0) & (ix < NP) & (iy >= 0) & (iy < NP) & ~flg
            acc[fl_][0].append((iy[ok] * NP + ix[ok]).astype(np.int32)); acc[fl_][1].append((v[ok] / tot).astype(np.float32)); nst[fl_] += 1
    E = {}
    for fl_ in acc:
        g = pd.DataFrame(dict(c=np.concatenate(acc[fl_][0]), v=np.concatenate(acc[fl_][1]))).groupby("c").v.agg(["median", "size"])
        e = np.full(NP * NP, np.nan); e[g.index.values] = g["median"].values; e = e.reshape(NP, NP); cnt = np.zeros(NP * NP); cnt[g.index.values] = g["size"].values; cnt = cnt.reshape(NP, NP)
        py, px = np.mgrid[0:NP, 0:NP]; rr = np.hypot(px - NP // 2, py - NP // 2) / OS * L.PIX
        # cells with fewer than 5 samples are filled from their neighbours; beyond 0.6 arcsec the wings are smoothed over 5 x 5 cells
        bad = ~np.isfinite(e) | (cnt < 5); e[bad] = 0; w = ndi.uniform_filter((~bad).astype(float), 3); sm = ndi.uniform_filter(e, 3) / np.maximum(w, 1e-6); e = np.where(bad, sm, e)
        w5 = ndi.uniform_filter((~bad).astype(float), 5); s5 = ndi.uniform_filter(np.where(bad, 0, e), 5) / np.maximum(w5, 1e-6); e = np.where(rr > 0.6, s5, e)
        tot = e[rr <= 1.0].sum() / OS ** 2
        rows.append(dict(filt=fl_, n_stamps=nst[fl_], n_min=int(cnt[rr < 0.5].min()), n_med=int(np.median(cnt[rr < 0.5])), norm=tot, min_cell=float(e.min() / tot), max_cell=float(e.max() / tot),
                         **{"ee%02d" % round(R * 10): e[rr <= R].sum() / OS ** 2 / tot for R in (0.2, 0.3, 0.4, 0.6)}))
        E[fl_] = e / tot
    np.savez_compressed(pf, **E); pd.DataFrame(rows).to_csv(OUT + "/epsf_check.csv", index=False); print(pd.DataFrame(rows).to_string(index=False))
E = dict(np.load(pf))
if a.psf_only: sys.exit(0)
def psf_stamp(filt, cx, cy):
    """effective PSF sampled at the pixel centres of a stamp whose source sits at (cx, cy)"""
    yy, xx = np.mgrid[0:NS, 0:NS]; return ndi.map_coordinates(E[filt], [(yy - cy) * OS + NP // 2, (xx - cx) * OS + NP // 2], order=1, mode="constant", cval=0.0)
# ---------------- 2. targets
P = pd.read_parquet(OUT + "/phot.parquet", columns=["oid", "filt", "epoch", "nbad03", "registered"]); P = P[(P.nbad03 == 0) & P.registered.fillna(False).astype(bool)]
n_e = P.groupby(["oid", "filt", "epoch"]).size().reset_index(name="n"); n_e = n_e[n_e.n >= 2]
ok = n_e.groupby(["oid", "filt"]).epoch.apply(lambda v: sorted(set(v))).reset_index(); ok = ok[ok.epoch.str.len() >= 2]
ok = ok[ok.oid.isin(S.index[S.ext > 0.5])]
objs = ok.drop_duplicates("oid").sample(min(a.n, ok.oid.nunique()), random_state=a.seed)
m0, m1 = [float(v) for v in a.mag.split(",")]; filts = F["filts"]; T_ = []
for r in objs.itertuples():
    eps = list(r.epoch); i, j = sorted(rng.choice(len(eps), 2, replace=False)); sign = int(rng.choice([1, -1])); mag = rng.uniform(m0, m1); col = rng.uniform(-2.1, 0.5)
    th = rng.uniform(0, 2 * np.pi); rad = rng.uniform(0, 0.03)
    T_.append(dict(oid=r.oid, ea=eps[i], eb=eps[j], sign=sign, on_epoch=eps[j] if sign > 0 else eps[i], dxi=rad * np.cos(th), deta=rad * np.sin(th),
                   **{"mag_" + filts[0]: mag, "mag_" + filts[1]: mag - col}))
T_ = pd.DataFrame(T_).set_index("oid"); T_.to_csv(OUT + "/%s_truth.csv" % a.tag); print("targets", len(T_))
# ---------------- 3. injected stamp files
ZP = pd.read_csv(OUT + "/expmeta_zp.csv")
for f in files:
    fl_ = filt_of(f); z = np.load(f); m = np.isin(z["oid"], T_.index.values)
    if not m.any(): continue
    meta = pd.read_csv(f.replace(".npz", ".meta.csv")).set_index("det"); o = {k: z[k][m] for k in z.files}; st = o["stamp"].astype(np.float32)
    ep = meta.epoch.reindex(o["det"]).values; t = T_.loc[o["oid"]]
    on = t.on_epoch.values == ep; flux = 10 ** ((31.4 - t["mag_" + fl_].values) / 2.5); jac = o["jac"]
    # the injected source goes through the same exposure-to-exposure throughput differences as a real one: its flux is multiplied by the
    # zero point of this detector-exposure at this position (from 04_diff.py of the un-injected data), which the photometry later divides out
    zq = pd.DataFrame(dict(de=[os.path.basename(f)[:25] + "_%d" % d_ for d_ in o["det"]], filt=fl_, x=o["x"], y=o["y"])); flux = flux * L.zp_eval(zq, ZP, "03")
    for k in np.where(on)[0]:
        dx = jac[k, 0] * t.dxi.values[k] + jac[k, 1] * t.deta.values[k]; dy = jac[k, 2] * t.dxi.values[k] + jac[k, 3] * t.deta.values[k]
        cx = o["x"][k] - np.rint(o["x"][k]) + H + dx; cy = o["y"][k] - np.rint(o["y"][k]) + H + dy
        st[k] += (flux[k] * psf_stamp(fl_, cx, cy)).astype(np.float32)
    o["stamp"] = np.clip(st, -6e4, 6e4).astype(np.float16)
    np.savez_compressed("%s/%s" % (ID, os.path.basename(f)), **o); meta.reset_index().to_csv("%s/%s" % (ID, os.path.basename(f).replace(".npz", ".meta.csv")), index=False)
print("injected stamp files written to", ID)
