"""pfac1084_9166: upper bound on diffraction-spike light from the Gaia stars whose spikes point at the object at some roll angle.
Inputs (tables of the project's general transient search, read only): work/transients2/p1084_x/B_report.txt section 6 (stars, distance,
angle to the nearest spike per roll) and work/transients2/p1084_b/spike_reach.csv (excess light along the spikes of a Gaia G 8.19 star in a
0.2-arcsec aperture, F158, against distance, at three rolls).  Bound for each star and roll: the median excess over the spikes (largest of the three rolls) measured at
the nearest tabulated distance at or inside the star's distance (spike light falls with distance; from 198 arcsec on, where the median is
consistent with zero, the largest |median| at 198-330 arcsec is used as a noise cap for every farther star; the single-spike maximum
is not used because it is dominated by unrelated sources crossing a spike, e.g. 177,431 nJy at 132 arcsec), scaled by 10^(-0.4 (G - 8.19)), counted only when the object lies within 2 degrees
of a spike (a generous width), otherwise zero.  usage: 33_9166_spikes.py  -> work/tde/pfac1084/obj9166/spike_bound.csv"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import re, numpy as np, pandas as pd
R = ""; rep = open(R + "work/transients2/p1084_x/B_report.txt").read()
sec = rep[rep.index("Gaia stars"):rep.index("7. STACKS")]
reach = pd.read_csv(R + "work/transients2/p1084_b/spike_reach.csv"); ref_g = 8.19; FAR = 198.0
rows = []
for m in re.finditer(r"G ([\d.]+) at ([\d.]+) arcsec, PA \(object -> star\) ([\d.]+) deg; angle between the star->object direction and the nearest spike: (.*)", sec):
    g, dist, pa, rest = float(m.group(1)), float(m.group(2)), float(m.group(3)), m.group(4)
    for rm in re.finditer(r"roll~(\d+): ([\d.]+) deg \((\d+) exp, min ([\d.]+)\)", rest):
        roll, ang, nexp, amin = int(rm.group(1)), float(rm.group(2)), int(rm.group(3)), float(rm.group(4))
        inside = reach[reach.radius_arcsec <= dist]; tab = inside if len(inside) else reach[reach.radius_arcsec == reach.radius_arcsec.min()]
        dmax = tab.radius_arcsec.max(); ex = reach[reach.radius_arcsec == dmax].excess_nJy_median.max()   # median over the spikes, largest of the three rolls
        if dist > FAR: ex = reach[reach.radius_arcsec >= FAR].excess_nJy_median.abs().max(); dmax = FAR   # spike not detected there: noise cap
        scale = 10 ** (-0.4 * (g - ref_g)); bound = ex * scale if amin <= 2.0 else 0.0
        rows.append(dict(gaia_g=g, dist_arcsec=dist, pa_deg=pa, roll=roll, n_exp=nexp, angle_to_spike_deg=ang, angle_min_deg=amin,
                         ref_distance_used_arcsec=dmax, ref_excess_nJy=ex, flux_scale=scale, bound_nJy_02arcsec=bound))
T = pd.DataFrame(rows); out = R + "work/tde/pfac1084/obj9166/spike_bound.csv"; T.round(4).to_csv(out, index=False)
s = T.groupby("roll").bound_nJy_02arcsec.sum()
print("stars", T.gaia_g.nunique(), "rows", len(T)); print("sum of bounds per roll (nJy, 0.2 arcsec, F158 scaling):"); print(s.round(2).to_string())
print("aligned within 2 deg:"); print(T[T.angle_min_deg <= 2.0][["gaia_g", "dist_arcsec", "roll", "angle_min_deg", "ref_distance_used_arcsec", "bound_nJy_02arcsec"]].round(2).to_string(index=False))
