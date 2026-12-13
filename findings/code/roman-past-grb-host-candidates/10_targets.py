"""Track B target list: one row per past burst whose arcsecond position lies inside a Roman image.

Best position per burst = the smallest stated 90% error radius among the Swift table (XRT, UVOT), the UKSSDC XRT
list and the HEASARC swiftgrb table (XRT, UVOT, optical transient); positions read from circulars are added by hand
in trackB_positions_extra.csv (source circular given there).  "GRB 060602B" is dropped: it is the Galactic X-ray
burster Swift J1749.4-2807, not a gamma-ray burst.
Inputs : work/grb/overlap_lists.csv, work/grb/trackB_positions_extra.csv (optional)
Outputs: work/grb/trackB_targets.csv, trackB_positions_all.csv
Run    : .venv/bin/python code/grb/10_targets.py
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fp import *
N = pd.read_csv(os.path.join(W, "overlap_lists.csv"))
I = N[(N.n_exp_inside > 0) & (N.src != "heasarc_grbcat") & ~N.kind.isin(["BAT", "coarse"]) & (N.grb != "060602B")].copy()
xf = os.path.join(W, "trackB_positions_extra.csv")
if os.path.exists(xf):
    X = pd.read_csv(xf, dtype={"grb": str}); X["src"] = "circular"; I = pd.concat([I, X], ignore_index=True)
I["grb"] = I.grb.astype(str)
I[["grb", "src", "kind", "ra", "dec", "err_arcsec"] + (["ref"] if "ref" in I else [])].sort_values(["grb", "err_arcsec"]).to_csv(os.path.join(W, "trackB_positions_all.csv"), index=False)
F = Footprint(imaging_only=True); rows = []
for g, gg in I.groupby("grb"):
    q = gg.assign(e=gg.err_arcsec.fillna(99)).sort_values("e").iloc[0]
    cv = F.cover(q.ra, q.dec); ee = F.e.iloc[sorted(set(x[0] for x in cv))]
    rows.append(dict(grb=g, ra=q.ra, dec=q.dec, err_arcsec=q.err_arcsec, pos_src="%s %s" % (q.src, q.kind), ref=(q.ref if "ref" in gg and isinstance(q.get("ref"), str) else ""),
                     progs=" ".join(str(p) for p in sorted(ee.prog.unique())), n_exp=len(ee), filters=" ".join(sorted(ee.filt.unique())), total_s=round(ee.exptime.sum()),
                     first=ee.start.min()[:10] if len(ee) else "", last=ee.start.max()[:10] if len(ee) else "", min_edge_arcsec=round(min([x[2] for x in cv]), 1) if cv else np.nan))
T = pd.DataFrame(rows); T.to_csv(os.path.join(W, "trackB_targets.csv"), index=False); print(T.to_string(index=False))
