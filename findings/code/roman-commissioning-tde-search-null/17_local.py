"""Local calibration check of every tier-1/2 object: do its neighbours on the sky show the same change?
Objects within 60 arcsec of each other fall on nearly the same detector positions in every exposure, so an error of the flat field or of the
zero-point surface (detector edges, the F062 pattern) is shared by them, while a real change is not.
For each candidate, filter and date pair: neighbours = unmasked sample objects within 60 arcsec with a mean 0.3-arcsec flux of at least 300 nJy in
that filter (the candidate excluded); median and robust scatter of their fractional change frac = D / F_mean and of z; the candidate's
frac minus the local median, and that excess divided by the candidate's own fractional error.
Output: work/tde/<field>/local_check.csv.  usage: 17_local.py <field>"""
import sys, tdelib as L
from tdelib import np, pd, os
f = sys.argv[1]; OUT = L.field_dir(f); S = pd.read_parquet(OUT + "/sample.parquet").set_index("oid")
R = pd.read_parquet(OUT + "/pairs.parquet", columns=["oid", "filt", "ea", "eb", "kind", "z", "D03", "sD", "Fm", "masked"]); R = R[(R.kind == "real") & ~R.masked.fillna(False).astype(bool)].copy(); R["filt"] = R.filt.astype(str)
R["fr"] = R.D03 / R.Fm; R = R.join(S[["ra", "dec"]], on="oid"); C = pd.read_csv(OUT + "/cand.csv"); C = C[(C.kind == "real") & C.tier.isin([1, 2])]; rows = []
for c in C.itertuples():
    for fl in L.FIELDS[f]["filts"]:
        g = R[(R.filt == fl) & (R.ea == c.ea) & (R.eb == c.eb)]; me = g[g.oid == c.oid]
        if not len(me): continue
        me = me.iloc[0]; sep = np.hypot((g.ra - c.ra) * np.cos(np.radians(c.dec)), g.dec - c.dec) * 3600; nb = g[(sep < 60) & (g.oid != c.oid) & (g.Fm >= 300)]
        d = dict(oid=c.oid, ea=c.ea, eb=c.eb, filt=fl, frac=me.fr, frac_err=me.sD / me.Fm, z=me.z, n_neighbours=len(nb))
        if len(nb) >= 5:
            d.update(local_median_frac=float(nb.fr.median()), local_scatter_frac=L.mad(nb.fr), local_median_z=float(nb.z.median()), local_scatter_z=L.mad(nb.z))
            d["frac_minus_local"] = d["frac"] - d["local_median_frac"]; d["z_after_local"] = d["frac_minus_local"] / np.hypot(d["frac_err"], 1.25 * d["local_scatter_frac"] / np.sqrt(len(nb)))
            d["local_shift_in_sigma_of_median"] = d["local_median_frac"] / (1.25 * d["local_scatter_frac"] / np.sqrt(len(nb))) if d["local_scatter_frac"] > 0 else np.nan
        rows.append(d)
Q = pd.DataFrame(rows); Q.to_csv(OUT + "/local_check.csv", index=False); pd.set_option("display.width", 250); print(Q.round(3).to_string(index=False))
