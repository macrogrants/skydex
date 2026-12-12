"""Forced aperture photometry and cutouts in the Roman L2 images for a candidate list, every filter and exposure that covers
each position (stage B of the selection, and the pixel-level verification).
usage: 20_forced.py <field> <candidates.csv> <outtag> [worker_index n_workers] [--blank N] [--max-images N] [--pointings N] [--full]
candidates.csv: name, ra, dec (Roman-epoch positions from the master catalogue).
For each (exposure, detector) that contains a candidate at least 4 arcsec from the detector edge:
  * pixel position: quadratic fit of this exposure's catalogue pixel positions against master-catalogue sky positions for
    the objects within 100 arcsec (pixlib.tie_xy), so the exposure's own WCS zero point does not enter;
  * only the detector rows needed (target +- 31 rows) are fetched from the public bucket (pixlib.read_cal_rows; --full reads
    the whole image); DO_NOT_USE pixels (dq bit 0) are set to NaN;
  * aperture sums in r = 0.2 and 0.4 arcsec with the 2.4-2.9 arcsec annulus as local sky; noise from the annulus scatter;
  * flux scale: forced fluxes are put on the catalogue PSF-flux scale (nJy) with k = median(psf_flux / aperNN_flux) of the
    exposure's isolated, unflagged, compact catalogue sources with S/N > 40 (the aperture correction of that image), times
    the median ratio (catalogue aperture flux / my aperture sum) of the bright catalogue sources inside the fetched rows
    (a 1-2 per cent term from the different sky estimate; a fixed measured value is used when fewer than 5 are available);
  * a 41 x 41 pixel cutout (4.5 arcsec) kept for inspection of candidates.
Besides the candidates ("cand") the same is measured at displaced blank positions around each candidate ("disp"; control d
and the noise realisations of the completeness test), at optional random blank positions ("blank"), and for random
master-catalogue objects falling in the fetched rows ("calib"; they calibrate the catalogue-detection probability).
Output: work/ucd/<field>/forced_<outtag>[_k].parquet and cut_<outtag>[_k].npz"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pixlib import *
import pyarrow.parquet as pq, re, glob
from scipy.spatial import cKDTree
argv = sys.argv[1:]; NBLANK = 0; ONLY = None; FULL = "--full" in argv; argv = [a for a in argv if a != "--full"]
if "--blank" in argv: i = argv.index("--blank"); NBLANK = int(argv[i + 1]); del argv[i:i + 2]
if "--max-images" in argv: i = argv.index("--max-images"); ONLY = int(argv[i + 1]); del argv[i:i + 2]
NPT = None
if "--pointings" in argv: i = argv.index("--pointings"); NPT = int(argv[i + 1]); del argv[i:i + 2]
field, cfile, tag = argv[:3]
wk, nw = (int(argv[3]), int(argv[4])) if len(argv) > 4 else (0, 1)
D = W + "/" + field
C = pd.read_csv(cfile); C = C[C.field == field].reset_index(drop=True) if "field" in C else C
C["kind"] = "cand"
# displaced control positions: 16 offsets per candidate (8 at 9-10 arcsec, 8 at 14 arcsec), the same sky positions in every filter
OFF = [(9, 0), (-9, 0), (0, 9), (0, -9), (7, 7), (-7, 7), (7, -7), (-7, -7)] + [(round(14 * np.cos(t), 1), round(14 * np.sin(t), 1)) for t in 0.39 + 2 * np.pi * np.arange(8) / 8]
disp = []
for _, c in C.iterrows():
    for k, (dx, dy) in enumerate(OFF):
        disp.append(dict(name="%s#%d" % (c["name"], k), ra=c.ra + dx / 3600.0 / np.cos(np.radians(c.dec)), dec=c.dec + dy / 3600.0, kind="disp"))
C = pd.concat([C[["name", "ra", "dec", "kind"]], pd.DataFrame(disp)], ignore_index=True)
MM = pd.read_parquet(D + "/master.parquet", columns=["rid", "ra", "dec", "nexp", "n"])
MM = MM[(MM.nexp >= 2) & (MM.n == MM.nexp)].reset_index(drop=True)
rng = np.random.default_rng(20261211 + wk)
if NBLANK:
    # blank-sky positions over the whole field: 5-10 arcsec from a random well-covered master object and more than 2 arcsec
    # from every master object. The same list for every worker (fixed seed).
    MA = pd.read_parquet(D + "/master.parquet", columns=["ra", "dec", "nexp"]); r0, d0 = float(MA.ra.median()), float(MA.dec.median())
    mx, my = tan_project(MA.ra.values, MA.dec.values, r0, d0); tk = cKDTree(np.c_[mx, my]); rb = np.random.default_rng(99)
    pick = rb.choice(np.where(MA.nexp.values >= np.percentile(MA.nexp.values, 60))[0], size=4 * NBLANK, replace=False)
    th = rb.uniform(0, 2 * np.pi, len(pick)); rr = rb.uniform(5, 10, len(pick)); bx = mx[pick] + rr * np.cos(th); by = my[pick] + rr * np.sin(th)
    dn, _ = tk.query(np.c_[bx, by]); keep = np.where(dn > 2.0)[0][:NBLANK]
    bra, bdec = tan_deproject(bx[keep], by[keep], r0, d0)
    C = pd.concat([C, pd.DataFrame(dict(name=["blank%04d" % i for i in range(len(keep))], ra=bra, dec=bdec, kind="blank"))], ignore_index=True); del MA
E = pd.read_csv(D + "/exposures.csv"); FP = pd.read_csv(D + "/footprints.csv")
catdir = {os.path.basename(l.strip()): l.strip() for l in open(W + "/lists/%s.txt" % field)} if os.path.exists(W + "/lists/%s.txt" % field) else None
PIX = 0.11; RAD = (0.2 / PIX, 0.4 / PIX); HALF = 20; NCAL = 60; HR = 31
CFIX = {RAD[0]: 1 / 0.9852, RAD[1]: 1 / 0.9843}        # catalogue aperture flux / my aperture sum, measured on 85 images of program 1062
polys = [np.array(re.findall(r"-?\d+\.\d+", s), float).reshape(-1, 2) for s in FP.s_region]
use_ie = None
if NPT:
    # cost cap for fields with many repeated exposures: per filter, the earliest exposure at each distinct pointing (mean
    # footprint centre on a 10 arcsec grid), and only the first NPT pointings in time order
    cen = np.array([p.mean(0) for p in polys]); pc = pd.DataFrame(dict(ie=FP.ie.values, ra=cen[:, 0], dec=cen[:, 1])).groupby("ie").mean().join(E.set_index("ie")[["filt", "mjd"]])
    pc["gx"] = np.round((pc.ra - pc.ra.median()) * np.cos(np.radians(pc.dec.median())) * 360.0).astype(int); pc["gy"] = np.round((pc.dec - pc.dec.median()) * 360.0).astype(int)
    first = pc.sort_values("mjd").reset_index().drop_duplicates(["filt", "gx", "gy"]); use_ie = set(int(v) for v in first.groupby("filt").head(NPT).ie)
    print("pointing subset: %d of %d exposures" % (len(use_ie), len(E)), first.groupby("filt").head(NPT).groupby("filt").size().to_dict(), flush=True)
tasks = {}                                    # (ie, det) -> (target indices, polygon)
for k, p in enumerate(polys):
    if use_ie is not None and int(FP.ie.values[k]) not in use_ie: continue
    inside = in_quad(p, C.ra.values, C.dec.values, margin_arcsec=4.0)
    if (inside & (C.kind.values != "disp")).any(): tasks[(int(FP.ie.values[k]), int(FP.det.values[k]))] = (np.where(inside)[0], p)   # an image is read only if it holds a candidate (or blank) position
keys = sorted(tasks); keys = [k for i, k in enumerate(keys) if i % nw == wk]
if ONLY: keys = keys[:ONLY]
print(field, "targets", len(C), "images", len(keys), flush=True)
rows = []; cuts = {}; suffix = "" if nw == 1 else "_%d" % wk; nbytes = 0
for n, (ie, det) in enumerate(keys):
    e = E[E.ie == ie].iloc[0]; ti, p = tasks[(ie, det)]
    cf = (catdir or {}).get("%s_%s.parquet" % (e.exp, e.filt)) or glob.glob(ROOT + "/work/*/cat/%s/%s_%s.parquet" % (e.prog, e.exp, e.filt))[0]
    cat = pq.read_table(cf, columns=["ra_psf", "dec_psf", "x_psf", "y_psf", "psf_flux", "psf_flux_err", "aper02_flux", "aper04_flux", "det", "is_extended", "psf_flags", "image_flags", "nn_distance", "sharpness"]).to_pandas()
    cat = cat[(cat.det == det) & np.isfinite(cat.ra_psf) & np.isfinite(cat.dec_psf) & np.isfinite(cat.x_psf)]
    key = "roman/public/%s/L2/%s_wfi%02d_%s_cal.asdf" % (e.prog, e.exp, det, e.filt)
    # master objects matched to this exposure's catalogue rows (S/N > 15), for the master -> pixel tie
    pc = p.mean(0); cs = cat[(cat.psf_flux / cat.psf_flux_err > 15)]
    mi_all = np.where(in_quad(p, MM.ra.values, MM.dec.values, margin_arcsec=-5.0))[0]
    if len(cs) < 12 or len(mi_all) < 12: print("too few tie objects", key, flush=True); continue
    cxi, ceta = tan_project(cs.ra_psf.values, cs.dec_psf.values, pc[0], pc[1]); mxi, meta_ = tan_project(MM.ra.values[mi_all], MM.dec.values[mi_all], pc[0], pc[1])
    dd_, jj_ = cKDTree(np.c_[mxi, meta_]).query(np.c_[cxi, ceta], distance_upper_bound=0.25); okm = np.isfinite(dd_)
    TU = mxi[jj_[okm]]; TV = meta_[jj_[okm]]; TX = cs.x_psf.values[okm]; TY = cs.y_psf.values[okm]

    def place(ra, dec):
        tu, tv = tan_project(ra, dec, pc[0], pc[1])
        return tie_xy(TU - float(tu), TV - float(tv), TX, TY)        # (u, v) offsets in arcsec; the frame rotation over a detector is negligible
    targets = []
    for ci in ti:
        c = C.iloc[ci]; lx = place(c.ra, c.dec)
        if np.isfinite(lx[0]) and min(lx[0], lx[1], 4087 - lx[0], 4087 - lx[1]) >= 34: targets.append((c["name"], c["kind"], c.ra, c.dec, lx))
    if not any(t[1] != "disp" for t in targets): continue
    want = [(int(t[4][1]) - HR, int(t[4][1]) + HR + 1) for t in targets]
    try:
        arr, meta = read_cal(key, names=("data", "dq")) if FULL else read_cal_rows(key, want)
    except Exception as ex:
        print("FAILED", key, repr(ex)[:100], flush=True); continue
    have = meta.get("have", np.ones(4088, bool)); nbytes += meta.get("nbytes", 0)
    img = arr["data"].astype(np.float32).copy(); img[(arr["dq"] & 1) > 0] = np.nan; del arr
    inrows = lambda y: bool(have[max(int(y) - HR, 0):int(y) + HR + 2].all())
    # aperture correction of this image from its catalogue (no cut on image_flags: almost every source carries one of its bits)
    s = cat[(cat.psf_flux / cat.psf_flux_err > 40) & (~cat.is_extended.astype(bool)) & (cat.psf_flags == 0) & (cat.nn_distance > 1.5) & (cat.x_psf > 40) & (cat.x_psf < 4048) & (cat.y_psf > 40) & (cat.y_psf < 4048) & (cat.aper02_flux > 0) & (cat.aper04_flux > 0)]
    s = s.sort_values("psf_flux", ascending=False).iloc[int(0.1 * len(s)):][:250]        # skip the brightest 10% (possible non-linearity)
    kcat = {RAD[0]: float(np.median(s.psf_flux / s.aper02_flux)) if len(s) >= 8 else np.nan, RAD[1]: float(np.median(s.psf_flux / s.aper04_flux)) if len(s) >= 8 else np.nan}
    ksd = {RAD[0]: float(mad_sigma(s.psf_flux / s.aper02_flux)) if len(s) >= 8 else np.nan, RAD[1]: float(mad_sigma(s.psf_flux / s.aper04_flux)) if len(s) >= 8 else np.nan}
    # my aperture sum against the catalogue's, on bright isolated catalogue sources inside the fetched rows
    b = cat[(cat.psf_flux / cat.psf_flux_err > 30) & (cat.nn_distance > 1.5) & (cat.x_psf > 40) & (cat.x_psf < 4048) & (cat.aper02_flux > 0) & (cat.aper04_flux > 0)]
    b = b[[bool(inrows(y) and 40 < y < 4048) for y in b.y_psf.values]][:120]; cc = {r: [] for r in RAD}
    for x, y, a2, a4 in zip(b.x_psf.values, b.y_psf.values, b.aper02_flux.values, b.aper04_flux.values):
        fa = forced_aper(img, x, y, RAD)
        if fa is None: continue
        for r, av in zip(RAD, (a2, a4)):
            v = fa["f%.1f" % r] * meta["njy_per_pix"]
            if np.isfinite(v) and v > 0: cc[r].append(av / v)
    cmed = {r: (float(np.median(cc[r])) if len(cc[r]) >= 5 else CFIX[r]) for r in RAD}
    kmed = {r: kcat[r] * cmed[r] for r in RAD}
    # calibration objects: random master objects whose rows were fetched
    mi = np.where(in_quad(p, MM.ra.values, MM.dec.values, margin_arcsec=6.0))[0]
    mi = rng.choice(mi, size=min(500, len(mi)), replace=False) if len(mi) else mi; ncal = 0
    for j in mi:
        lx = place(MM.ra.values[j], MM.dec.values[j])
        if np.isfinite(lx[0]) and 34 <= lx[0] <= 4053 and 34 <= lx[1] <= 4053 and inrows(lx[1]):
            targets.append(("cal%d" % MM.rid.values[j], "calib", MM.ra.values[j], MM.dec.values[j], lx)); ncal += 1
            if ncal >= NCAL: break
    cra = cat.ra_psf.values; cdec = cat.dec_psf.values
    for name, kind, ra, dec, lx in targets:
        x, y = lx[0], lx[1]
        fa = forced_aper(img, x, y, RAD)
        rec = dict(name=name, kind=kind, ie=ie, exp=e.exp, det=det, filt=e.filt, mjd=e.mjd, exptime=e.exptime, x=x, y=y, ntie=lx[2], tie_rms=lx[3], nstar=len(s), ncorr=len(cc[RAD[0]]),
                   k02=kmed[RAD[0]], k04=kmed[RAD[1]], k02_sd=ksd[RAD[0]], k04_sd=ksd[RAD[1]])
        if fa is not None:
            rec.update(f02=fa["f%.1f" % RAD[0]] * meta["njy_per_pix"] * kmed[RAD[0]], e02=fa["e%.1f" % RAD[0]] * meta["njy_per_pix"] * kmed[RAD[0]],
                       f04=fa["f%.1f" % RAD[1]] * meta["njy_per_pix"] * kmed[RAD[1]], e04=fa["e%.1f" % RAD[1]] * meta["njy_per_pix"] * kmed[RAD[1]], sig_pix=fa["sig_pix"] * meta["njy_per_pix"])
        # catalogue detection of this object in this exposure, if any (nearest catalogue row within 0.15 arcsec)
        near = np.where((np.abs(cdec - dec) < 1e-4))[0]
        if len(near):
            xi, eta = tan_project(cra[near], cdec[near], ra, dec); dd = np.hypot(xi, eta)
            if np.nanmin(dd) < 0.15:
                j = near[int(np.nanargmin(dd))]; rec.update(cat_psf=float(cat.psf_flux.values[j]), cat_err=float(cat.psf_flux_err.values[j]), cat_sep=float(np.nanmin(dd)), cat_dx=float(cat.x_psf.values[j] - x), cat_dy=float(cat.y_psf.values[j] - y))
        rows.append(rec)
        if kind != "cand": continue
        cu, (cx, cy) = cutout(img, x, y, HALF)
        cuts["%s|%d|%d" % (name, ie, det)] = np.r_[cu.ravel() * meta["njy_per_pix"], cx, cy, lx[4][0], lx[4][1]].astype(np.float32)   # cutout (nJy/pix), centre, local transform
    if n % 10 == 0:
        print(n, len(keys), key.split("/")[-1], "stars", len(s), "corr n %d" % len(cc[RAD[0]]), "k02 %.3f k04 %.3f" % (kmed[RAD[0]], kmed[RAD[1]]), "MB so far %.0f" % (nbytes / 1e6), flush=True)
    if n % 40 == 0:
        pd.DataFrame(rows).to_parquet(D + "/forced_%s%s.parquet" % (tag, suffix)); np.savez_compressed(D + "/cut_%s%s.npz" % (tag, suffix), **cuts)
df = pd.DataFrame(rows)
for c_ in ("cat_psf", "cat_err", "cat_sep", "cat_dx", "cat_dy", "f02", "e02", "f04", "e04", "sig_pix"):
    if c_ not in df: df[c_] = np.nan
df.to_parquet(D + "/forced_%s%s.parquet" % (tag, suffix)); np.savez_compressed(D + "/cut_%s%s.npz" % (tag, suffix), **cuts)
print("done", len(rows), "MB", round(nbytes / 1e6), flush=True)
