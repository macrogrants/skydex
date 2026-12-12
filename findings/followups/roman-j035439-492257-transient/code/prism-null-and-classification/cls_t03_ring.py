"""T03: is the weak positive flux at the position on 2026-09-29 (12 days before the detection) light from the wing of the
neighbouring galaxy 1.31 arcsec away?  The same forced measurement (0.2 arcsec aperture, same calibration as forced.csv) is
repeated at 11 other positions on the circle of radius 1.31 arcsec around that galaxy (every 30 deg from the T03 direction),
on both dates.  Output work/transients2/cls/t03x/ring.csv (per date, filter, azimuth: weighted mean flux)."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "code/transients2"); import cls_measure as cm
OUT = "work/transients2/cls/T03"; f = pd.read_csv(OUT + "/forced.csv"); h = pd.read_csv(OUT + "/hosts.csv").iloc[0]
ra0, dec0 = 58.663320, -49.382620
dE = (h.ra - ra0) * np.cos(np.radians(dec0)) * 3600; dN = (h.dec - dec0) * 3600; print("galaxy offset from T03: dE %.3f dN %.3f arcsec (%.3f)" % (dE, dN, np.hypot(dE, dN)))
rows = []
for r in f.itertuples():
    z = np.load("%s/cut/T03/%s.npz" % (OUT, r.name)); J = z["J"]; Ji = np.linalg.inv(J)       # J: [E,N] arcsec per pixel step
    for az in range(0, 360, 30):
        a = np.radians(az); vE = dE - (np.cos(a) * dE - np.sin(a) * dN); vN = dN - (np.sin(a) * dE + np.cos(a) * dN)     # az=0 -> T03 itself
        dx, dy = Ji @ np.array([vE, vN]); o = cm.measure_cut(z, dx, dy)
        if o is None: continue
        rows.append(dict(name=r.name, epoch=r.epoch, filt=r.filt, az=az, F=(o["f_ap02"] - o["sky_ap02"]) * r.apc02 * r.zp_used, E=r.E_ap02, nbad=o["nbad_ap02"]))
t = pd.DataFrame(rows); t = t[t.nbad == 0]
g = t.groupby(["epoch", "filt", "az"]).apply(lambda q: pd.Series(dict(flux=(q.F / q.E ** 2).sum() / (1 / q.E ** 2).sum(), err=(1 / q.E ** 2).sum() ** -0.5, n=len(q)))).reset_index()
g.to_csv("work/transients2/cls/t03x/ring.csv", index=False); pd.set_option("display.width", 250)
for ep in sorted(g.epoch.unique()):
    print(ep); print(g[g.epoch == ep].pivot(index="az", columns="filt", values="flux").round(1).to_string())
    q = g[g.epoch == ep]; print("error per point:", q.groupby("filt").err.median().round(1).to_dict())
    w = q.groupby("az").apply(lambda u: pd.Series(dict(wmean=(u.flux / u.err ** 2).sum() / (1 / u.err ** 2).sum(), werr=(1 / u.err ** 2).sum() ** -0.5))); w["sig"] = w.wmean / w.werr; print(w.round(2).T.to_string())
