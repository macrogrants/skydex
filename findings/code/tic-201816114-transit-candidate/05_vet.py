"""Step 5: vetting of the planet-like signals (rules V1-V4 of CRITERIA.txt) and the per-candidate data for the
figures. For each star: reload the light curve, TESSCut difference image (cutout deleted after use), Gaia DR3
neighbours within 42 arcsec with the eclipse depth each would need, RUWE and NSS, and a second reduction or sector.
Usage: SECTOR=97 05_vet.py planetlike.csv -> vet.csv, vet/<tic>.npz"""
import os, sys, csv, json, glob, shutil, time, numpy as np, requests
import lcm
from tap import tap, GAIA
SECTOR = int(os.environ.get("SECTOR", "97")); PIX = 21.0
os.makedirs("vet", exist_ok=True)
sess = requests.Session()

def diffimage(ra, dec, P, t0, dur, tic):
    from astroquery.mast import Tesscut
    from astropy.coordinates import SkyCoord
    from astropy.io import fits
    from astropy.wcs import WCS
    d = os.path.join("vet", "cut_" + str(tic)); os.makedirs(d, exist_ok=True)
    try:
        if shutil.disk_usage(".").free / 2 ** 30 < 1.6: return dict(di_status="skipped_low_disk")
        man = Tesscut.download_cutouts(coordinates=SkyCoord(ra, dec, unit="deg"), size=15, sector=SECTOR, path=d)
        with fits.open(str(man["Local Path"][0])) as h:
            D = h[1].data; w = WCS(h[2].header); t = np.array(D["TIME"], float); F = np.array(D["FLUX"], float); q = np.array(D["QUALITY"])
            x0, y0 = [float(v) for v in w.all_world2pix(ra, dec, 0)]
    finally:
        shutil.rmtree(d, ignore_errors=True)                 # the cutout is 50-100 MB: never kept
    ok = (q == 0) & np.isfinite(t) & np.isfinite(F).all(axis=(1, 2)); t, F = t[ok], F[ok]
    ph = (t - t0 + 0.5 * P) % P - 0.5 * P; ep = np.round((t - t0) / P).astype(int)
    inn = np.abs(ph) < 0.3 * dur; pre = (ph < -0.75 * dur) & (ph > -2.5 * dur); post = (ph > 0.75 * dur) & (ph < 2.5 * dur)
    good = [e for e in np.unique(ep[inn]) if (pre & (ep == e)).sum() >= 2 and (post & (ep == e)).sum() >= 2]
    k = np.isin(ep, good)
    if not good or (inn & k).sum() < 2: return dict(di_status="no_usable_epoch")
    diff = 0.5 * (np.mean(F[pre & k], axis=0) + np.mean(F[post & k], axis=0)) - np.mean(F[inn & k], axis=0)
    null = np.mean(F[pre & k], axis=0) - np.mean(F[post & k], axis=0)
    noise = 1.4826 * np.median(np.abs(null - np.median(null))) + 1e-9
    sub = diff[3:12, 3:12]; yi, xi = np.unravel_index(np.argmax(sub), sub.shape); yi += 3; xi += 3
    yy, xx = np.mgrid[yi - 2:yi + 3, xi - 2:xi + 3]; s = np.clip(diff[yi - 2:yi + 3, xi - 2:xi + 3], 0, None)
    cx, cy = float((s * xx).sum() / s.sum()), float((s * yy).sum() / s.sum()); off = float(np.hypot(cx - x0, cy - y0))
    return dict(di_status="ok", di_epochs=len(good), di_n_in=int((inn & k).sum()), di_off_pix=round(off, 2), di_off_arcsec=round(off * PIX, 1),
                di_peak_snr=round(float(diff[yi, xi] / noise), 1), _img=(diff.astype("f4"), np.mean(F[(pre | post) & k], axis=0).astype("f4"), np.array([x0, y0, cx, cy], "f4")))

def gaia(ra, dec, depth, dr2=""):
    # the TIC position is for epoch 2000 and nearby M dwarfs move: find the star through its Gaia DR2 id
    tid = None
    if dr2 and dr2 not in ("None", ""):
        try:
            n = tap(GAIA, f"SELECT dr3_source_id, angular_distance FROM gaiadr3.dr2_neighbourhood WHERE dr2_source_id = {dr2}", tries=3)
            if len(n): tid = int(sorted(n, key=lambda r: float(r["angular_distance"]))[0]["dr3_source_id"])
        except Exception: pass
    if tid is not None:
        p = tap(GAIA, f"SELECT ra, dec, pmra, pmdec FROM gaiadr3.gaia_source WHERE source_id = {tid}", tries=3)[0]
        ra, dec = float(p["ra"]), float(p["dec"])
        pmra = 0.0 if np.ma.is_masked(p["pmra"]) else float(p["pmra"]); pmde = 0.0 if np.ma.is_masked(p["pmdec"]) else float(p["pmdec"])
    t = tap(GAIA, f"SELECT source_id, phot_g_mean_mag, phot_rp_mean_mag, ruwe, non_single_star, phot_variable_flag, parallax, "
                  f"DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra}, {dec}))*3600 AS d FROM gaiadr3.gaia_source "
                  f"WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {42/3600.0}))", tries=3)
    rows = sorted(({c: (None if np.ma.is_masked(r[c]) else r[c]) for c in t.colnames} for r in t), key=lambda r: r["d"])
    near = [r for r in rows if r["phot_g_mean_mag"] is not None and ((tid is not None and int(r["source_id"]) == tid) or (tid is None and r["d"] < 4.0))]
    if not near: return dict(gaia_status="no_target")
    tg = min(near, key=lambda r: r["phot_g_mean_mag"])
    if tid is not None:                                      # position at the time of the TESS sector (about 2025.9)
        dt = 2025.9 - 2016.0; ra_now = ra + pmra * dt / 3.6e6 / np.cos(np.radians(dec)); dec_now = dec + pmde * dt / 3.6e6
    else: ra_now, dec_now = ra, dec
    mag_ = None; mag = lambda r: r["phot_rp_mean_mag"] if r["phot_rp_mean_mag"] is not None else r["phot_g_mean_mag"]
    ft = 10 ** (-0.4 * float(mag(tg))); lst = []
    for r in rows:
        if r["source_id"] == tg["source_id"] or r["phot_g_mean_mag"] is None: continue
        fn = 10 ** (-0.4 * float(mag(r))); need = depth * (ft + fn) / fn        # eclipse depth on the neighbour that gives the observed depth
        lst.append((round(float(r["d"]), 1), round(float(r["phot_g_mean_mag"]), 2), round(float(need), 3)))
    cap = [x for x in lst if x[2] <= 1.0]
    nss = ""
    if tg["non_single_star"]:
        try:
            n = tap(GAIA, f"SELECT nss_solution_type, period FROM gaiadr3.nss_two_body_orbit WHERE source_id = {tg['source_id']}", tries=2)
            nss = "; ".join(f"{r['nss_solution_type']} P={float(r['period']):.3f}" for r in n) or "flag=%s, no two-body orbit" % tg["non_single_star"]
        except Exception: nss = "lookup_error"
    return dict(gaia_status="ok", ra_now=ra_now, dec_now=dec_now, gaia_dr3=str(tg["source_id"]), gaia_g=round(float(tg["phot_g_mean_mag"]), 2), ruwe=(None if tg["ruwe"] is None else round(float(tg["ruwe"]), 2)),
                gaia_nss=nss, gaia_var_flag=str(tg["phot_variable_flag"]), gaia_plx=(None if tg["parallax"] is None else round(float(tg["parallax"]), 2)),
                n_neigh_42=len(lst), n_capable_42=len(cap), n_capable_within_1pix=sum(1 for x in cap if x[0] <= PIX),
                capable_within_1pix="; ".join("%.1f arcsec G=%.2f needs %.0f%%" % (x[0], x[1], 100 * x[2]) for x in cap if x[0] <= PIX),
                capable_beyond_1pix="; ".join("%.1f arcsec G=%.2f needs %.0f%%" % (x[0], x[1], 100 * x[2]) for x in cap if x[0] > PIX)[:300])

def second(tic, P, t0, dur, depth):
    """Other light curves of the same star at MAST: TESS-SPOC / SPOC of any sector, QLP of other sectors."""
    from astroquery.mast import Observations
    o = Observations.query_criteria(target_name=str(tic), provenance_name=["QLP", "TESS-SPOC", "SPOC"], dataproduct_type="timeseries")
    best = None; tried = []
    rows = sorted(((str(r["provenance_name"]), int(r["sequence_number"]), str(r["dataURL"])) for r in o if str(r["dataURL"]).endswith("lc.fits")), key=lambda x: (x[0] == "QLP", -x[1]))
    for prov, sec, uri in rows:
        if prov == "QLP" and sec == SECTOR: continue
        if len(tried) >= 6: break
        raw = lcm.fetch(sess, "https://archive.stsci.edu/hlsps/" + uri.split("mast:HLSP/")[1]) if "HLSP" in uri else lcm.fetch(sess, "https://mast.stsci.edu/api/v0.1/Download/file/?uri=" + uri)
        if raw is None: continue
        save = lcm.MASK; lcm.MASK = None if sec != SECTOR else save
        try: r = lcm.read_lc(raw)
        finally: lcm.MASK = save
        if r is None: continue
        t, y = lcm.detrend(*r)
        if len(t) < 300: continue
        tried.append(f"{prov} s{sec}")
        # the ephemeris drifts between sectors: scan the epoch over one period at fixed P, keep the deepest box
        bb = (0, np.nan, np.nan, 0)
        for sh in np.arange(0, P, 0.25 * dur):
            d, e, n = lcm.box(t, y, P, t0 + sh, dur)
            if d == d and n >= 3 and d / e > bb[0]: bb = (d / e, d, e, sh)
        same = sec == SECTOR
        if same:
            d, e, n = lcm.box(t, y, P, t0, dur); bb = (d / e if d == d else 0, d, e, 0.0)
        if best is None or bb[0] > best[1]: best = (f"{prov} s{sec}", bb[0], bb[1], same)
    if best is None: return dict(second_status="single reduction", second_tried=" ".join(tried))
    ok = best[1] >= 4 and 0.5 <= best[2] / depth <= 2
    return dict(second_status="ok" if ok else "not_confirmed", second_src=best[0], second_snr=round(float(best[1]), 1), second_depth=float(best[2]),
                second_same_sector=int(best[3]), second_tried=" ".join(tried))

rows = list(csv.DictReader(open(sys.argv[1])))
done = {r["tic"]: r for r in csv.DictReader(open("vet.csv"))} if os.path.exists("vet.csv") else {}
out = list(done.values())
for c in rows:
    if c["tic"] in done: continue
    tic = c["tic"]; P, t0, dur, depth = float(c["P"]), float(c["t0"]), float(c["dur"]), float(c["depth"]); ra, dec = float(c["ra"]), float(c["dec"])
    o = dict(c)
    try:
        if os.path.exists(f"lcs/{tic}.npz"): z = np.load(f"lcs/{tic}.npz"); t, y = z["t"], z["y"].astype(float)
        else: t, y = lcm.detrend(*lcm.read_lc(lcm.fetch(sess, lcm.url(tic, SECTOR))))
        o.update(gaia(ra, dec, depth, c.get("gaia_dr2", "")))
        di = diffimage(float(o.get("ra_now", ra)), float(o.get("dec_now", dec)), P, t0, dur, tic); img = di.pop("_img", None); o.update(di)
        o.update(second(tic, P, t0, dur, depth))
        np.savez_compressed(f"vet/{tic}.npz", t=t, y=y.astype("f4"), **({} if img is None else dict(diff=img[0], mean=img[1], xy=img[2])))
        o["V1"] = int(o.get("di_status") == "ok" and o["di_peak_snr"] >= 5 and o["di_off_pix"] <= 1.0)
        o["V3"] = o.get("second_status", "")
        o["vet_status"] = "ok"
    except Exception as e:
        o["vet_status"] = "error: " + repr(e)[:150]
    out.append(o); keys = list(dict.fromkeys(k for r in out for k in r))
    w = csv.DictWriter(open("vet.csv", "w"), fieldnames=keys, restval=""); w.writeheader(); w.writerows(out)
    print(tic, o.get("vet_status"), "V1", o.get("V1"), o.get("di_off_arcsec"), o.get("di_peak_snr"), "V3", o.get("V3"), o.get("second_src"), "ruwe", o.get("ruwe"), "cap<1pix", o.get("n_capable_within_1pix"), flush=True)
