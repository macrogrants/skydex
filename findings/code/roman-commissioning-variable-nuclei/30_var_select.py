"""Variable galaxy nuclei: selection V0-V4 of work/tde/RULES_variable_nuclei_2026-12-12.txt applied to the pair table of a field, for the
real comparisons and for the scrambled-date and same-night controls alike.  Uses the frozen cut values of RULES_tde_2026-12-12.json.
usage: 30_var_select.py <field>
Output: work/tde/<field>/var_cutflow.csv (objects after each rule, by kind and by catalogue flag), var_list.csv (real objects passing V0-V3)"""
import sys, tdelib as L
from tdelib import np, pd, os, json
f = sys.argv[1]; D = L.field_dir(f); C = json.load(open(L.WORK + "/RULES_tde_2026-12-12.json")); fb, fr = L.FIELDS[f]["filts"]
R = pd.read_parquet(D + "/pairs.parquet"); R["filt"] = R.filt.astype(str); R["kind"] = R.kind.astype(str); key4 = ["oid", "filt", "ea", "eb"]
for t in ("d1", "d2"):
    d = R[R.kind == "disp_" + t][key4 + ["z", "D03"]].rename(columns={"z": "z_" + t, "D03": "D03_" + t}); d["kind"] = "real"
    R = R.merge(d, on=key4 + ["kind"], how="left") if len(d) else R.assign(**{"z_" + t: np.nan, "D03_" + t: np.nan})
R = R[~R.kind.str.startswith("disp_")].reset_index(drop=True); R["dispveto"] = False
for t in ("d1", "d2"): R["dispveto"] |= (R["z_" + t].abs() >= C["zdisp"]) & (R["D03_" + t].abs() >= C["fdisp"] * R.D03.abs())
R["q24"] = R.D02 / R.D04; R["q64"] = R.D06 / R.D04; onepix = (R.npixset_a == 1) | (R.npixset_b == 1); allclean = (R.ncl_a == R.n_a) & (R.ncl_b == R.n_b)
R["v0"] = ~R.masked.fillna(False).astype(bool) & (R.ext >= 0.5)
R["good"] = R.v0 & (R.frac.abs() >= C["fracmin"]) & (R.gap >= C["gapmin"]) & (R.rng_a <= C["rngmax"]) & (R.rng_b <= C["rngmax"]) & (R.q24 >= C["qlo"]) & (R.q24 <= C["qhi"]) & (R.q64 <= C["q6hi"]) & (~onepix | allclean) & ~R.dispveto
A = pd.read_parquet(D + "/sample_agn.parquet").set_index("oid"); flag = (A.xray | A.mq | A.wise_agn | A.radio).astype(bool) if "radio" in A else A.any_agn.astype(bool)
EPm = pd.read_csv(D + "/epochs.csv").drop_duplicates("epoch").set_index("epoch").mjd
def overlap(p, q):   # V3(a): the other-filter pair overlaps the primary pair in time
    if (p.ea, p.eb) == (q.ea, q.eb): return True
    if f == "pfac1084":   # filters never share dates: F087 10-14 -> 12-06 (epochs 5, 11) against any F129 pair ending 12-01 (epoch 10)
        a, b = (p, q) if p.filt == "f087" else (q, p); return (a.ea, a.eb) == (5, 11) and b.eb == 10
    return False
flow = []; lists = {}
for kind in ("real", "scramble", "split"):
    K = R[R.kind == kind]; n0 = K[K.v0].oid.nunique(); G = K[K.good & (K.z.abs() >= 3)]; prim = G[G.z.abs() >= 5]; keep = []
    for oid, pg in prim.groupby("oid"):
        g = G[G.oid == oid]; best = None
        for p in pg.sort_values("z", key=abs, ascending=False).itertuples():
            ca = [q for q in g.itertuples() if q.filt != p.filt and np.sign(q.D03) == np.sign(p.D03) and overlap(p, q)]
            cb = [q for q in g.itertuples() if q.filt == p.filt and (q.ea, q.eb) != (p.ea, p.eb) and len({q.ea, q.eb} & {p.ea, p.eb}) <= (1 if kind != "split" else 0)]
            if ca or cb: best = (p, ca, cb); break
        if best:
            p, ca, cb = best; col = np.nan; ce = np.nan
            same = [q for q in ca if (q.ea, q.eb) == (p.ea, p.eb)]
            if same:
                q = same[0]; b, r = (p, q) if p.filt == fb else (q, p); col = -2.5 * np.log10(abs(b.D03) / abs(r.D03)); ce = 1.0857 * np.hypot(b.sD / abs(b.D03), r.sD / abs(r.D03))
            keep.append(dict(oid=oid, primary_filt=p.filt, primary_pair="%d-%d" % (p.ea, p.eb), primary_z=p.z, primary_frac=p.frac, primary_D03=p.D03, primary_sD=p.sD, confirmed_other_filter=bool(ca), confirmed_third_date=bool(cb),
                             n_good_rows_z3=len(g), n_good_rows_z5=len(pg), max_abs_frac=float(g.frac.abs().max()), both_signs=bool(g.D03.gt(0).any() and g.D03.lt(0).any()), sign_primary=int(np.sign(p.D03)),
                             colour_blue_minus_red=col, colour_err=ce, m04=p.m04, ext=p.ext, m03_low=min(p.m03_a, p.m03_b), n_pixset_a=p.npixset_a, n_pixset_b=p.npixset_b, flagged=bool(flag.get(oid, False))))
    Lk = pd.DataFrame(keep); lists[kind] = Lk; fl = flag.reindex(K[K.v0].oid.unique()).fillna(False)
    flow.append(dict(kind=kind, V0_galaxies_measured=n0, V0_flagged=int(fl.sum()), V0_unflagged=int((~fl).sum()), V2_primary=prim.oid.nunique(), V2_primary_flagged=int(flag.reindex(prim.oid.unique()).fillna(False).sum()),
                     V3_confirmed=len(Lk), V3_flagged=int(Lk.flagged.sum()) if len(Lk) else 0, V3_unflagged=int((~Lk.flagged).sum()) if len(Lk) else 0, V3_by_other_filter=int(Lk.confirmed_other_filter.sum()) if len(Lk) else 0, V3_by_third_date=int(Lk.confirmed_third_date.sum()) if len(Lk) else 0))
Fl = pd.DataFrame(flow); Fl.insert(0, "field", f); r = Fl.set_index("kind").loc["real"]
Fl["recovery_flagged"] = Fl.V3_flagged / Fl.V0_flagged.replace(0, np.nan); Fl["rate_unflagged"] = Fl.V3_unflagged / Fl.V0_unflagged.replace(0, np.nan)
Fl.to_csv(D + "/var_cutflow.csv", index=False); S = pd.read_parquet(D + "/sample.parquet").set_index("oid")
Lr = lists["real"]
if len(Lr): Lr.insert(0, "field", f); Lr.insert(2, "ra", S.ra.reindex(Lr.oid).values); Lr.insert(3, "dec", S.dec.reindex(Lr.oid).values); Lr["fwhm"] = S.fwhm.reindex(Lr.oid).values; Lr["mkron"] = S.mkron.reindex(Lr.oid).values
Lr.to_csv(D + "/var_list.csv", index=False); pd.set_option("display.width", 300); pd.set_option("display.max_columns", 40); print(Fl.T.to_string())
