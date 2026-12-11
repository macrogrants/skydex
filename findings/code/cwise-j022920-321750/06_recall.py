# Blind known-signal recovery: which published wide ultracool companions does the pipeline return?
# usage: 06_recall.py <truth.csv> <prim1.fits,prim2.fits,...> <stage1_a.csv,stage1_b.csv,...> <refined_a.csv,...> <done_pids.txt> <out.csv>
# A truth companion is "in footprint" if it lies 6 arcsec .. cone radius from a primary whose cone was downloaded.
import sys, numpy as np
from astropy.table import Table, vstack
from astropy.coordinates import SkyCoord, search_around_sky
import astropy.units as u
truth = Table.read(sys.argv[1])
prim = vstack([Table.read(f)["pid", "ra", "dec", "plx", "pmra", "pmdec", "rad_deg"] for f in sys.argv[2].split(",")])
def rd(fs):
    ts = []
    for f in fs.split(","):
        try: ts.append(Table.read(f))
        except Exception as e: print("skip", f, e)
    return vstack(ts, metadata_conflicts="silent") if ts else None
s1 = rd(sys.argv[3]); s2 = rd(sys.argv[4])
done = set(int(x) for x in open(sys.argv[5]).read().split())
pc = SkyCoord(prim["ra"] * u.deg, prim["dec"] * u.deg); tc = SkyCoord(truth["ra"] * u.deg, truth["dec"] * u.deg)
it, ip, d2, _ = search_around_sky(tc, pc, 300 * u.arcsec)
rows = []
for k in range(len(truth)):
    m = it == k
    best = None
    for j, d in zip(ip[m], d2[m].arcsec):
        mu = float(np.hypot(prim["pmra"][j], prim["pmdec"][j]))
        slack = mu * 1e-3 * 17      # truth positions may be at the 2MASS epoch
        if d > 6 + 0 and d <= prim["rad_deg"][j] * 3600 + slack and d >= max(6 - slack, 2):
            if best is None or d < best[1]: best = (j, d, mu)
    rec = dict(ref=truth["ref"][k], name=truth["name"][k], spt=truth["spt"][k], sep_pub=truth["sep"][k], in_cone=best is not None,
               cone_downloaded=False, stage1=False, final_pm=False, gaia_veto=False, recovered=False, pid=0, mu_prim=np.nan, plx=np.nan)
    if best is not None:
        j, d, mu = best; pid = int(prim["pid"][j]); rec.update(pid=pid, mu_prim=mu, plx=float(prim["plx"][j]))
        rec["cone_downloaded"] = pid in done
        tol = 4.0 + mu * 1e-3 * 17
        for tab, key in ((s1, "stage1"), (s2, "final_pm")):
            if tab is None: continue
            mm = np.array(tab["pid"]) == pid
            if mm.any():
                dd = np.hypot((np.array(tab["ra"][mm]) - truth["ra"][k]) * np.cos(np.radians(truth["dec"][k])), np.array(tab["dec"][mm]) - truth["dec"][k]) * 3600
                if dd.min() <= tol:
                    rec[key] = True
                    if key == "final_pm":
                        r = tab[mm][np.argmin(dd)]
                        rec["gaia_veto"] = bool(str(r["gaia_veto"]) in ("True", "1")); rec["recovered"] = not rec["gaia_veto"]
                        rec["cw_name"] = str(r["source_name"]); rec["gaia_g"] = float(r["gaia_g"])
    rows.append(rec)
for r in rows:
    r.setdefault("cw_name", ""); r.setdefault("gaia_g", np.nan)
T = Table(rows=rows); T.write(sys.argv[6], overwrite=True)
foot = T[T["cone_downloaded"]]
print("truth entries", len(T), "| inside a primary cone", int(T["in_cone"].sum()), "| cone downloaded", len(foot))
for ref in sorted(set(T["ref"])):
    f = foot[foot["ref"] == ref]
    print(f"  {ref}: in footprint {len(f)}, stage-1 {int(f['stage1'].sum())}, final PM cut {int(f['final_pm'].sum())}, Gaia-vetoed (G<20) {int(f['gaia_veto'].sum())}, recovered {int(f['recovered'].sum())}")
nf = len(foot); print(f"ALL: in footprint {nf}, stage-1 {int(foot['stage1'].sum())}, final PM {int(foot['final_pm'].sum())}, Gaia-vetoed {int(foot['gaia_veto'].sum())}, recovered {int(foot['recovered'].sum())}")
elig = foot[~foot["gaia_veto"]]
print(f"recall excluding Gaia G<20 companions (out of scope by design): {int(elig['recovered'].sum())}/{len(elig)}")
