"""Could an unseen neighbour inside the star's image explain the Roman offset? (sharp frame only)

A second source of flux fraction f at separation s pulls a measured centre toward it. This script asks, with the
frame's own stars, how large that pull is and whether the image would still look as clean as the target's does:

  for every comparison star within a factor of two of the target's flux, add f times the star's own image shifted
  by s whole pixels (s = 1, 2, 3 pixels = 0.11, 0.22, 0.33 arcsec; four directions), measure it again with the same
  Gaussian fit, and record the shift of the centre, the fitted width and the fit's reduced chi-square.

A blend is called "hidden" when the doctored star's width and reduced chi-square are both no larger than the
target's own values times the star's original-to-median ratio (i.e. judged against how that star looked before).

Usage: python roman_blend_test.py <gaia parquet dir> <roman_measure_full.json> <out.json> <target source_id> <cal.asdf>
"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roman_measure as R

PIX_MAS = 110.0


def main():
    gdir, full, outp, target, path = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
    F = R.setup(path, gdir)
    img, err, dq = F["img"], F["err"], F["dq"]
    frame = next(r for r in json.load(open(full)) if r["file"] == os.path.basename(path))
    t = frame["target"]
    sim = [s for s in frame["stars"] if s["in_fit_g"] and 0.5 * t["flux"] < s["flux"] < 2 * t["flux"]]
    med_w = float(np.median([max(s["sx"], s["sy"]) for s in sim])); med_c = float(np.median([s["chi2r"] for s in sim]))
    tw, tc = max(t["sx"], t["sy"]) / med_w, t["chi2r"] / med_c  # the target relative to a typical similar star
    out = {"file": frame["file"], "n_stars": len(sim), "target_width_over_median": tw, "target_chi2r_over_median": tc,
           "target_offset_mas": math.hypot(t["off_ra_g"], t["off_dec_g"]), "grid": []}
    for s_px in (1, 2, 3):
        for f in (0.05, 0.1, 0.2, 0.33, 0.5):
            shifts, hidden, n = [], 0, 0
            for st in sim:
                ix, iy = int(round(st["xg"])), int(round(st["yg"]))
                for dx, dy in ((s_px, 0), (-s_px, 0), (0, s_px), (0, -s_px)):
                    lo, hi = 20, 21
                    patch = img[iy - lo:iy + hi, ix - lo:ix + hi].astype(float).copy()
                    perr = err[iy - lo:iy + hi, ix - lo:ix + hi].copy(); pdq = dq[iy - lo:iy + hi, ix - lo:ix + hi].copy()
                    src = np.roll(np.roll(patch - st["bg"], dy, axis=0), dx, axis=1)
                    core = np.zeros_like(patch); core[lo + dy - 6:lo + dy + 7, lo + dx - 6:lo + dx + 7] = 1
                    patch = patch + f * src * core
                    c = R.measure(patch, perr, pdq, st["xg"] - ix + lo, st["yg"] - iy + lo)
                    if c is None:
                        continue
                    n += 1
                    along = ((c["xg"] - (st["xg"] - ix + lo)) * dx + (c["yg"] - (st["yg"] - iy + lo)) * dy) / s_px
                    shifts.append(along * PIX_MAS)
                    w_rel = max(c["sx"], c["sy"]) / max(st["sx"], st["sy"]); c_rel = c["chi2r"] / st["chi2r"]
                    # hidden if it would still look at least as clean, relative to itself, as the target does relative to the median
                    hidden += (w_rel <= max(tw, 1.0) * 1.03) and (c_rel <= max(tc, 1.0) * 1.15)
            out["grid"].append({"separation_px": s_px, "separation_arcsec": s_px * 0.11, "flux_fraction": f, "n_trials": n,
                                "median_centre_shift_mas": float(np.median(shifts)), "fraction_hidden": hidden / max(n, 1)})
            print(s_px, f, n, round(float(np.median(shifts)), 1), round(hidden / max(n, 1), 3), flush=True)
    json.dump(out, open(outp, "w"), indent=1)
    print("target width/median", round(tw, 3), "chi2r/median", round(tc, 3))


if __name__ == "__main__":
    main()
