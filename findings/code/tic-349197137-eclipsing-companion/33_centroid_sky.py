"""Step 33: sky-frame centroid of the transit signal in each sector, with errors, and depth against aperture size.
For each sector (TESScut 11x11, background-subtracted as in vetlib.cutout): one difference image per transit (local out-of-transit
mean minus in-transit mean), the mean over transits, a 2-D Gaussian centroid (vetlib.gfit) converted to RA/Dec with the cutout WCS,
and its error from 300 bootstrap resamplings of the transits. Offsets are given east/north in arcsec from the TIC position
(J2000; Gaia DR3 neighbour positions are epoch 2016, a difference of well under 1 arcsec here). A weighted mean over sectors is compared with the target and with every
Gaia DR3 source within 42 arcsec (chi-square of the sector centroids about each position).
Depth against aperture: (sum of difference image)/(sum of median image) in 1x1, 3x3 and 5x5 pixels centred on the target pixel.
Usage: 33_centroid_sky.py <tic> <ra> <dec> <P> <t0> <T14_d> <sectors> <out.json>"""
import sys, json, numpy as np, requests
import vetlib as V
from tap import tap, GAIA
tic, ra, dec, P, t0, T14 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6])
secs = [int(x) for x in sys.argv[7].split(",")]; rng = np.random.default_rng(1)
def per_event(t, cube):
    ep = np.round((t - t0) / P).astype(int); dt = t - (t0 + ep * P)
    i = np.abs(dt) < 0.35 * T14; o = (np.abs(dt) > 0.75 * T14) & (np.abs(dt) < 2.25 * T14); ims = []
    for e in np.unique(ep[i]):
        a = i & (ep == e); b = o & (ep == e)
        if a.sum() >= 3 and (b & (dt < 0)).sum() >= 3 and (b & (dt > 0)).sum() >= 3: ims.append(cube[b].mean(0) - cube[a].mean(0))
    return np.array(ims)
def cen(img, x0, y0, w):
    gx, gy, gs, ga = V.gfit(img, x0, y0, half=2, maxshift=2.5)
    a, d = w.all_pix2world([[gx, gy]], 0)[0]
    return 3600 * (a - ra) * np.cos(np.radians(dec)), 3600 * (d - dec)
out = dict(tic=int(tic), method=__doc__.split("\n")[0], sectors=[])
for s in secs:
    o = dict(sector=s)
    try:
        c = V.cutout(ra, dec, s, size=11); t, cube, x0, y0, w = c["t"], c["cube"], c["x0"], c["y0"], c["wcs"]
        ims = per_event(t, cube); o["events"] = len(ims)
        if len(ims) < 2: raise RuntimeError("fewer than 2 usable transits (cadence)")
        S = ims.mean(0); e, n = cen(S, x0, y0, w); bs = []
        for k in range(300):
            j = rng.integers(0, len(ims), len(ims))
            try: bs.append(cen(ims[j].mean(0), x0, y0, w))
            except Exception: pass
        bs = np.array(bs); o.update(east_arcsec=round(float(e), 2), north_arcsec=round(float(n), 2), err_east=round(float(np.std(bs[:, 0])), 2), err_north=round(float(np.std(bs[:, 1])), 2))
        med = np.median(cube, axis=0); xi, yi = int(round(x0)), int(round(y0))
        o["depth_ppt_by_aperture"] = {"%dx%d" % (2 * h + 1, 2 * h + 1): round(float(1e3 * S[yi - h:yi + h + 1, xi - h:xi + h + 1].sum() / med[yi - h:yi + h + 1, xi - h:xi + h + 1].sum()), 2) for h in (0, 1, 2)}
    except Exception as ex: o["error"] = repr(ex)[:150]
    out["sectors"].append(o); print(json.dumps(o), flush=True)
ok = [o for o in out["sectors"] if "east_arcsec" in o]
E = np.array([o["east_arcsec"] for o in ok]); N = np.array([o["north_arcsec"] for o in ok])
sE = np.array([max(o["err_east"], 0.5) for o in ok]); sN = np.array([max(o["err_north"], 0.5) for o in ok])
wE, wN = 1 / sE ** 2, 1 / sN ** 2
out["mean_offset"] = dict(east=round(float(np.sum(wE * E) / wE.sum()), 2), north=round(float(np.sum(wN * N) / wN.sum()), 2), err_east=round(float(wE.sum() ** -0.5), 2), err_north=round(float(wN.sum() ** -0.5), 2), n_sectors=len(ok))
nb = tap(GAIA, "SELECT source_id, ra, dec, phot_g_mean_mag, DISTANCE(POINT(ra, dec), POINT(%f, %f))*3600 AS sep FROM gaiadr3.gaia_source WHERE CONTAINS(POINT(ra, dec), CIRCLE(%f, %f, %f)) = 1 ORDER BY sep" % (ra, dec, ra, dec, 42 / 3600))
out["positions"] = []
for r in nb:
    pe, pn = 3600 * (float(r["ra"]) - ra) * np.cos(np.radians(dec)), 3600 * (float(r["dec"]) - dec)
    c2 = float(np.sum(((E - pe) / sE) ** 2 + ((N - pn) / sN) ** 2))
    out["positions"].append(dict(source_id=str(r["source_id"]), G=None if str(r["phot_g_mean_mag"]) == "--" else round(float(r["phot_g_mean_mag"]), 2), sep=round(float(r["sep"]), 2), east=round(pe, 2), north=round(pn, 2), chi2=round(c2, 1), dof=2 * len(ok)))
print(json.dumps({k: v for k, v in out.items() if k != "sectors"}, indent=1)); json.dump(out, open(sys.argv[8], "w"), indent=1)
