"""MPC isolated-tracklet file (ITF) check for the candidates.
The ITF (https://www.minorplanetcenter.net/iau/ITF/itf.txt.gz, Last-Modified 2026-12-11 19:27 UT, 8,953,532 lines) was fetched
once on 2026-12-11 20:17 UT, the 2026 observations within 1.5 deg of a searched stare centre were kept in
work/movers/mpc/itf_2026_near_fields.txt (35,327 lines) and the full file was deleted.
For every candidate in work/movers/candidates/summary.csv:
  n30  = ITF observations within 1.5 deg of the candidate and +-30 d of its epoch;
  near = ITF observations within +-5 d whose distance from the candidate's linearly extrapolated position is below
         300" + 1.5 x rate x |dt|   (300" covers the Earth-L2 parallax for distances >= 7 au and the curvature of the motion).
An ITF tracklet from a ground station cannot be compared more tightly without an orbit; anything in 'near' is listed for inspection.
usage: 13_itf.py -> work/movers/candidates/itf_check.csv"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlib
from astropy.time import Time
rows = []
for l in open(mlib.W + "/mpc/itf_2026_near_fields.txt"):
    try:
        y, mo, dd = int(l[15:19]), int(l[20:22]), float(l[23:32]); ra = (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600) * 15; sg = -1 if l[44] == "-" else 1; dec = sg * (int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56]) / 3600)
        rows.append((l[:12].strip(), "%04d-%02d-%02d" % (y, mo, int(dd)), dd - int(dd), ra, dec, l[65:70].strip(), l[77:80]))
    except Exception: pass
d = pd.DataFrame(rows, columns=["trk", "date", "frac", "ra", "dec", "mag", "stn"]); d["mjd"] = Time(list(d.date), scale="utc").mjd + d.frac
S = pd.read_csv(mlib.W + "/candidates/summary.csv"); out = []
for s in S.itertuples():
    mjd = Time(s.utc_mid, scale="utc").mjd; dt = (d.mjd.values - mjd) * 24.0; cd = np.cos(np.radians(s.dec)); sep0 = np.hypot((d.ra.values - s.ra) * cd, d.dec.values - s.dec) * 3600
    px = (d.ra.values - (s.ra + s.rateE * dt / 3600 / cd)) * cd * 3600; py = (d.dec.values - (s.dec + s.rateN * dt / 3600)) * 3600; sep = np.hypot(px, py); near = (np.abs(dt) <= 120) & (sep < 300 + 1.5 * s.rate * np.abs(dt))
    m30 = (sep0 < 5400) & (np.abs(dt) <= 720); g = d[near]
    out.append(dict(id=s.id, utc_mid=s.utc_mid, itf_obs_1p5deg_30d=int(m30.sum()), itf_tracklets_1p5deg_30d=int(d.trk[m30].nunique()), itf_obs_1p5deg_2026=int((sep0 < 5400).sum()), itf_last_date_1p5deg=d.date[sep0 < 5400].max() if (sep0 < 5400).any() else "",
                    near_obs=int(near.sum()), near_tracklets=";".join(sorted(set(g.trk))), near_detail="; ".join("%s %s%.3f stn %s sep %.0f\" mag %s" % (r.trk, r.date, r.frac, r.stn, sp, r.mag) for r, sp in zip(g.itertuples(), sep[near]))[:400]))
O = pd.DataFrame(out); O.to_csv(mlib.W + "/candidates/itf_check.csv", index=False); pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 120); print(O.to_string(index=False))
