"""C1: LP 44-41 (Luyten, White Dwarfs list, CDS III/70: 17 34 12 +73 39.0 (1950), pg 21.0, colour k, 0.070 arcsec/yr at 273 deg).
A star of pg 21 is at the limit of Gaia, so the test that only Roman can make is a comparison of positions between the
Pan-STARRS1 mean catalogue (mean epochs 2010 to 2014) and the Roman per-exposure source catalogues (2026.85): a star with
the claimed motion has moved 0.070 x (about 14.5 yr) = about 1.0 arcsec towards position angle 273 deg.

Rule (fixed before the catalogues were compared): within 4.5 arcmin of the precessed position, a Roman point source (F158 AB < 22,
detected in at least 2 of the 4 exposures at positions agreeing within 0.1 arcsec) is a candidate for LP 44-41 if a Pan-STARRS object
lies 0.5 to 1.6 arcsec from it in the direction opposite to the claimed motion (position angle of the displacement PS1 -> Roman
within 35 deg of 273 deg), or equivalently if its PS1-to-Roman motion is 35 to 110 mas/yr within 35 deg of 273 deg.
Control: the distribution of PS1 -> Roman displacements of all matched stars (the frame tie), and the same search with the direction
reversed (93 deg), which measures the chance rate.

Usage : 25_lp4441.py      Output: work/oldpapers/luyten/lp4441_{roman.csv, matches.csv, summary.txt}
"""
import os, sys, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oplib as o, romancut as rc
import numpy as np, pandas as pd, requests
from scipy.spatial import cKDTree

OUT = os.path.join(o.W, "luyten"); os.makedirs(OUT, exist_ok=True)
RA0, DEC0 = 263.24925, 73.61802; PM, PA = 0.070, 273.0
EXPS = [("r0108410002001001006_0001", 5), ("r0108410002001001006_0002", 5), ("r0108410002001001006_0003", 6), ("r0108410002001001006_0004", 6)]
cats = []
for exp, det in EXPS:
    f = os.path.join(OUT, "%s_wfi%02d_f158_cat.parquet" % (exp, det))
    if not os.path.exists(f):
        url = o.BUCKET + "roman/public/1084/L4/%s_wfi%02d_f158_cat.parquet" % (exp, det)
        r = requests.get(url, headers=o.UA, timeout=300); r.raise_for_status(); open(f, "wb").write(r.content)
        o._log(dict(t=o.utc(), url=url, status=r.status_code, bytes=len(r.content), tag="l4cat_lp4441"))
    c = pd.read_parquet(f)
    c = c[np.isfinite(c.ra) & np.isfinite(c.dec)]
    x, y = o.tan_forward(c.ra.values, c.dec.values, RA0, DEC0); c = c.assign(x=x, y=y, exp=exp)
    c = c[np.hypot(x, y) < 270]
    fl = c["psf_flux"] if "psf_flux" in c.columns else c["kron_flux"]
    c = c.assign(ab=31.4 - 2.5 * np.log10(np.where(fl > 0, fl, np.nan)))
    cats.append(c[["exp", "ra", "dec", "x", "y", "ab"] + [k for k in ("is_extended", "sharpness", "fwhm", "image_flags") if k in c.columns]])
    print(exp, det, len(c), "sources within 4.5 arcmin")
# sources seen in at least 2 exposures within 0.1 arcsec
A = cats[0].copy(); A["n"] = 1; A["sx"] = A.x; A["sy"] = A.y
for c in cats[1:]:
    t = cKDTree(np.c_[A.sx / A.n, A.sy / A.n]); d, j = t.query(np.c_[c.x, c.y])
    m = d < 0.1
    idx = A.index[j[m]]
    A.loc[idx, "sx"] += c.x.values[m]; A.loc[idx, "sy"] += c.y.values[m]; A.loc[idx, "n"] += 1
    new = c[~m].copy(); new["n"] = 1; new["sx"] = new.x; new["sy"] = new.y
    A = pd.concat([A, new], ignore_index=True)
A["x"] = A.sx / A.n; A["y"] = A.sy / A.n
R = A[(A.n >= 2) & (A.ab < 22)].reset_index(drop=True)
R.to_csv(os.path.join(OUT, "lp4441_roman.csv"), index=False)
P = pd.read_csv(os.path.join(OUT, "ps1_C1.csv")); P = P[(P.raMean > -900)]
px, py = o.tan_forward(P.raMean.values, P.decMean.values, RA0, DEC0)
P = P.assign(x=px, y=py, epoch=2000.0 + (P.epochMean - 51544.5) / 365.25)
ROMAN_EPOCH = 2026.849
# frame tie: nearest PS1 object within 0.3 arcsec
tp = cKDTree(np.c_[P.x, P.y]); d, j = tp.query(np.c_[R.x, R.y])
m = d < 0.3
dx = R.x.values[m] - P.x.values[j[m]]; dy = R.y.values[m] - P.y.values[j[m]]
ox, oy = np.median(dx), np.median(dy); sx = 1.4826 * np.median(np.abs(dx - ox)); sy = 1.4826 * np.median(np.abs(dy - oy))
lines = ["Roman sources (>= 2 exposures, F158 AB < 22) within 4.5 arcmin: %d; PS1 objects: %d; matched within 0.3 arcsec: %d" % (len(R), len(P), m.sum()),
         "frame tie Roman - PS1: median (%.3f, %.3f) arcsec, robust scatter (%.3f, %.3f) arcsec" % (ox, oy, sx, sy)]
# all pairs within 1.8 arcsec
out = []
for i, hits in enumerate(tp.query_ball_point(np.c_[R.x - ox, R.y - oy], 1.8)):
    for k in hits:
        ddx = R.x[i] - ox - P.x.values[k]; ddy = R.y[i] - oy - P.y.values[k]; s = np.hypot(ddx, ddy)
        dt = ROMAN_EPOCH - P.epoch.values[k]
        out.append(dict(roman_ra=R.ra[i], roman_dec=R.dec[i], roman_ab_f158=R.ab[i], n_exp=R.n[i], ps1_objID=P.objID.values[k], ps1_epoch=P.epoch.values[k], ps1_i=P.iMeanPSFMag.values[k], ps1_r=P.rMeanPSFMag.values[k],
                        sep_arcsec=s, pa_deg=np.degrees(np.arctan2(ddx, ddy)) % 360, pm_mas_yr=1000 * s / dt, r_from_position=np.hypot(R.x[i], R.y[i]), nearest_ps1=d[i]))
M = pd.DataFrame(out)
M["dpa_claim"] = np.abs((M.pa_deg - PA + 180) % 360 - 180); M["dpa_reverse"] = np.abs((M.pa_deg - (PA - 180) + 180) % 360 - 180)
sel = lambda col: M[(M.pm_mas_yr > 35) & (M.pm_mas_yr < 110) & (M[col] < 35) & (M.nearest_ps1 > 0.3)]
cand = sel("dpa_claim"); rev = sel("dpa_reverse")
M.to_csv(os.path.join(OUT, "lp4441_matches.csv"), index=False)
lines += ["displaced pairs matching the claim (35-110 mas/yr within 35 deg of PA %.0f, Roman source without a PS1 object within 0.3 arcsec): %d" % (PA, len(cand)),
          "same search in the reversed direction (chance rate): %d" % len(rev)]
pd.set_option("display.width", 250)
if len(cand): lines.append(cand.round(4).to_string(index=False))
# matched stars with significant motion in any direction (> 25 mas/yr from the 0.3-arcsec matches)
mv = pd.DataFrame(dict(ra=R.ra.values[m], dec=R.dec.values[m], ab=R.ab.values[m], dx=dx - ox, dy=dy - oy, epoch=P.epoch.values[j[m]], ps1_i=P.iMeanPSFMag.values[j[m]]))
mv["pm"] = 1000 * np.hypot(mv.dx, mv.dy) / (ROMAN_EPOCH - mv.epoch); mv["pa"] = np.degrees(np.arctan2(mv.dx, mv.dy)) % 360
lines.append("matched stars (within 0.3 arcsec) with PS1-to-Roman motion above 12 mas/yr (3 times the scatter of about %.1f mas/yr):" % (1000 * np.hypot(sx, sy) / 14.5))
lines.append(mv[mv.pm > 12].sort_values("pm", ascending=False).round(4).head(15).to_string(index=False))
open(os.path.join(OUT, "lp4441_summary.txt"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
