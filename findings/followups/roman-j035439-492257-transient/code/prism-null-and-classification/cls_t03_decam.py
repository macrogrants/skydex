"""T03: look at the public DECam exposures behind the three NOIRLab Source Catalog DR2 single-exposure entries of 2013-12-13
and 2014-01-23 within 6 arcsec of the position (1.0, 2.9, 5.7 arcsec away).  For every public DECam instcal exposure of those
two nights that contains the position, the single CCD is fetched (?hdus=N), a 30 arcsec cutout is kept, and at each catalogue
entry position the peak pixel, the second-moment FWHM and the fraction of the 5x5-pixel flux in the brightest pixel are
measured (a cosmic-ray hit is much sharper than the seeing).  Read-only archive queries; uses the query logger of
code/archives/coverage.py (generic client).  Output: work/transients2/cls/t03x/decam/ (cutouts .npz, table .csv, figure .png)."""
import sys, os, io, math, json, numpy as np, pandas as pd, warnings
sys.path.insert(0, "code/archives"); import coverage as cv
from astropy.io import fits
from astropy.wcs import WCS
warnings.simplefilter("ignore")
RA, DEC = 58.663320, -49.382620; OUT = "work/transients2/cls/t03x/decam"
NSC = pd.read_csv("skydex/t03/nsc_dr2_near_position.csv"); NSC = NSC[NSC.ndet == 1].head(3)
net = cv.Net(OUT + "/queries.log"); net.context("T03:decam2013")
cosd = math.cos(math.radians(DEC)); w = 1.3; rows = []; cuts = {}
for d1, d2 in (("2013-12-12", "2013-12-13"), ("2014-01-22", "2014-01-23")):
    js = {"outfields": ["archive_filename", "proc_type", "prod_type", "ifilter", "exposure", "dateobs_min", "caldat", "proposal", "release_date", "url", "md5sum", "ra_center", "dec_center"],
          "search": [["ra_center", RA - w / cosd, RA + w / cosd], ["dec_center", DEC - w, DEC + w], ["caldat", d1, d2], ["prod_type", "image"], ["obs_type", "object"], ["proc_type", "instcal"], ["instrument", "decam"]]}
    files = net.post("https://astroarchive.noirlab.edu/api/adv_search/find/?rectype=file&limit=5000", json_body=js, timeout=400).json()[1:]
    files = [f for f in files if cv.sep_arcsec(RA, DEC, f["ra_center"], f["dec_center"]) < 1.1 * 3600]
    print(d1, d2, "exposures with pointing within 1.1 deg:", len(files), sorted(set((f["caldat"], f["ifilter"].split()[0], f["dateobs_min"][:19]) for f in files)))
    for f in sorted(files, key=lambda f: f["dateobs_min"]):
        base = dict(dateobs=f["dateobs_min"][:19], caldat=f["caldat"], filter=f["ifilter"].split()[0], exptime=f["exposure"], proposal=f["proposal"], file=os.path.basename(f["archive_filename"]))
        try:
            sia = net.get("https://astroarchive.noirlab.edu/api/sia/vohdu", params={"POS": "%.6f,%.6f" % (RA, DEC), "SIZE": 0.0006, "VERB": 2, "limit": 500, "format": "json", "instrument": "decam", "proctype": "instcal", "caldat": f["caldat"]}, timeout=200).json()
            hd = [x for x in sia[1:] if x.get("md5sum") == f["md5sum"]]
            if not hd: rows.append(dict(base, note="position not on any CCD")); continue
            got = None
            for off in (0, 1, -1):
                idx = hd[0]["hdu_idx"] + off; rr = net.get(f["url"], params={"hdus": idx}, timeout=600); hdul = fits.open(io.BytesIO(rr.content))
                hh = [h for h in hdul if h.data is not None and getattr(h.data, "ndim", 0) == 2]
                if not hh: continue
                img = hh[0].data.astype(float); hdr = hh[0].header; wcs = WCS(hdr); x, y = [float(v) for v in wcs.all_world2pix(RA, DEC, 0)]
                if 0 <= x < img.shape[1] and 0 <= y < img.shape[0]: got = idx; break
            if got is None: rows.append(dict(base, note="CCD not retrieved")); continue
            mjd = float(hdr.get("MJD-OBS", np.nan)); see = float(hdr.get("FWHM", 0) or 0) * 0.263; hw = 57
            xi, yi = int(round(x)), int(round(y)); cut = img[max(0, yi - hw):yi + hw + 1, max(0, xi - hw):xi + hw + 1]; med = np.nanmedian(cut); sig = 1.4826 * np.nanmedian(np.abs(cut - med))
            cuts["%s_%s" % (base["dateobs"].replace(":", "").replace("-", ""), base["filter"])] = (cut - med).astype("float32")
            for n in NSC.itertuples():
                if abs(n.mjd - mjd) > 0.01: continue
                sx, sy = [float(v) for v in wcs.all_world2pix(n.ra, n.dec, 0)]; px, py = int(round(sx)), int(round(sy)); st = img[py - 3:py + 4, px - 3:px + 4] - med
                j = np.unravel_index(np.argmax(st), st.shape); qy, qx = py - 3 + j[0], px - 3 + j[1]; s5 = img[qy - 2:qy + 3, qx - 2:qx + 3] - med; yy, xx = np.mgrid[-2:3, -2:3]; pos = np.clip(s5, 0, None)
                m2 = ((xx ** 2 + yy ** 2) * pos).sum() / pos.sum() / 2; fw = 2.355 * math.sqrt(max(m2, 0)) * 0.263
                rows.append(dict(base, mjd=mjd, seeing_fwhm_arcsec=round(see, 2), nsc_id=n.id, nsc_sep_arcsec=round(n.sep, 2), nsc_fwhm_arcsec=round(n.fwhm, 2), x=round(sx, 1), y=round(sy, 1), peak_over_sigma=round(float(st.max() / sig), 1),
                                 peak_pixel_fraction_5x5=round(float(s5.max() / pos.sum()), 2), moment_fwhm_arcsec=round(fw, 2), n_pix_above_5sigma=int((s5 > 5 * sig).sum()), stamp=json.dumps(np.round(s5 / sig, 0).astype(int).tolist())))
            if not any(r.get("file") == base["file"] and "nsc_id" in r for r in rows): rows.append(dict(base, mjd=mjd, seeing_fwhm_arcsec=round(see, 2), note="no NSC single-exposure entry at this time"))
        except Exception as e: rows.append(dict(base, note="failed: %s" % str(e)[:150]))
t = pd.DataFrame(rows); t.to_csv(OUT + "/decam_2013_2014_entries.csv", index=False); np.savez_compressed(OUT + "/cutouts.npz", **cuts)
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 200); print(t.drop(columns=[c for c in ("file", "proposal") if c in t.columns]).to_string(index=False))
