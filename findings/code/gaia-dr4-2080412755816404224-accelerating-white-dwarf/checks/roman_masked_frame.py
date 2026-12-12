"""Third Roman frame (detector WFI07): the star's core touches a block of pixels flagged bad, so the standard
measurement refuses it. This script measures it anyway with those pixels ignored, and calibrates what that does:

  - the target is fitted with the pixel-integrated Gaussian of roman_measure.py, bad pixels left out;
  - every comparison star of the frame is fitted twice, once normally and once with the target's bad-pixel
    pattern copied onto it (same pixels relative to the star's own nearest pixel). The difference between the two
    fits, for stars whose centre sits at a similar place inside its pixel as the target's, is the bias and
    scatter that the missing pixels cause;
  - the target's masked position then goes through the same cubic field fit as in roman_measure.py (fitted on the
    comparison stars' normal positions).

Usage: python roman_masked_frame.py <gaia parquet dir> <roman_measure_full.json> <out.json> <target source_id> <cal.asdf>
"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import roman_measure as R


def main():
    gdir, full, outp, target, path = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
    F = R.setup(path, gdir)
    img, err, dq, w, g = F["img"], F["err"], F["dq"], F["w"], F["g"]
    k = int(np.where(g["source_id"] == target)[0][0])
    xt, yt = float(F["xp"][k]), float(F["yp"][k])
    ix, iy = int(round(xt)), int(round(yt))
    H = R.HALF
    pattern = (dq[iy - H:iy + H + 1, ix - H:ix + H + 1] & R.BAD) != 0  # the target's bad pixels, 11x11
    t = R.measure(img, err, dq, xt, yt, need_core=False)
    out = {"file": os.path.basename(path), "target_predicted_pixel": [xt, yt], "n_bad_in_stamp": int(pattern.sum()),
           "bad_pixels_relative_xy": [[int(x - H), int(y - H)] for y, x in zip(*np.where(pattern))]}
    if t is None:
        out["target"] = None
        json.dump(out, open(outp, "w"), indent=1)
        print("target not measurable even with the bad pixels ignored")
        return
    frame = next(r for r in json.load(open(full)) if r["file"] == os.path.basename(path))
    stars = [s for s in frame["stars"] if s["in_fit_g"]]
    xm = np.array([s["xg"] for s in stars]); ym = np.array([s["yg"] for s in stars])
    sid = {int(s): i for i, s in enumerate(g["source_id"])}
    gi = np.array([sid[s["source_id"]] for s in stars])

    def gaia_minus_roman(x, y, i):
        ra_m, dec_m = w(x, y)
        return ((F["ra_e"][i] - ra_m) * np.cos(np.radians(F["dec_e"][i])) * R.MAS, (F["dec_e"][i] - dec_m) * R.MAS)

    dra, ddec = gaia_minus_roman(xm, ym, gi)
    A = R.cubic(xm, ym)
    pra, pdec = np.linalg.lstsq(A, dra, rcond=None)[0], np.linalg.lstsq(A, ddec, rcond=None)[0]
    tra, tdec = gaia_minus_roman(np.array([t["xg"]]), np.array([t["yg"]]), np.array([k]))
    At = R.cubic(np.array([t["xg"]]), np.array([t["yg"]]))
    off = [-(float(tra[0]) - float(At[0] @ pra)), -(float(tdec[0]) - float(At[0] @ pdec))]
    # masking experiment on comparison stars
    px, py = t["xg"] - round(t["xg"]), t["yg"] - round(t["yg"])  # the target's position inside its pixel
    shifts = []
    for s in stars:
        c = R.measure(img, err, dq, s["xp"], s["yp"], extra_bad=pattern, need_core=False)
        if c is None:
            continue
        sx_, sy_ = s["xg"] - round(s["xg"]), s["yg"] - round(s["yg"])
        scale = np.array([w(s["xg"] + 1, s["yg"])[0] - w(s["xg"], s["yg"])[0], w(s["xg"], s["yg"] + 1)[1] - w(s["xg"], s["yg"])[1]])
        shifts.append({"source_id": s["source_id"], "dx_px": c["xg"] - s["xg"], "dy_px": c["yg"] - s["yg"],
                       "phase_dist": math.hypot(sx_ - px, sy_ - py), "flux": s["flux"]})
    near = [h for h in shifts if h["phase_dist"] < 0.2 and 0.4 * t["flux"] < h["flux"] < 2.5 * t["flux"]]
    pix_mas = 110.0  # WFI pixel scale, mas per pixel (0.11 arcsec)
    dxs, dys = np.array([h["dx_px"] for h in near]) * pix_mas, np.array([h["dy_px"] for h in near]) * pix_mas
    rob = lambda v: float(1.4826 * np.median(np.abs(v - np.median(v)))) if len(v) else None
    # detector axes on the sky at the target: unit vectors (RA*, Dec) of +x and +y, and the offset along each
    cd = math.cos(math.radians(F["dec_e"][k]))
    r0, d0 = w(t["xg"], t["yg"])
    ax = []
    for ddx, ddy in ((1, 0), (0, 1)):
        r1, d1 = w(t["xg"] + ddx, t["yg"] + ddy)
        v = np.array([(r1 - r0) * cd * R.MAS, (d1 - d0) * R.MAS])
        ax.append(v / np.hypot(*v))
    med = np.array([np.median(dxs), np.median(dys)]) if len(near) else np.zeros(2)
    along = np.array([np.dot(off, ax[0]), np.dot(off, ax[1])]) - med  # masked-minus-normal bias removed
    sig = np.hypot(frame["fit"]["g"]["fit_rms_1d_mas"], [rob(dxs) or np.nan, rob(dys) or np.nan])
    out["detector_axes_on_sky_ra_dec"] = {"x": ax[0].tolist(), "y": ax[1].tolist()}
    out["target_offset_along_detector_x_y_mas_bias_corrected"] = along.tolist()
    out["target_offset_sigma_along_detector_x_y_mas"] = sig.tolist()
    out.update({"target": {kk: (float(vv) if isinstance(vv, (float, np.floating)) else (bool(vv) if isinstance(vv, np.bool_) else vv)) for kk, vv in t.items()},
                "target_offset_ra_dec_mas_before_bias_correction": off,
                "frame_fit_rms_1d_mas": frame["fit"]["g"]["fit_rms_1d_mas"],
                "masking_experiment": {"n_stars_all": len(shifts), "n_similar_phase_and_flux": len(near),
                                       "median_shift_x_y_mas": [float(np.median(dxs)), float(np.median(dys))] if len(near) else None,
                                       "robust_scatter_x_y_mas": [rob(dxs), rob(dys)],
                                       "note": "shifts are along detector x and y; the frame's rotation is needed to turn them into RA/Dec"}})
    json.dump(out, open(outp, "w"), indent=1)
    print(json.dumps({k_: out[k_] for k_ in ("target_predicted_pixel", "n_bad_in_stamp", "target_offset_ra_dec_mas_before_bias_correction",
                                             "detector_axes_on_sky_ra_dec", "target_offset_along_detector_x_y_mas_bias_corrected",
                                             "target_offset_sigma_along_detector_x_y_mas",
                                             "frame_fit_rms_1d_mas", "masking_experiment")}, indent=1))
    print("target fit:", {k_: round(t[k_], 3) for k_ in ("xg", "yg", "sx", "sy", "chi2r", "peak", "flux")}, "core bad:", t["n_core_bad"])


if __name__ == "__main__":
    main()
