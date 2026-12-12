"""Positive control of the pair tests (THRESHOLDS steps 1 and 3a-d) on known wide WD+MS binaries at 100-200 pc
from El-Badry+2021 (J/MNRAS/506/2269, BinType WDMS, Plx1 5-10 mas, R < 0.1), re-measured with Gaia DR4 astrometry.
The pool's no-DR3-parallax condition is NOT applied here (these pairs all have DR3 parallaxes); this tests only
whether the primary cuts and the pair tests a-d recover genuine wide binaries.
usage: python3 pc_elbadry.py eb_WDMS.tsv out.csv"""
import sys, io, time, urllib.request, urllib.parse
import numpy as np, pandas as pd
UA = {"User-Agent": "skydex-client"}
def tap(q):
    d = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}).encode()
    for k in range(4):
        try:
            t = urllib.request.urlopen(urllib.request.Request("https://gea.esac.esa.int/tap-server/tap/sync", data=d, headers=UA), timeout=150).read().decode()
            if not t.lstrip().startswith("<"): return pd.read_csv(io.StringIO(t))
        except Exception: pass
        time.sleep(5 * (k + 1))
    raise SystemExit("query failed")
E = pd.read_csv(sys.argv[1], sep="\t", comment="#", skiprows=[1, 2] if False else None, dtype=str)
E = E[E.Source1.str.strip().str.isdigit()].copy()
E["s1"], E["s2"] = E.Source1.str.strip().astype("int64"), E.Source2.str.strip().astype("int64")
ids = sorted(set(E.s1) | set(E.s2)); rows = []
for k in range(0, len(ids), 300):
    s = ",".join(map(str, ids[k:k + 300]))
    rows.append(tap("SELECT n.dr3_source_id, g.source_id, g.ra, g.dec, g.parallax, g.parallax_error, g.pmra, g.pmdec, g.pmra_error, g.pmdec_error, "
                    "g.phot_g_mean_mag, g.unreliable_astrometry FROM gaiadr4.dr3_neighbourhood n JOIN gaiadr4.gaia_source g ON g.source_id=n.source_id "
                    f"WHERE n.probable_match='true' AND n.dr3_source_id IN ({s})"))
D = pd.concat(rows).drop_duplicates("dr3_source_id").set_index("dr3_source_id")
out = []
for r in E.itertuples():
    if r.s1 not in D.index or r.s2 not in D.index or D.loc[r.s1].parallax != D.loc[r.s1].parallax or D.loc[r.s2].parallax != D.loc[r.s2].parallax:
        out.append(dict(s1=r.s1, s2=r.s2, status="no DR4 5p match")); continue
    a, b = D.loc[r.s1], D.loc[r.s2]
    p, c = (a, b) if a.phot_g_mean_mag <= b.phot_g_mean_mag else (b, a)
    prim_ok = (5 < p.parallax <= 10) and p.parallax / p.parallax_error > 10 and str(p.unreliable_astrometry).lower() != "true"
    cd = np.cos(np.radians(p.dec))
    sep = np.hypot((c.ra - p.ra) * cd, c.dec - p.dec) * 3600
    s_au = sep / (p.parallax / 1000)
    ta = 2 <= sep <= min(10 * p.parallax, 300)
    tb = abs(c.parallax - p.parallax) <= 3 * np.hypot(c.parallax_error, p.parallax_error)
    dmu = np.hypot(c.pmra - p.pmra, c.pmdec - p.pmdec)
    sig = np.sqrt(c.pmra_error ** 2 + c.pmdec_error ** 2 + p.pmra_error ** 2 + p.pmdec_error ** 2)
    tc = dmu <= 29.78 * np.sqrt(2 * 2.5 / s_au) * p.parallax / 4.74 + 3 * sig
    out.append(dict(s1=r.s1, s2=r.s2, status="ok", prim_ok=prim_ok, sep=sep, s_au=s_au, comp_plx_snr=c.parallax / c.parallax_error,
                    a=ta, b=tb, c=tc, abcd=ta and tb and tc))
O = pd.DataFrame(out); O.to_csv(sys.argv[2], index=False)
ok = O[(O.status == "ok") & (O.prim_ok == True)]
print("pairs", len(O), "DR4 matched", int((O.status == "ok").sum()), "primary passes cuts", len(ok))
w = ok[ok.a == True]
print("within 2\"-10,000 AU:", len(w), "| pass b:", int(w.b.sum()), "| pass b+c:", int((w.b & w.c).sum()),
      "| recovery", round((w.b & w.c).mean(), 3))
hi = w[w.comp_plx_snr >= 10]
print("companion plx/err>=10:", len(hi), "recovered", int((hi.b & hi.c).sum()), round((hi.b & hi.c).mean(), 3))
