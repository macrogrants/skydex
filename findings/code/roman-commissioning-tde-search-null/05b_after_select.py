"""After 05_select.py: lists for the geometry step, the differential-photometry floor, and positions of the candidates.
usage: 05b_after_select.py <field>
Output in work/tde/<field>/: list_cand.csv, cand_positions.csv, list_inj.csv (1500 recovered injections), floor.csv
floor.csv: scatter (1.4826 x MAD) of the fractional change of the 0.3-arcsec flux between dates, real comparisons outside the star mask, by
filter, object class (extended / compact) and 0.4-arcsec magnitude; and the same for the scrambled-date control."""
import sys, tdelib as L
from tdelib import np, pd, os
f = sys.argv[1]; OUT = L.field_dir(f)
C = pd.read_csv(OUT + "/cand.csv") if os.path.getsize(OUT + "/cand.csv") > 5 else pd.DataFrame(columns=["kind", "oid", "ea", "eb", "sign", "tier", "ra", "dec"]); C = C[C.kind == "real"]
C[["oid", "ea", "eb", "sign", "tier"]].to_csv(OUT + "/list_cand.csv", index=False)
c = C.drop_duplicates("oid"); c.assign(id=["%s_%d" % (f, o) for o in c.oid])[["id", "ra", "dec"]].to_csv(OUT + "/cand_positions.csv", index=False)
T = pd.read_csv(OUT + "/inj_result.csv"); T = T[T.rec12 & ~T.masked.fillna(False).astype(bool)]; T.sample(min(1500, len(T)), random_state=2)[["oid", "ea", "eb", "sign", "dxi", "deta"]].to_csv(OUT + "/list_inj.csv", index=False)
R = pd.read_parquet(OUT + "/pairs.parquet", columns=["oid", "kind", "filt", "frac", "z", "ext", "m04", "masked", "D03", "m03_a", "m03_b"]); R = R[~R.masked.fillna(False).astype(bool) & R.kind.isin(["real", "scramble"])]
R["rel"] = R.D03 / ((R.m03_a + R.m03_b) / 2); R["cls"] = np.where(R.ext > 0.5, "extended", "compact"); R["mb"] = pd.cut(R.m04, [10, 19, 20, 21, 22, 23, 24.6])
t = R.groupby(["kind", "filt", "cls", "mb"], observed=True).agg(n=("rel", "size"), median=("rel", "median"), scatter=("rel", L.mad), z_scatter=("z", L.mad)).reset_index()
t.to_csv(OUT + "/floor.csv", index=False); print(t[t.kind == "real"].round(4).to_string(index=False)); print("candidates:", len(c), "object-pairs:", len(C))
