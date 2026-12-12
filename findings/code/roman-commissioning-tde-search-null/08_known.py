"""Known objects inside the searched fields: (1) transients reported to the Transient Name Server (table made by the transient search from the
Fink mirror: work/transients2/summary/tns_in_fields.csv, and the RAPID list work/tns_mirror/rapid_2026.csv), (2) the transient search's own
candidate list (work/transients2/summary/candidates_all.csv), (3) positions we have already published.  For each: the nearest sample object,
whether it is within 0.3 arcsec (i.e. it has nuclear-aperture photometry here) and what this search found for that object.
usage: 08_known.py <field> [<field> ...]    Output: work/tde/known/known_<field>.csv ; reads cand.csv of the field if it exists"""
import sys, tdelib as L
from tdelib import np, pd, T, json, os
from scipy.spatial import cKDTree
os.makedirs(L.WORK + "/known", exist_ok=True)
PUB = [("published: transient beside z~1 galaxy", 58.66332, -49.38262), ("published: NGC 1433 nova candidate", 55.566163, -47.218395), ("published: rising source", 140.911679, 26.927392),
       ("published: faint transient", 140.951956, 26.979311), ("published: COSMOS source 1", 149.940998, 2.395029), ("published: COSMOS source 2", 150.264663, 2.394148)]
tns = pd.read_csv("work/transients2/summary/tns_in_fields.csv"); rap = pd.read_csv("work/tns_mirror/rapid_2026.csv"); ca = pd.read_csv("work/transients2/summary/candidates_all.csv")
K = pd.concat([pd.DataFrame(dict(src="TNS (Fink mirror)", name=tns.name, ra=tns.ra, dec=tns.dec, note=tns.disc.astype(str))),
               pd.DataFrame(dict(src="TNS RAPID 2026", name=rap.fullname, ra=rap.ra, dec=rap.declination, note=rap.discoverydate.astype(str))),
               pd.DataFrame(dict(src="transient search", name=ca.id, ra=ca.ra, dec=ca.dec, note=ca.verdict.astype(str) + " / known: " + ca.known.astype(str))),
               pd.DataFrame(PUB, columns=["name", "ra", "dec"]).assign(src="published", note="")], ignore_index=True).drop_duplicates(["name", "ra", "dec"])
for field in sys.argv[1:]:
    OUT = L.field_dir(field); S = pd.read_parquet(OUT + "/sample.parquet"); m = json.load(open(OUT + "/sample_meta.json"))
    xi, eta = T.tan_project(K.ra.values, K.dec.values, m["ra0"], m["dec0"]); near = np.hypot(xi, eta) < 3 * 3600
    k = K[near].copy(); d, j = cKDTree(np.c_[S.xi, S.eta]).query(np.c_[xi[near], eta[near]]); k["sep"] = d; k["oid"] = S.oid.values[j]; k["ext"] = S.ext.values[j]; k["m04"] = S.m04.values[j]
    k = k[k.sep < 5.0].copy(); k["in_sample"] = k.sep < 0.3
    if os.path.exists(OUT + "/sample_gaia.parquet"): k["masked"] = pd.read_parquet(OUT + "/sample_gaia.parquet").set_index("oid").masked.reindex(k.oid).values
    if os.path.exists(OUT + "/pairs.parquet"):
        R = pd.read_parquet(OUT + "/pairs.parquet"); R = R[(R.kind == "real") & R.oid.isin(k.oid)]
        zmax = R.groupby("oid").z.agg(lambda v: v.loc[v.abs().idxmax()]); k["zmax_any_pair"] = zmax.reindex(k.oid).values
        k.loc[~k.in_sample, "zmax_any_pair"] = np.nan
    cf = OUT + "/cand.csv"
    if os.path.exists(cf) and os.path.getsize(cf) > 5:
        Cn = pd.read_csv(cf); Cn = Cn[Cn.kind == "real"]; t = Cn.groupby("oid").tier.min(); k["tier"] = t.reindex(k.oid).values; k.loc[~k.in_sample, "tier"] = np.nan
    k = k.sort_values(["src", "sep"]); k.to_csv(L.WORK + "/known/known_%s.csv" % field, index=False)
    print(field, "known positions within 5 arcsec of a sample object:", len(k), "; within 0.3 arcsec:", int(k.in_sample.sum()))
    print(k.groupby("src").agg(n=("sep", "size"), in_sample=("in_sample", "sum")).to_string())
