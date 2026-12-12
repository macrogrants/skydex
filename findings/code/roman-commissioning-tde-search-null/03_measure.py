"""Aperture photometry of every stamp at the object's (registered) position.
usage: 03_measure.py <field> [--tag name]
Per stamp: sky = clipped median of the ring 1.0-1.4 arcsec (bad pixels excluded); aperture sums (5x5 sub-sampled circular apertures) of radius
0.2, 0.3, 0.4, 0.6 arcsec; counts of never-use pixels (DO_NOT_USE/DEAD, SATURATED, HOT), suspect pixels (WARM, LOW_QE, OTHER_BAD_PIXEL)
and JUMP_DET pixels inside 0.3 and 0.6 arcsec; the same four apertures at two positions displaced by 0.6 arcsec (control); first-moment centroid of the sky-subtracted light within 0.3 arcsec (offset from the nominal position).
Output: work/tde/<field>/phot[_<tag>].parquet (one row per object x detector-exposure), expmeta[_<tag>].csv (one row per detector-exposure)."""
import sys, glob, argparse, tdelib as L
from tdelib import np, pd, os
ap = argparse.ArgumentParser(); ap.add_argument("field"); ap.add_argument("--tag", default=""); a = ap.parse_args()
OUT = L.field_dir(a.field); sfx = "_" + a.tag if a.tag else ""; SD = OUT + "/stamps" + sfx
RADII = [0.2, 0.3, 0.4, 0.6]; H = L.HALF; NS = L.NS
YY, XX = np.mgrid[0:NS, 0:NS].astype(np.float32); SUB = L._SUB.astype(np.float32)
def measure(z):
    st = z["stamp"].astype(np.float32); fl = z["flag"]; x = z["x"]; y = z["y"]; n = len(x)
    cx = (x - np.rint(x) + H).astype(np.float32)[:, None, None]; cy = (y - np.rint(y) + H).astype(np.float32)[:, None, None]
    r = np.hypot(XX[None] - cx, YY[None] - cy); bad = (fl & L.BAD) > 0
    # ring sky by row-wise sorting (pixels that can never be in the ring are dropped first)
    cand = (np.hypot(XX - H, YY - H) >= L.RING_IN - 0.8) & (np.hypot(XX - H, YY - H) <= L.RING_OUT + 0.8); ci = np.flatnonzero(cand.ravel())
    rc = r.reshape(n, -1)[:, ci]; vc = st.reshape(n, -1)[:, ci]; ring = (rc >= L.RING_IN) & (rc <= L.RING_OUT) & ~bad.reshape(n, -1)[:, ci]
    ar = np.arange(n)
    def med_mad(mask):
        cnt = mask.sum(1); v = np.where(mask, vc, np.inf); v.sort(axis=1); med = v[ar, np.clip(cnt // 2, 0, v.shape[1] - 1)]
        dv = np.where(mask, np.abs(vc - med[:, None]), np.inf); dv.sort(axis=1); md = 1.4826 * dv[ar, np.clip(cnt // 2, 0, v.shape[1] - 1)]
        med = np.where(cnt > 0, med, np.nan); md = np.where(cnt > 0, md, np.nan); return med, md, cnt
    with np.errstate(all="ignore"):
        for _ in range(2):
            med, s, cnt = med_mad(ring); ring &= np.abs(vc - med[:, None]) <= 3 * s[:, None] + 1e-9
        sky, rms, nring = med_mad(ring)
    o = dict(sky=sky, skyrms=rms, nring=nring)
    d = st - sky[:, None, None]
    # apertures: central 17x17 pixels only (largest radius 0.6 arcsec = 5.5 px)
    C0, C1 = H - 8, H + 9; dc = d[:, C0:C1, C0:C1]; flc = fl[:, C0:C1, C0:C1]; badc = bad[:, C0:C1, C0:C1]; Xc = XX[None, C0:C1, C0:C1]; Yc = YY[None, C0:C1, C0:C1]
    for R in RADII:
        rp = R / L.PIX; w = np.zeros(dc.shape, np.float32)
        for dy in SUB:
            for dx in SUB: w += ((Xc + dx - cx) ** 2 + (Yc + dy - cy) ** 2) <= rp * rp
        w /= 25.0; nm = "%02d" % round(R * 10)
        o["f" + nm] = (dc * w).sum(axis=(1, 2)); o["npix" + nm] = w.sum(axis=(1, 2))
        if R in (0.3, 0.6):
            inap = w > 0
            o["nbad" + nm] = (inap & badc).sum(axis=(1, 2)); o["nsus" + nm] = (inap & ((flc & L.SUSPECT) > 0)).sum(axis=(1, 2)); o["njump" + nm] = (inap & ((flc & L.F_JUMP) > 0)).sum(axis=(1, 2))
        if R == 0.3:
            wp = np.where(inap & ~badc, np.clip(dc, 0, None), 0); tot = wp.sum(axis=(1, 2)) + 1e-9
            o["mx"] = (wp * (Xc - cx)).sum(axis=(1, 2)) / tot; o["my"] = (wp * (Yc - cy)).sum(axis=(1, 2)) / tot
            o["peak"] = np.where(inap, dc, -np.inf).max(axis=(1, 2))
    # displaced-aperture control: the same apertures 0.6 arcsec away along +x (d1) and +y (d2) of the detector, same ring sky (3x3 sub-sampling,
    # 17x17-pixel window shifted by 5 pixels towards the displaced position)
    SUB3 = np.array([-1 / 3, 0, 1 / 3], np.float32); off = 0.6 / L.PIX
    for tag, (ox, oy, sx, sy) in (("d1", (off, 0.0, 5, 0)), ("d2", (0.0, off, 0, 5))):
        ya, yb, xa, xb = C0 + sy, C1 + sy, C0 + sx, C1 + sx; dd = d[:, ya:yb, xa:xb]; Xd = XX[None, ya:yb, xa:xb]; Yd = YY[None, ya:yb, xa:xb]
        for R in RADII:
            rp = R / L.PIX; w = np.zeros(dd.shape, np.float32)
            for dy in SUB3:
                for dx in SUB3: w += ((Xd + dx - cx - ox) ** 2 + (Yd + dy - cy - oy) ** 2) <= rp * rp
            w /= 9.0; nm = "%02d" % round(R * 10); o["f%s_%s" % (nm, tag)] = (dd * w).sum(axis=(1, 2))
            if R == 0.3: o["nbad03_" + tag] = ((w > 0) & bad[:, ya:yb, xa:xb]).sum(axis=(1, 2)); o["nsus03_" + tag] = ((w > 0) & ((fl[:, ya:yb, xa:xb] & L.SUSPECT) > 0)).sum(axis=(1, 2))
    return pd.DataFrame(o)
rows = []; metas = []
files = sorted(glob.glob(SD + "/*.npz")); print(len(files), "stamp files", flush=True)
for f in files:
    b = os.path.basename(f)[:-4]; exp, filt = b[:25], b[26:]
    z = np.load(f)
    if len(z["oid"]) == 0: continue
    m = pd.read_csv(f.replace(".npz", ".meta.csv")); metas.append(m)
    parts = []
    for i in range(0, len(z["oid"]), 4000):
        zz = {k: z[k][i:i + 4000] for k in ("stamp", "flag", "x", "y")}; parts.append(measure(zz))
    t = pd.concat(parts, ignore_index=True); t.insert(0, "oid", z["oid"]); t.insert(1, "det", z["det"].astype(np.int16)); t["x"] = z["x"].astype(np.float32); t["y"] = z["y"].astype(np.float32)
    t["exp"] = exp; t["filt"] = filt
    t = t.merge(m[["det", "mjd", "date", "epoch", "pixset", "registered"]], on="det", how="left")
    for c in t.columns:
        if t[c].dtype == np.float64: t[c] = t[c].astype(np.float32)
    rows.append(t)
P = pd.concat(rows, ignore_index=True); P["exp"] = P.exp.astype("category"); P["filt"] = P.filt.astype("category"); P["date"] = P.date.astype("category")
P.to_parquet(OUT + "/phot%s.parquet" % sfx, index=False); M = pd.concat(metas, ignore_index=True); M.to_csv(OUT + "/expmeta%s.csv" % sfx, index=False)
print("rows", len(P), "objects", P.oid.nunique(), "detector-exposures", len(M), "ok", int((M.status == "ok").sum()), "registered", int(M.registered.sum()))
print(M.groupby(["filt", "date"]).agg(n=("det", "size"), ok=("status", lambda v: (v == "ok").sum()), rms_lin=("rms_lin", "median"), dx0=("dx0", lambda v: np.nanstd(v)), dy0=("dy0", lambda v: np.nanstd(v))).to_string())
