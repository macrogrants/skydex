# Turn TESS-covered round-4 triggers into round-1 pipeline target rows.
import io, ast, numpy as np, pandas as pd
from astropy.time import Time
from astropy.coordinates import SkyCoord
import astropy.units as u
T = pd.read_csv("./a1_triggers_all.csv"); T = T[T.tess].copy()
T["tess_sectors"] = T.tess_sectors.apply(ast.literal_eval)
lines = [l for l in open("./glade_raw.tsv") if not l.startswith("#") and l.strip()]
hdr = [h.strip() for h in lines[0].rstrip("\n").split("\t")]
g = pd.read_csv(io.StringIO("".join(lines[3:])), sep="\t", names=hdr, skipinitialspace=True)
for c in ["RAJ2000", "DEJ2000", "dL", "M*"]: g[c] = pd.to_numeric(g[c], errors="coerce")
g = g.dropna(subset=["RAJ2000", "DEJ2000", "dL", "M*"]); g = g[(g.dL <= 150) & (g["M*"] >= 1)]
for c in ["GWGC", "HyperLEDA"]: g[c] = g[c].astype(str).str.strip()
g["gname"] = np.where(g.GWGC.str.len() > 1, g.GWGC, np.where(g.HyperLEDA.str.len() > 1, g.HyperLEDA, "GLADE+" + g["GLADE+"].astype(str)))
gc = SkyCoord(g.RAJ2000.values * u.deg, g.DEJ2000.values * u.deg)
import tess_stars2px as tp
rows = []
for r in T.itertuples():
    tb = Time(r.t_mjd, format="mjd", scale="utc").tdb.jd - 2457000
    try: z = float(str(r.z).split()[0].strip("~<>"))
    except Exception: z = np.nan
    d = min(z * 4300, 1e4) if np.isfinite(z) and z > 0 else 150.0
    if r.err_deg < 0.1:
        rows.append(dict(name=r.name, event=r.name, PGC=0, ra=r.ra, dec=r.dec, dist_mpc=d, mstar_1e10=0, t_event_btjd=tb, sectors="|".join(map(str, r.tess_sectors)), src=r.cat.split()[0]))
    else:
        sep = gc.separation(SkyCoord(r.ra * u.deg, r.dec * u.deg)).deg
        sel = g[sep < r.err_deg].sort_values("M*", ascending=False).head(40)
        for x in sel.itertuples():
            o = tp.tess_stars2px_function_entry([0], [x.RAJ2000], [x.DEJ2000]); on = sorted(set(int(v) for v in o[3] if int(v) in r.tess_sectors))
            if on:
                rows.append(dict(name=f"{r.name}__{x.gname}".replace(" ", ""), event=r.name, PGC=0, ra=x.RAJ2000, dec=x.DEJ2000, dist_mpc=x.dL, mstar_1e10=x._5 if False else 0, t_event_btjd=tb, sectors="|".join(map(str, on)), src="Fermi"))
R = pd.DataFrame(rows); R.to_csv("./a2_targets.csv", index=False)
print(len(R), "target rows;", R.event.nunique(), "events"); print(R.groupby("event").size().to_string())
