"""TESS check of the ZTF ephemeris for ZTF J052613.37+490530.0 (independent telescope, independent epochs).

Usage: python tess.py [OUT_DIR]       Needs: numpy, astropy, astroquery (MAST TESScut).
For every TESS sector covering the star: a 7x7-pixel full-frame-image cutout; flux = 3x3 pixels centred on the
star minus 9 x the per-frame median of the outer ring; frames with quality flags or non-finite flux dropped;
each sector divided by its median and by a 1-day running median that skips points inside either eclipse window.
The ZTF ephemeris (results.json from analyze.py: P, T0_mid, secondary phase) is applied unchanged, and the mean
relative dimming is measured at the primary (|phase| < 0.01), at the secondary (|phase - phase_II| < 0.01) and
at control phases where nothing is expected (0.25, 0.70, and 0.50, where a circular orbit would put the
secondary). The secondary phase is also measured from TESS alone: the phase between 0.30 and 0.70 where the
mean dimming in a +-0.01 window, all sectors combined, is largest. The target is G = 16.5 in 21-arcsec pixels,
so eclipse depths are diluted by other stars in the aperture: only their timing and sign are tested here.
Writes tess_result.json.
"""
import json, os, sys, numpy as np
from astropy.coordinates import SkyCoord
import astropy.units as u
from astroquery.mast import Tesscut

RA, DEC = 81.555725, 49.091686
W = 0.01


def sector_lc(hdul):
    d = hdul[1].data
    t, flux, q = d["TIME"], d["FLUX"], d["QUALITY"]
    ap = np.nansum(flux[:, 2:5, 2:5], axis=(1, 2))
    ring = np.concatenate([flux[:, 0, :], flux[:, -1, :], flux[:, 1:-1, 0], flux[:, 1:-1, -1]], axis=1)
    f = ap - 9 * np.nanmedian(ring, axis=1)
    ok = (q == 0) & np.isfinite(t) & np.isfinite(f)
    return t[ok], f[ok] / np.nanmedian(f[ok])


def detrend(t, f, keep):
    out = np.empty_like(f)
    for i in range(len(t)):
        s = (np.abs(t - t[i]) < 0.5) & keep
        out[i] = f[i] / np.median(f[s]) if s.sum() > 10 else np.nan
    return out


def main(out):
    eph = json.load(open(os.path.join(out, "results.json")))
    P, T0 = eph["ephemeris_final"]["P"], eph["ephemeris_final"]["T0_mid"]
    phII = eph["secondary"]["phase"]
    hl_list = Tesscut.get_cutouts(coordinates=SkyCoord(RA * u.deg, DEC * u.deg), size=7)
    res = {"P": P, "T0_hmjd": T0, "phase_II": phII, "window": W, "sectors": {}}
    allx = {k: [] for k in ("primary", "secondary", "ctrl_0.25", "ctrl_0.70", "ctrl_0.50")}
    scan_ph, scan_d = [], []
    for hl in hl_list:
        sec = int(hl[0].header["SECTOR"])
        t, f = sector_lc(hl)
        ph = ((t + 56999.5 - T0) / P) % 1        # TESS BTJD = BJD - 2457000 = HMJD - 56999.5
        x = (ph + 0.5) % 1 - 0.5
        inI, inII = np.abs(x) < 0.03, np.abs(ph - phII) < 0.03
        fd = detrend(t, f, ~inI & ~inII)
        good = np.isfinite(fd)
        oot = good & ~inI & ~inII
        sd = float(np.std(fd[oot]))
        row = {"n": int(good.sum()), "oot_rms": sd}
        for name, c in (("primary", 0.0), ("secondary", phII), ("ctrl_0.25", 0.25), ("ctrl_0.70", 0.70), ("ctrl_0.50", 0.50)):
            k = good & (np.abs((ph - c + 0.5) % 1 - 0.5) < W)
            dim = 1 - fd[k]
            row[name] = {"n": int(k.sum()), "mean_dimming": float(dim.mean()) if k.sum() else None,
                         "se": float(sd / np.sqrt(k.sum())) if k.sum() else None}
            allx[name] += list(dim)
        res["sectors"][sec] = row
        scan_ph += list(ph[good]); scan_d += list(1 - fd[good])
    sd_all = float(np.median([v["oot_rms"] for v in res["sectors"].values()]))
    res["combined"] = {k: {"n": len(v), "mean_dimming": float(np.mean(v)) if v else None,
                           "snr": float(np.mean(v) / (np.std(v) / np.sqrt(len(v)))) if len(v) > 2 else None}
                       for k, v in allx.items()}
    sp, sdim = np.array(scan_ph), np.array(scan_d)
    grid = np.arange(0.30, 0.7001, 0.002)
    prof = [float(sdim[np.abs(sp - c) < W].mean()) for c in grid]
    j = int(np.argmax(prof))
    res["tess_secondary_scan"] = {"peak_phase": float(grid[j]), "peak_dimming": prof[j], "grid_step": 0.002,
                                  "dimming_at_0.50": float(sdim[np.abs(sp - 0.5) < W].mean())}
    json.dump(res, open(os.path.join(out, "tess_result.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)))
