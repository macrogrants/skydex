"""Positive-control list 2: UltracoolSheet companions (has_higher_mass_companion set) at 95-210 pc with separation >= 2".
For each, the Gaia DR4 source nearest the UCS J2000 position (within 3"; DR4 epoch 2017.5, so allow motion) and whether
it has a DR3 parallax (dr3_neighbourhood probable match). Then report whether the pair appears in pairs_C.csv.
usage: python3 pc_ucs.py pc/ucs_100_200.csv pairs_C.csv out.csv"""
import sys, io, time, urllib.request, urllib.parse
import pandas as pd
UA = {"User-Agent": "skydex-client"}
def tap(q):
    d = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}).encode()
    for k in range(2):
        try:
            t = urllib.request.urlopen(urllib.request.Request("https://gea.esac.esa.int/tap-server/tap/sync", data=d, headers=UA), timeout=150).read().decode()
            if not t.lstrip().startswith("<"): return pd.read_csv(io.StringIO(t))
        except Exception: pass
        time.sleep(3)
    return None
U = pd.read_csv(sys.argv[1]); P = pd.read_csv(sys.argv[2], usecols=["prim_id", "comp_id", "sep_arcsec"]) if len(sys.argv) > 3 else None
out = []
for r in U.itertuples():
    t = tap("SELECT g.source_id, g.phot_g_mean_mag, g.parallax, g.parallax_over_error, g.ruwe, g.unreliable_astrometry, "
            f"DISTANCE(POINT('ICRS',g.ra,g.dec),POINT('ICRS',{r.ra_j2000_formula},{r.dec_j2000_formula}))*3600 AS d "
            f"FROM gaiadr4.gaia_source g WHERE 1=CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',{r.ra_j2000_formula},{r.dec_j2000_formula},{3/3600}))")
    if t is not None and len(t):
        sid = int(t.sort_values("d").iloc[0].source_id)
        n = tap(f"SELECT n.dr3_source_id, d3.parallax AS dr3_plx FROM gaiadr4.dr3_neighbourhood n JOIN gaiadr3.gaia_source d3 ON d3.source_id=n.dr3_source_id WHERE n.source_id={sid} AND n.probable_match='true'")
        t["dr3_plx"] = (n.dr3_plx.iloc[0] if n is not None and len(n) else float("nan"))
    o = dict(name=r.name, host=r.has_higher_mass_companion, sep=r.sep_companion, dist=r.dist_plx_formula)
    if t is None: o["status"] = "QUERY_FAILED"
    elif not len(t): o["status"] = "no DR4 source within 3\""
    else:
        x = t.sort_values("d").iloc[0]
        o.update(status="ok", dr4_id=int(x.source_id), G=x.phot_g_mean_mag, plx=x.parallax, snr=x.parallax_over_error, ruwe=x.ruwe,
                 unrel=x.unreliable_astrometry, dr3_plx=x.dr3_plx, d=round(x.d, 2),
                 in_pool=bool(pd.notna(x.parallax) and 3.5 <= x.parallax <= 14 and x.parallax_over_error >= 3 and pd.isna(x.dr3_plx)))
        if P is not None: o["in_pairs_C"] = bool((P.comp_id == int(x.source_id)).any())
    out.append(o); print(o, flush=True)
pd.DataFrame(out).to_csv(sys.argv[-1], index=False)
