"""2010 single-exposure W3 and W4 photometry of the four stars (IRSA allwise_p3as_mep, 2 arcsec, qi_fact > 0).

Per star: the number of cryogenic frames, the frames with a W3 and with a W4 profile-fit measurement, the median
per-frame signal-to-noise (1.0857 / sigma) and the W3 and W4 medians and robust scatter.

usage: python3 frames.py [RUN]    needs RUN/excess.json; writes RUN/frames.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import inputs

OUT = inputs.run_dir()
excess = json.loads((OUT / "excess.json").read_text())


def col(rows, name):
    return np.array([float(r[name]) if r[name] not in ("", None) else np.nan for r in rows])


result = {}
for sid in inputs.STARS:
    w = excess[sid]["allwise"]
    rows = inputs.tap(OUT, f"mep_{sid}", inputs.IRSA_TAP, (
        "SELECT mjd, w3mpro_ep, w3sigmpro_ep, w4mpro_ep, w4sigmpro_ep, qi_fact FROM allwise_p3as_mep "
        f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {w['ra']}, {w['dec']}, {2 / 3600})) = 1"))
    ok = col(rows, "qi_fact") > 0
    w3, s3, w4, s4, mjd = (col(rows, c)[ok] for c in ("w3mpro_ep", "w3sigmpro_ep", "w4mpro_ep", "w4sigmpro_ep", "mjd"))
    has3, has4 = np.isfinite(w3) & np.isfinite(s3), np.isfinite(w4) & np.isfinite(s4)
    result[sid] = {
        "label": excess[sid]["label"], "frames": int(ok.sum()), "mjd_range": [round(float(mjd.min()), 2), round(float(mjd.max()), 2)],
        "w3_measured": int(has3.sum()), "w4_measured": int(has4.sum()),
        "w3_median_snr": round(float(np.median(1.0857 / s3[has3])), 1),
        "w4_median_snr": round(float(np.median(1.0857 / s4[has4])), 1),
        "w4_frames_snr_ge_3": int(np.sum(1.0857 / s4[has4] >= 3)),
        "w3_median_mag": round(float(np.median(w3[has3])), 3),
        "w3_robust_sd_mag": round(float(1.4826 * np.median(np.abs(w3[has3] - np.median(w3[has3])))), 3),
        "w4_median_mag": round(float(np.median(w4[has4])), 3),
        "w4_robust_sd_mag": round(float(1.4826 * np.median(np.abs(w4[has4] - np.median(w4[has4])))), 3)}
    print(sid, result[sid], flush=True)
(OUT / "frames.json").write_text(json.dumps(result, indent=1))
