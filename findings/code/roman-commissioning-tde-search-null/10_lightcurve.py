"""Per-date nuclear photometry of listed objects (0.3-arcsec aperture, zero-point corrected, date means with the model error), and the
colour of the change between dates.
usage: 10_lightcurve.py <field> <list.csv with oid> <out.csv> [--tag phot-tag]"""
import sys, argparse, tdelib as L
from tdelib import np, pd, os, json
ap = argparse.ArgumentParser(); ap.add_argument("field"); ap.add_argument("list"); ap.add_argument("out"); ap.add_argument("--tag", default=""); a = ap.parse_args()
OUT = L.field_dir(a.field); sfx = "_" + a.tag if a.tag else ""; oids = pd.read_csv(a.list).oid.unique()
P = pd.read_parquet(OUT + "/phot%s.parquet" % sfx); P = P[P.oid.isin(oids)].copy(); P["filt"] = P.filt.astype(str); P["de"] = P.exp.astype(str) + "_" + P.det.astype(str)
Z = pd.read_csv(OUT + "/expmeta_zp%s.csv" % sfx); NM = json.load(open(OUT + "/noise_model%s.json" % sfx)); P["zp03"] = L.zp_eval(P, Z, "03")
P = P[(P.nbad03 == 0) & P.registered.fillna(False).astype(bool) & np.isfinite(P.f03)]; P["c03"] = P.f03 / P.zp03
rows = []
for (o, f, e), g in P.groupby(["oid", "filt", "epoch"], observed=True):
    m = NM[f]; F = max(g.c03.mean(), 0); s1 = np.sqrt(m["A2"] * (g.skyrms ** 2 * g.npix03).mean() + m["B"] * F + (m["C"] * F) ** 2)
    rows.append(dict(oid=o, filt=f, epoch=e, date=str(g.date.iloc[0]), mjd=g.mjd.mean(), n=len(g), flux_nJy=g.c03.mean(), err_nJy=s1 / np.sqrt(len(g)), min_nJy=g.c03.min(), max_nJy=g.c03.max(), n_suspect=int((g.nsus03 > 0).sum())))
R = pd.DataFrame(rows); R.to_csv(a.out, index=False); print(R.round(2).to_string(index=False))
