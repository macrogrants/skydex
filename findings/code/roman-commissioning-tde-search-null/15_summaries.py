"""Two summary tables per field, from files written by earlier steps.
1. position_accuracy.csv: injected point sources recovered by the frozen rules (geom_inj.csv, inj_truth.csv), by filter and by signal-to-noise
   of the difference source in a 0.2-arcsec aperture: distance between the fitted position of the difference source and the TRUE injected
   position (err50/68/95/99, arcsec), and the offset of the difference source from the host's Gaussian-fit peak in the same filter (offg) and
   in the reference filter (refoffg) for these sources, all injected within 0.03 arcsec of the catalogue position.
2. agn_recovery.csv: of the sample objects with an active-nucleus indicator (x03_fieldcats.py: X-ray source, Milliquas, AllWISE W1-W2 >= 0.8)
   and without, how many change at |z| >= 3 and >= 5 in any filter and date pair (real comparisons outside the star mask) and how many
   reached tier 1 or 2.
usage: 15_summaries.py <field>"""
import sys, tdelib as L
from tdelib import np, pd, os
f = sys.argv[1]; OUT = L.field_dir(f)
G = pd.read_csv(OUT + "/geom_inj.csv"); T = pd.read_csv(OUT + "/inj_truth.csv")[["oid", "dxi", "deta"]]; G = G.merge(T, on="oid"); G = G[np.isfinite(G.diff_dE)]
G["err"] = np.hypot(G.diff_dE - G.dxi, G.diff_dN - G.deta); G["snb"] = pd.cut(G.diff_sn02, [0, 4, 6, 8, 12, 16, 24, 40, 1e9]); rows = []
for (fl, b), g in G.groupby(["filt", "snb"], observed=True):
    q = lambda v, p: float(np.nanpercentile(v, p)) if np.isfinite(v).any() else np.nan
    rows.append(dict(filt=fl, snb=str(b), n=len(g), med_dE=float((g.diff_dE - g.dxi).median()), med_dN=float((g.diff_dN - g.deta).median()), sig_dE=L.mad(g.diff_dE - g.dxi), sig_dN=L.mad(g.diff_dN - g.deta),
                     err50=q(g.err, 50), err68=q(g.err, 68), err95=q(g.err, 95), err99=q(g.err, 99), offg50=q(g.off_g, 50), offg95=q(g.off_g, 95), refoffg50=q(g.ref_off_g, 50), refoffg95=q(g.ref_off_g, 95)))
P = pd.DataFrame(rows); P.to_csv(OUT + "/position_accuracy.csv", index=False); pd.set_option("display.width", 250); print(P.round(4).to_string(index=False))
if os.path.exists(OUT + "/sample_agn.parquet"):
    A = pd.read_parquet(OUT + "/sample_agn.parquet").set_index("oid"); S = pd.read_parquet(OUT + "/sample.parquet").set_index("oid")
    R = pd.read_parquet(OUT + "/pairs.parquet", columns=["oid", "kind", "z", "masked"]); R = R[(R.kind == "real") & ~R.masked.fillna(False).astype(bool)]; zmax = R.assign(az=R.z.abs()).groupby("oid").az.max()
    C = pd.read_csv(OUT + "/cand.csv"); sel = set(C[(C.kind == "real") & C.tier.isin([1, 2])].oid) if len(C) else set()
    D = pd.DataFrame(dict(zmax=zmax)).join(A[["xray", "radio", "mq", "wise_agn"]]).join(S[["ext"]]); D["cls"] = np.where(D.ext > 0.5, "extended", "compact"); D["sel"] = D.index.isin(sel)
    for c in ("xray", "radio", "mq", "wise_agn"): D[c] = D[c].fillna(False).astype(bool)
    D["any3"] = D.xray | D.mq | D.wise_agn; rows = []
    for name, m in (("X-ray source", D.xray), ("Milliquas", D.mq), ("AllWISE W1-W2 >= 0.8", D.wise_agn), ("radio source (not used in 'any')", D.radio), ("X-ray or Milliquas or WISE", D.any3), ("none of X-ray, Milliquas, WISE", ~D.any3)):
        for cl in ("extended", "compact"):
            g = D[m & (D.cls == cl)]; rows.append(dict(indicator=name, cls=cl, n=len(g), n_z3=int((g.zmax >= 3).sum()), n_z5=int((g.zmax >= 5).sum()), n_selected=int(g.sel.sum()), frac_z5=float((g.zmax >= 5).mean()) if len(g) else np.nan))
    Q = pd.DataFrame(rows); Q.to_csv(OUT + "/agn_recovery.csv", index=False); print(Q.round(4).to_string(index=False))
