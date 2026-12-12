"""Cut 27x27-pixel stamps of every sample object from every detector-exposure of the field's search filters.
usage: 02_stamps.py <field> <part> <nparts> [--filters f062,f158] [--dates 2026-10-24,...] [--oids file.csv --tag name]
The cal image (data, dq) is read from the public bucket by HTTP range requests (code/transients2/calio.py); nothing but stamps is kept.
Output per exposure and filter: work/tde/<field>/stamps[_<tag>]/<exp>_<filt>.npz with
  oid, det, x, y (object position in detector pixels, 0-based; stamp centre pixel = round(x), round(y)), jac (d(x,y)/d(xi,eta), px/arcsec),
  stamp (float16, nJy/pixel, sky NOT subtracted), flag (uint8 summary of dq, see tdelib.FLAGBITS)
and a row per detector in <exp>_<filt>.meta.csv (WCS fit quality, registration residual, zero-point scale)."""
import sys, time, argparse, tdelib as L
from tdelib import np, pd, T, os, json
import calio
ap = argparse.ArgumentParser(); ap.add_argument("--reverse", action="store_true", help="take the exposures from the last date backwards (extra workers added to a running field)"); ap.add_argument("field"); ap.add_argument("part", type=int); ap.add_argument("nparts", type=int)
ap.add_argument("--filters", default=""); ap.add_argument("--dates", default=""); ap.add_argument("--oids", default=""); ap.add_argument("--tag", default="")
ap.add_argument("--limit", type=int, default=0); ap.add_argument("--nchunk", type=int, default=8)
a = ap.parse_args()
field = a.field; F = L.FIELDS[field]; OUT = L.field_dir(field); SD = OUT + "/stamps" + ("_" + a.tag if a.tag else ""); os.makedirs(SD, exist_ok=True)
print = __import__("functools").partial(print, flush=True)
E, FP = L.exposures(field); meta = json.load(open(OUT + "/sample_meta.json")); ra0, dec0 = meta["ra0"], meta["dec0"]
S = pd.read_parquet(OUT + "/sample.parquet")
if a.oids: S = S[S.oid.isin(pd.read_csv(a.oids).oid)].reset_index(drop=True)
from scipy.spatial import cKDTree
tree = cKDTree(np.c_[S.xi.values, S.eta.values])
filts = a.filters.split(",") if a.filters else F["filts"]
e = E[E.filt.isin(filts)].sort_values(["mjd", "exp"]).reset_index(drop=True)
if a.dates: e = e[e.date.isin(a.dates.split(","))].reset_index(drop=True)
e = (e.iloc[::-1] if a.reverse else e).iloc[a.part::a.nparts]
if a.limit: e = e.iloc[:a.limit]
H = L.HALF
for r in e.itertuples():
    fo = "%s/%s_%s.npz" % (SD, r.exp, r.filt)
    if os.path.exists(fo): continue
    t0 = time.time(); c = L.read_cat(r.prog, r.exp, r.filt)
    if c is None: print("no catalogue", r.exp, r.filt); continue
    ok = np.isfinite(c.ra_psf.values) & np.isfinite(c.x_psf.values) & (c.psf_flags.values == 0)
    c = c[ok].copy(); c["xi"], c["eta"] = T.tan_project(c.ra_psf, c.dec_psf, ra0, dec0); c["sn"] = c.psf_flux / c.psf_flux_err
    out = dict(oid=[], det=[], x=[], y=[], jac=[], stamp=[], flag=[]); mrows = []
    for det, poly in sorted(FP[(r.exp, r.filt)], key=lambda t: t[0]):
        cd = c[c.det == det]
        m = dict(exp=r.exp, filt=r.filt, det=det, prog=r.prog, mjd=r.mjd, date=r.date, epoch=r.epoch, pixset=r.pixset, exptime=r.exptime, ncat=len(cd))
        if len(cd) < 40: m["status"] = "few catalogue rows"; mrows.append(m); continue
        g = cd[cd.sn > 10] if (cd.sn > 10).sum() >= 40 else cd
        co, rms0, n0 = L.fit_poly(g.xi.values, g.eta.values, g.x_psf.values, g.y_psf.values); m.update(rms_poly=rms0, n_poly=n0)
        # registration to the field-mean frame: compact, well-measured catalogue rows matched to the sample within 0.2 arcsec
        dd, ii = tree.query(np.c_[cd.xi.values, cd.eta.values]); mt = (dd < 0.2) & (cd.sn.values > 15) & (cd.fwhm.values < 0.6)
        lin = None
        if mt.sum() >= 12:
            px, py = L.poly_eval(co, S.xi.values[ii[mt]], S.eta.values[ii[mt]])
            lin, rmsl, nl = L.fit_linear(px, py, cd.x_psf.values[mt], cd.y_psf.values[mt]); m.update(rms_lin=rmsl, n_lin=nl)
            if lin is not None: m.update(dx0=lin[0], dy0=lin[3])
        m["registered"] = lin is not None
        # sample objects on this detector
        cx, cy = poly.mean(0); px_, py_ = T.tan_project(cx, cy, ra0, dec0)
        near = tree.query_ball_point([float(px_), float(py_)], 340.0)
        if not near: m["status"] = "no sample objects"; mrows.append(m); continue
        near = np.array(near); sx, sy = S.xi.values[near], S.eta.values[near]
        def s2p(xi, eta):
            x, y = L.poly_eval(co, xi, eta); return L.linear_apply(lin, x, y)
        x, y = s2p(sx, sy); inb = (x > H + 2) & (x < 4087 - H - 2) & (y > H + 2) & (y < 4087 - H - 2)
        near, sx, sy, x, y = near[inb], sx[inb], sy[inb], x[inb], y[inb]
        if len(near) == 0: m["status"] = "no sample objects"; mrows.append(m); continue
        xa, ya = s2p(sx + 1.0, sy); xb, yb = s2p(sx, sy + 1.0); jac = np.c_[xa - x, xb - x, ya - y, yb - y]
        key = "roman/public/%s/L2/%s_wfi%02d_%s_cal.asdf" % (r.prog, r.exp, det, r.filt)
        try: arr, cm = calio.read_cal(key, names=("data", "dq"), nchunk=a.nchunk)
        except Exception as ex: m["status"] = "read failed: " + repr(ex)[:80]; mrows.append(m); print("  READ FAIL", key, repr(ex)[:100]); continue
        img = arr["data"]; dq = arr["dq"]; fl = np.zeros(dq.shape, np.uint8)
        for b, v in L.FLAGBITS.items(): fl |= (((dq >> b) & 1) * v).astype(np.uint8)
        fl[~np.isfinite(img)] |= L.F_DNU
        sc = cm["njy_per_pix"]; m.update(njy_per_pix=sc, sky=float(np.nanmedian(img[::16, ::16])) * sc, nobj=len(near), status="ok")
        xi_, yi_ = np.rint(x).astype(int), np.rint(y).astype(int)
        st = np.empty((len(near), L.NS, L.NS), np.float16); sf = np.empty((len(near), L.NS, L.NS), np.uint8)
        for k in range(len(near)):
            v = img[yi_[k] - H:yi_[k] + H + 1, xi_[k] - H:xi_[k] + H + 1] * sc
            st[k] = np.clip(np.nan_to_num(v, nan=0.0), -6e4, 6e4); sf[k] = fl[yi_[k] - H:yi_[k] + H + 1, xi_[k] - H:xi_[k] + H + 1]
        out["oid"].append(S.oid.values[near]); out["det"].append(np.full(len(near), det, np.int8)); out["x"].append(x); out["y"].append(y)
        out["jac"].append(jac.astype(np.float32)); out["stamp"].append(st); out["flag"].append(sf); mrows.append(m)
        del arr, img, dq, fl
    if out["oid"]:
        tmp = fo + ".tmp%d.npz" % os.getpid(); np.savez_compressed(tmp, **{k: np.concatenate(v) for k, v in out.items()}); os.replace(tmp, fo)
    else: np.savez_compressed(fo, oid=np.zeros(0, int))
    pd.DataFrame(mrows).to_csv(fo.replace(".npz", ".meta.csv"), index=False)
    print("%s %s %s dets %d stamps %d  %.0f s" % (r.exp, r.filt, r.date, len(out["oid"]), sum(len(v) for v in out["oid"]), time.time() - t0))
print("DONE part", a.part)
