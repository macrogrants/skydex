"""Channel A control (c), evaluation: the contamination rule of cuts_A section 6 applied to the seven Hephaistos
candidates with the Legacy Survey DR10 Tractor rows (a08) standing in for a Roman image and the AllWISE atlas centroids
(a10). r_blind = 1.0 arcsec (ground-based seeing). EXTENDED = Tractor type REX/EXP/DEV/SER. S_nir is replaced by the
z-band flux (0.92 micron; 1 nanomaggy = 3.631 microJy), which makes the ratio test stricter than with a 1.5 micron flux
for red galaxies (they are fainter in z). Published contamination (Ren et al. 2024): A, B, G.
Output: heph/hephaistos_rule.csv and a printed table."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "code/dyson"); from a_lib import OUT
N = pd.read_csv(OUT + "/heph/legacy_neighbours_all.csv"); X = pd.read_csv(OUT + "/controls_excess_full.csv"); W = pd.read_csv(OUT + "/wise_image_checks_controls.csv"); C = pd.read_csv(OUT + "/controls_cand.csv")
W = W.merge(C[["id", "name"]], on="id"); rows = []; pub = {"A": "radio source 4.9 arcsec", "B": "radio source 0.4 arcsec", "G": "radio source 5.0 arcsec"}
for x in X[X.kind == "hephaistos"].itertuples():
    n = N[(N.name == x.name) & (N.sep > 1.0)].copy(); Sx3 = max(x.F3 - x.F3p, 0); Sx4 = max(x.F4 - x.F4p, 0); n["S_z_uJy"] = n.flux_z * 3.631; n["ext"] = n.type.isin(["REX", "EXP", "DEV", "SER"])
    n3 = n[(n.sep <= 6) & n.ext & (n.S_z_uJy > 0)]; n4 = n[(n.sep <= 12) & n.ext & (n.S_z_uJy > 0)]
    r3 = (Sx3 * 1e6 / n3.S_z_uJy) if len(n3) else pd.Series(dtype=float); r4 = (Sx4 * 1e6 / n4.S_z_uJy) if len(n4) else pd.Series(dtype=float)
    w = W[W.name == x.name]; w = w.iloc[0] if len(w) else None; L = x.name[-1]
    flag_nb = bool((r3 <= 3000).any() and x.ex3) or bool((r4 <= 3000).any() and x.ex4) or bool(((r3 <= 3000).any() or (r4 <= 3000).any()) and not (x.ex3 or x.ex4))
    rows.append(dict(cand=L, selected_by_this_search=bool(x.ex3 or x.ex4), Sx3_mJy=round(Sx3 * 1e3, 2), Sx4_mJy=round(Sx4 * 1e3, 2), n_ext_within6=len(n3), n_ext_within12=len(n4), nearest_ext_arcsec=round(float(n[n.ext].sep.min()), 2) if n.ext.any() else np.nan,
                     min_ratio_W3=round(float(r3.min()), 0) if len(r3) else np.nan, min_ratio_W4=round(float(r4.min()), 0) if len(r4) else np.nan, rule_neighbour_flag=flag_nb,
                     w3_off_w1=None if w is None else round(w.get("w3_off_w1", np.nan), 2), w4_off_w1=None if w is None else round(w.get("w4_off_w1", np.nan), 2), OFFSET=None if w is None else w.get("OFFSET"), CIRRUS=None if w is None else w.get("CIRRUS"),
                     legacy_rows=int((N.name == x.name).sum()), published=pub.get(L, "none published")))
R = pd.DataFrame(rows).sort_values("cand")
# band-specific WISE image flags (amendment A8): a band counts if this search selects the star in it, or, for stars this
# search does not select at all, if the published excess is in that band (all seven have published W3 and W4 excess)
xs = X[X.kind == "hephaistos"].assign(cand=lambda d: d.name.str[-1]).set_index("cand").reindex(R.cand); e3 = xs.ex3.values | ~(xs.ex3 | xs.ex4).values; e4 = xs.ex4.values | ~(xs.ex3 | xs.ex4).values
wm = W[W.name.str.startswith("Hephaistos")].assign(cand=lambda d: d.name.str[-1]).set_index("cand").reindex(R.cand)
R["OFFSET"] = (e3 & (wm.w3_off_w1.values > 2.0)) | (e4 & (wm.w4_off_w1.values > 4.0)); R["CIRRUS"] = (e3 & (wm.w3_cirrus.values > 0.3)) | (e4 & (wm.w4_cirrus.values > 0.3))
R["flagged_by_rule"] = R.rule_neighbour_flag | R.OFFSET | R.CIRRUS; R.to_csv(OUT + "/heph/hephaistos_rule.csv", index=False)
pd.set_option("display.width", 300); print(R.to_string(index=False)); k = R[R.cand.isin(["A", "B", "G"])]; print("published-contaminated candidates flagged by the rule: %d of %d (%s)" % (k.flagged_by_rule.sum(), len(k), ", ".join(k.cand[k.flagged_by_rule])))
