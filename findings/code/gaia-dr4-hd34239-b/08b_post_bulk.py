"""Bulk version of 08_post.py (same rules, batched ADQL):
 (1) DR3 re-check (Amendment 3) via gaiadr4.dr3_neighbourhood (ALL neighbour rows, epoch-propagated separations):
     veto if any DR3 neighbour with a parallax lies within 1000 mas;
 (2) Gaia DR4 pair tables gbms_multiples / nss_resolved_pair (companion or primary id);
 (3) Gaia-only class (WD / UCD / M).
usage: python3 08b_post_bulk.py <pairs.csv> <out.csv>"""
import sys, io, time, urllib.request, urllib.parse
import numpy as np, pandas as pd
UA = {"User-Agent": "Mozilla/5.0 (generic research client)"}
def tap(q):
    d = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}).encode()
    for k in range(5):
        try:
            t = urllib.request.urlopen(urllib.request.Request("https://gea.esac.esa.int/tap-server/tap/sync", data=d, headers=UA), timeout=150).read().decode()
            if not t.lstrip().startswith("<"): return pd.read_csv(io.StringIO(t))
        except Exception: pass
        time.sleep(5 * (k + 1))
    raise SystemExit("query failed: " + q[:200])
P = pd.read_csv(sys.argv[1])
P["MG_c"] = P.G_c + 5 * np.log10(P.plx_p / 100)
cls = np.where(P.MG_c > 3.25 * P.bp_rp_c + 9.625, "WD", np.where((P.MG_c >= 15) | ((P.bp_rp_c >= 3.3) & (P.MG_c >= 13)), "UCD", "M/other"))
P["cls"] = np.where(P.bp_rp_c.isna() & (P.MG_c >= 15), "UCD?", cls)
comp = sorted(set(P.comp_id.astype("int64"))); allid = sorted(set(comp) | set(P.prim_id.astype("int64")))
veto = set(); nbtxt = {}
for k in range(0, len(comp), 150):
    s = ",".join(map(str, comp[k:k + 150]))
    t = tap("SELECT n.source_id, n.dr3_source_id, n.angular_distance, n.probable_match, d3.parallax, d3.phot_g_mean_mag FROM gaiadr4.dr3_neighbourhood n "
            f"LEFT JOIN gaiadr3.gaia_source d3 ON d3.source_id=n.dr3_source_id WHERE n.source_id IN ({s})")
    for r in t.itertuples():
        if r.angular_distance < 1000 and pd.notna(r.parallax): veto.add(r.source_id)
        nbtxt.setdefault(r.source_id, []).append(f"{r.dr3_source_id}:{r.angular_distance:.0f}mas:plx={r.parallax}")
gm, rp = set(), set()
for k in range(0, len(allid), 150):
    s = ",".join(map(str, allid[k:k + 150]))
    a = tap(f"SELECT source_id1, source_id2 FROM gaiadr4.gbms_multiples WHERE source_id1 IN ({s}) OR source_id2 IN ({s})")
    b = tap(f"SELECT source_id FROM gaiadr4.nss_resolved_pair WHERE source_id IN ({s})")
    gm |= set(zip(a.source_id1, a.source_id2)); rp |= set(b.source_id)
gpairs = gm | {(b, a) for a, b in gm}
P["dr3_veto"] = P.comp_id.isin(veto)
P["dr3_nb"] = P.comp_id.map(lambda i: "; ".join(nbtxt.get(i, [])))
P["in_gbms_multiples"] = [(c, p) in gpairs for c, p in zip(P.comp_id, P.prim_id)]
P["comp_in_any_gbms_multiple"] = P.comp_id.isin({a for a, b in gpairs})
P["in_nss_resolved_pair"] = P.comp_id.isin(rp) | P.prim_id.isin(rp)
P.to_csv(sys.argv[2], index=False)
ok = ~P.dr3_veto
new = ok & ~P.in_gbms_multiples & ~P.in_nss_resolved_pair
print("pairs", len(P), "pass DR3 re-check", int(ok.sum()), "of which not in DR4 pair tables", int(new.sum()),
      "| T1:", int((ok & P.T1).sum()), int((new & P.T1).sum()))
print("classes (pass DR3, not in tables):", P[new].groupby("cls").size().to_dict())
