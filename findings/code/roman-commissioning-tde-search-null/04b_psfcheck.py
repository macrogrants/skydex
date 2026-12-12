"""Did the point-spread function or the calibration change between dates?  For bright isolated compact objects (ext < 0.2, AB 18.5-21.5 in the
reference filter): per filter and date, the median ratios f(0.2")/f(0.4") and f(0.3")/f(0.6") (concentration: sensitive to focus) and the
median flux at 0.3" and 0.6" relative to the object's all-date median (before any zero-point correction).
usage: 04b_psfcheck.py <field>     Output: work/tde/<field>/psfcheck.csv"""
import sys, tdelib as L
from tdelib import np, pd
f = sys.argv[1]; OUT = L.field_dir(f); S = pd.read_parquet(OUT + "/sample.parquet").set_index("oid")
star = S.index[(S.ext < 0.2) & (S.m04 > 18.5) & (S.m04 < 21.5) & (S.nn > 3.0)]
P = pd.read_parquet(OUT + "/phot.parquet", columns=["oid", "filt", "epoch", "date", "f02", "f03", "f04", "f06", "nbad03", "nsus03", "registered"]); P = P[P.oid.isin(star) & (P.nbad03 == 0) & (P.nsus03 == 0) & P.registered.fillna(False).astype(bool) & (P.f04 > 0)].copy()
P["filt"] = P.filt.astype(str); P["date"] = P.date.astype(str); P["c24"] = P.f02 / P.f04; P["c36"] = P.f03 / P.f06
for r in ("f03", "f06"): P["rel_" + r] = P[r] / P.groupby(["oid", "filt"])[r].transform("median")
t = P.groupby(["filt", "date"]).agg(n=("oid", "size"), stars=("oid", "nunique"), c24=("c24", "median"), c24_scatter=("c24", L.mad), c36=("c36", "median"), c36_scatter=("c36", L.mad), rel_f03=("rel_f03", "median"), rel_f06=("rel_f06", "median")).reset_index()
t.to_csv(OUT + "/psfcheck.csv", index=False); print(f); print(t.round(4).to_string(index=False))
