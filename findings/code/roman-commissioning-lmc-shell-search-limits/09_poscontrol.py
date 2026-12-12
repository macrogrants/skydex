import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
"""(a) Sensitivity: per-tile robust sigma of the frozen filter at R=18 and 27.
(b) Positive control: which SIMBAD SNRs (work/muse_snr/simbad_snr_bbox.csv) fall
inside a tile's valid, centre-searched area, and the nearest real peak."""
import csv, importlib.util, math
import numpy as np
spec = importlib.util.spec_from_file_location("s03", "code/muse_snr/03_search.py")
s03 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s03)

tiles = sorted(os.listdir("work/muse_snr/tiles"))
sig_rows = []
tile_info = {}
for fn in tiles:
    d = np.load(f"work/muse_snr/tiles/{fn}", allow_pickle=True)
    raw = np.array(d["data"], dtype=np.float64); valid = np.array(d["valid"], dtype=bool)
    med = np.nanmedian(np.where(valid, raw, np.nan)) if valid.any() else 0.0
    data = np.clip(np.where(valid, raw-med, 0.0), -1, 20)
    cell = str(d["cell"]); tile_info[cell] = (s03.make_wcs(d), valid)
    for R in (18.0, 27.0):
        S, rf, bf = s03.filtered(data, valid, R)
        ok = np.isfinite(S) & (rf >= 0.85) & (bf >= 0.85)
        m = int(math.ceil(1.95*R/s03.BIN_AS))
        ok[:m,:] = False; ok[-m:,:] = False; ok[:,:m] = False; ok[:,-m:] = False
        vals = S[ok]
        if vals.size > 100:
            sig = 1.4826*np.median(np.abs(vals-np.median(vals)))
            sig_rows.append(dict(cell=cell, R=R, sigma=float(sig), ncentres=int(vals.size)))
with open("work/muse_snr/sigma_by_tile.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["cell","R","sigma","ncentres"]); w.writeheader(); w.writerows(sig_rows)
for R in (18.0, 27.0):
    s = np.array([r["sigma"] for r in sig_rows if r["R"] == R])
    print(f"R={R:g} sigma nJy/pix: median {np.median(s):.4f} p10 {np.percentile(s,10):.4f} p90 {np.percentile(s,90):.4f} -> S(z=10) median {10*np.median(s):.3f}")

real = list(csv.DictReader(open("work/muse_snr/candidates_real.csv")))
snrs = list(csv.DictReader(open("work/muse_snr/simbad_snr_bbox.csv")))
out = []
for s in snrs:
    ra, dec = float(s["ra"]), float(s["dec"])
    hit = None
    for cell, (wcs, valid) in tile_info.items():
        try:
            x, y = wcs.world_to_pixel_values(ra, dec)
        except Exception:
            continue
        bx, by = int(x//20), int(y//20)
        if 0 <= bx < 250 and 0 <= by < 250 and valid[by, bx]:
            m27 = int(math.ceil(1.95*27/s03.BIN_AS))
            in_search = (m27 <= bx < 250-m27) and (m27 <= by < 250-m27)
            hit = (cell, bx, by, in_search)
            break
    nearest = None
    for r in real:
        sep = math.hypot((float(r["ra"])-ra)*math.cos(math.radians(dec)), float(r["dec"])-dec)*3600
        if nearest is None or sep < nearest[0]:
            nearest = (sep, r["cell"], r["radius_as"])
    out.append(dict(main_id=s["main_id"], ra=ra, dec=dec, in_tile=hit[0] if hit else "",
                    in_centre_search_R27=int(hit[3]) if hit else 0,
                    nearest_real_peak_as=round(nearest[0],1) if nearest else "",
                    nearest_cell=nearest[1] if nearest else "", nearest_R=nearest[2] if nearest else ""))
    print(out[-1])
with open("work/muse_snr/positive_controls.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print(f"SNRs in a tile valid bin: {sum(1 for o in out if o['in_tile'])} of {len(out)}; in R27 centre area: {sum(o['in_centre_search_R27'] for o in out)}")
