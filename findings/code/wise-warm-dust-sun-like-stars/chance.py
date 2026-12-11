"""Chance that an unrelated mid-infrared source sits under each star, from the local AllWISE sky.

A hidden source must supply the excess and stay faint at 3.4 and 4.6 um. The look-alike sources are AllWISE sources
within 1 deg of the star (IRSA allwise_p3as_psd) whose W3 and W4 lie within 0.75 mag (a factor 2) of the excess
alone, and whose W1 and W2 are no brighter than the star's measured W1 and W2 excess allows (excess - 1 plus a 5%
calibration allowance). Their surface density times the area of the 99% localisation circle of the excess emitter
(3.03 sigma; sigma = the AllWISE Atlas per-axis offset scatter of localise.py plus the star's own centroid noise,
divided by the excess share of the W3 flux, floored at 0.1 arcsec) is the expected number of chance blends per star.

usage: python3 chance.py [RUN]    needs RUN/excess.json and RUN/localise.json; writes RUN/chance.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from astropy.coordinates import SkyCoord

import inputs

OUT = inputs.run_dir()
SIG_PSF = 6.5 / 2.355
excess = json.loads((OUT / "excess.json").read_text())
loc = json.loads((OUT / "localise.json").read_text())
result = {}
for sid in inputs.STARS:
    e, lc = excess[sid], loc[sid]
    w, x = e["allwise"], e["excess"]
    lim = {b: w[f"w{b}mpro"] - 2.5 * np.log10((x[b - 1] - 0.95) / x[b - 1]) for b in (1, 2)}
    m3 = w["w3mpro"] - 2.5 * np.log10(1 - 1 / x[2])
    m4 = w["w4mpro"] - 2.5 * np.log10(1 - 1 / x[3])
    t = inputs.allwise(OUT, f"chance_{sid}", w["ra"], w["dec"], 1.0, "designation, ra, dec, w1mpro, w2mpro, w3mpro, w4mpro",
                       f"w3mpro < {m3 + 0.75:.2f} AND w4mpro < {m4 + 0.75:.2f}")
    sel = ((np.abs(t["w3mpro"] - m3) <= 0.75) & (np.abs(t["w4mpro"] - m4) <= 0.75) & (t["w1mpro"] >= lim[1])
           & (t["w2mpro"] >= lim[2]))
    sel &= SkyCoord(t["ra"], t["dec"], unit="deg").separation(SkyCoord(w["ra"], w["dec"], unit="deg")).arcsec > 3
    rho = float(np.sum(sel)) / np.pi
    sra, sde = lc["ref_sd_arcsec"]
    st = np.sqrt(2) * SIG_PSF / w["w3snr"]
    sigma = max(np.sqrt((sra ** 2 + sde ** 2) / 2 + st ** 2) / lc["w3_excess_share"], 0.1)
    r99 = 3.03 * sigma
    lam = rho * np.pi * (r99 / 3600) ** 2
    result[sid] = {"label": e["label"], "excess_w3_mag": round(m3, 2), "excess_w4_mag": round(m4, 2),
                   "hidden_source_w1_w2_fainter_than": [round(lim[1], 2), round(lim[2], 2)],
                   "hidden_source_w2_minus_w3_at_least": round(lim[2] - m3, 2),
                   "lookalike_sources_within_1deg": int(np.sum(sel)), "density_per_deg2": round(rho, 2),
                   "excess_sigma_arcsec": round(sigma, 3), "r99_arcsec": round(r99, 2),
                   "expected_chance_blends_per_star": float(f"{lam:.3g}")}
    print(sid, result[sid], flush=True)
(OUT / "chance.json").write_text(json.dumps(result, indent=1))
