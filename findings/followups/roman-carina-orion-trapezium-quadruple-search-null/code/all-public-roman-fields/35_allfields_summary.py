"""All-fields extension, step 5: tables of the extended search.

Per field and mode: the real cut flow summed over tiles, and the scrambled controls summed over tiles seed by seed
(mean, standard deviation, fraction of seeds with at least one survivor).  Survivors and isolated near misses are listed
one row per star.  The expected number of false survivors is the sum of the control means over all fields.

Inputs : work/trapezium/allfields/fields_plan.csv, tiles.csv, results/real_*.json, real_*_K1_<mode>.parquet, ctl_*.jsonl, inj_*.parquet
Outputs: work/trapezium/deliverables/allfields/fields.csv, cutflow_controls.csv, expected_false_survivors.csv, survivors.csv,
         isolated_near_misses.csv, injections.csv, summary.json
Run    : .venv/bin/python code/trapezium/35_allfields_summary.py
"""
import os, sys, json, glob
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from allfields import *
RD = os.path.join(AF, "results"); OUT = os.path.join(DELIV, "allfields"); os.makedirs(OUT, exist_ok=True)
plan = pd.read_csv(os.path.join(AF, "fields_plan.csv")); TL = pd.read_csv(os.path.join(AF, "tiles.csv"))
ST = ["n_S2_in_footprint", "G0_cliques_in_image", "G1_d1>=0.7", "G2_any_tier", "G3_size", "K1_chi2", "I1_isolated", "FINAL", "I1b_isolated", "FINALb"]
rows = []; exp = []; frows = []; done_tiles = 0; PSL = {}
# what the search can and cannot reach in each field (written before the results were looked at, from distance and latitude alone)
NOTE = {2: "hopeless for the LMC itself: at 50 kpc the parallax is 0.02 mas, no member can reach parallax/error >= 5, and 15 arcsec is 0.75 pc; only Galactic foreground stars are searched",
        72: "hopeless for the SMC itself (62 kpc, parallax 0.016 mas); only Galactic foreground stars are searched",
        3: "nearly hopeless for M13 itself: at 7.4 kpc the parallax is 0.135 mas, so only stars with errors below 0.027 mas (G < 15, giants) are eligible, and 15 arcsec is 0.5 pc in a crowded core; otherwise foreground",
        4: "hopeless for the bulge population (8 kpc, crowding, extinction, Gaia incomplete); the eligible stars are the foreground disc within about 3 kpc; standard mode only",
        12: "galaxy field at high latitude (NGC 1433): sparse foreground only", 23: "galaxy field at high latitude (NGC 1316 region): sparse foreground only", 30: "deep extragalactic field (COSMOS): sparse foreground only",
        14: "the Carina Nebula field of the first search (16 detector images); its cluster stars sit in the 0.35 to 0.50 mas window", 15: "Orion Nebula region, 400 pc: the one field with a known nearby young population",
        1: "disc field at b = 5 to 22 deg with the old clusters NGC 6791, 6811 and 6819; no star-forming region", 60: "disc field with the open cluster NGC 6866 (1.4 kpc, about 0.5 Gyr)",
        7: "old open cluster NGC 2506 (3.1 kpc): members eligible only at the bright end", 18: "field around a very bright star; disc foreground"}
def note(f):
    if f.field in NOTE: return NOTE[f.field]
    if abs(f.b) >= 25: return "sparse high-latitude field: too few eligible stars for four to fall within 15 arcsec by chance or otherwise; counted for completeness"
    if abs(f.b) < 3: return "Galactic plane: dense and reddened; eligible stars are within a few kpc; searched, chance rate from the controls"
    return "low-latitude disc field; searched"
for f in plan.itertuples():
    tl = TL[TL.field == f.field]; real = []; ctl = []
    for u in tl.itertuples():
        p = os.path.join(RD, "real_%d_%d_%d.json" % (f.field, u.i, u.j))
        if os.path.exists(p): real.append(json.load(open(p)))
        seen = set()
        for p in sorted(glob.glob(os.path.join(RD, "ctl_%d_%d_%d.jsonl" % (f.field, u.i, u.j))) + glob.glob(os.path.join(RD, "ctl_%d_%d_%d.s*.jsonl" % (f.field, u.i, u.j)))):
            for l in open(p):
                try: r = json.loads(l)
                except ValueError: continue
                if (r["control"], r["seed"]) not in seen:
                    seen.add((r["control"], r["seed"])); ctl.append(r)
    complete = len(real) == len(tl); done_tiles += len(real)
    fr = dict(field=f.field, name=f.name if isinstance(f.name, str) else "", ra=f.ra, dec=f.dec, l=f.l, b=f.b, programs=f.programs, n_exposures=f.n_exposures, filters=f.filters, first=f.first, last=f.last,
              median_exptime_s=f.median_exptime_s, n_tiles=f.n_tiles, searchable_area_deg2=f.searchable_area_deg2, gaia_per_deg2_probe=f.gaia_per_deg2, wide_mode=int(f.wide), tiles_searched=len(real),
              n_gaia_in_footprint=sum(r["n_gaia_in_footprint"] for r in real), n_eligible_in_footprint=sum(r["std"]["n_S2_in_footprint"] for r in real), note=note(f))
    for m in ("std", "wide"):
        if m == "wide" and not f.wide: continue
        R = {k: sum(r[m][k] for r in real if m in r) for k in ST}
        row = dict(field=f.field, name=fr["name"], mode=m, tiles=len(tl), tiles_searched=len(real), **{"real_" + k: R[k] for k in ST})
        for c in (("C2", "C3") if m == "std" else ("C2", "C3W")):
            cc = pd.DataFrame([dict(seed=r["seed"], i=r["i"], j=r["j"], **{k: r[m][k] for k in ST}) for r in ctl if r["control"] == c and m in r])
            if not len(cc):
                row["%s_seeds" % c] = 0; continue
            nt = cc.groupby("seed").size(); full = nt.index[nt == len(tl)]            # seeds present for every tile of the field
            S = cc[cc.seed.isin(full)].groupby("seed")[ST].sum()
            row["%s_seeds" % c] = len(S)
            if complete and len(S): PSL.setdefault((m, c), []).append(pd.DataFrame(dict(field=f.field, seed=S.index.values, FINAL=S.FINAL.values)))
            if len(S):
                for k in ("G0_cliques_in_image", "G3_size", "K1_chi2", "I1_isolated", "FINAL", "FINALb"):
                    row["%s_%s_mean" % (c, k)] = float(S[k].mean()); row["%s_%s_sd" % (c, k)] = float(S[k].std(ddof=1)) if len(S) > 1 else np.nan
                row["%s_frac_seeds_FINAL_ge1" % c] = float((S.FINAL >= 1).mean()); row["%s_frac_seeds_FINAL_ge_real" % c] = float((S.FINAL >= R["FINAL"]).mean())
                exp.append(dict(field=f.field, mode=m, control=c, seeds=len(S), expected_false_survivors=float(S.FINAL.mean()), real_survivors=R["FINAL"]))
        rows.append(row)
        fr["%s_K1" % m] = R["K1_chi2"]; fr["%s_I1" % m] = R["I1_isolated"]; fr["%s_FINAL" % m] = R["FINAL"]
    frows.append(fr)
FT = pd.DataFrame(frows); CF = pd.DataFrame(rows); EX = pd.DataFrame(exp); PS = {k: pd.concat(v, ignore_index=True) for k, v in PSL.items()}
FT.to_csv(os.path.join(OUT, "fields.csv"), index=False); CF.to_csv(os.path.join(OUT, "cutflow_controls.csv"), index=False); EX.to_csv(os.path.join(OUT, "expected_false_survivors.csv"), index=False)

# survivors and isolated near misses, one row per star
K = []
for p in sorted(glob.glob(os.path.join(RD, "real_*_K1_*.parquet"))):
    t = pd.read_parquet(p)
    if len(t): K.append(t[t.pass_I1 | t.pass_I1b])
K = pd.concat(K, ignore_index=True) if K else pd.DataFrame()
def star_rows(T, prefix):
    out = []
    if not len(T): return pd.DataFrame()
    T = T.copy(); T["key"] = [" ".join(str(x) for x in sorted(r)) for r in T[["sid0", "sid1", "sid2", "sid3"]].values.tolist()]
    T = T.sort_values(["mode"]).drop_duplicates("key", keep="first")          # a standard-mode quartet is listed once ("std" sorts before "wide")
    T = T.sort_values(["field", "P3"]).reset_index(drop=True); T["rank"] = T.groupby("field").cumcount() + 1     # names are stable per field
    for r in T.itertuples():
        for k, c in enumerate(np.argsort([getattr(r, "G%d" % q) for q in range(4)], kind="stable")):      # letters A to D by G magnitude, brightest first, as in the dossier and on the plates
            out.append(dict(name="%s%d-%d" % (prefix, r.field, r.rank), field=r.field, mode=r.mode, tier=r.tier, centroid_ra=r.ra, centroid_dec=r.dec, d_min_arcsec=r.d1, d_max_arcsec=r.d6, ratio_d6_d1=r.ratio, ratio_d2_d1=r.r21,
                            distance_pc=r.dpc, d_max_AU=r.d6 * r.dpc, chi2_9dof=r.chi2, p_chi2=r.p_chi2, N_iso=r.N_iso, N_ann=r.N_ann, P_false=r.P3, N_iso_b=r.N_iso_b, P_false_b=r.P3_b,
                            pass_I1=bool(r.pass_I1), pass_F1=bool(r.pass_F1), pass_F1b=bool(r.pass_F1b), star="ABCD"[k], gaia_dr3_source_id=str(getattr(r, "sid%d" % c)), ra=getattr(r, "ra%d" % c), dec=getattr(r, "dec%d" % c),
                            G=getattr(r, "G%d" % c), parallax=getattr(r, "plx%d" % c), parallax_error=getattr(r, "eplx%d" % c), pmra=getattr(r, "pmra%d" % c), pmdec=getattr(r, "pmdec%d" % c), ruwe=getattr(r, "ruwe%d" % c)))
    return pd.DataFrame(out)
SV = star_rows(K[K.pass_F1] if len(K) else K, "AF"); NM = star_rows(K[~K.pass_F1] if len(K) else K, "NM")
SV.to_csv(os.path.join(OUT, "survivors.csv"), index=False); NM.to_csv(os.path.join(OUT, "isolated_near_misses.csv"), index=False)

# injections
I = [pd.read_parquet(p) for p in glob.glob(os.path.join(RD, "inj_*.parquet"))]
if I:
    I = pd.concat(I, ignore_index=True); I["ok"] = I.all_s2 & I.all_inb & I.pass_F1
    I["Gbin"] = pd.cut(I.Gfaint_inj, [11, 14, 16, 17, 18, 19.1], right=False).astype(str)
    a = I.groupby(["field", "mode", "dpc"]).agg(injected=("ok", "size"), eligible=("all_s2", "mean"), K1=("pass_K1", lambda s: float((s & I.loc[s.index, "all_s2"]).mean())), recovered=("ok", "mean")).reset_index()
    b = I.groupby(["field", "mode", "dpc", "Gbin"]).agg(injected=("ok", "size"), recovered=("ok", "mean")).reset_index()
    a.to_csv(os.path.join(OUT, "injections.csv"), index=False); b.to_csv(os.path.join(OUT, "injections_by_magnitude.csv"), index=False)
tot = {}
from scipy.stats import poisson
for (m, c), g in (EX.groupby(["mode", "control"]) if len(EX) else []):
    lam = float(g.expected_false_survivors.sum()); nreal = int(g.real_survivors.sum())
    tot["%s_%s" % (m, c)] = dict(fields=int(len(g)), expected_false_survivors=lam, real_survivors=nreal, poisson_p_at_least_real=float(poisson.sf(nreal - 1, lam)) if nreal > 0 else 1.0)
    P = PS.get((m, c))
    if P is not None and len(P):
        full = P.groupby("seed").field.nunique(); full = full.index[full == P.field.nunique()]; S = P[P.seed.isin(full)].groupby("seed").FINAL.sum()
        if len(S): tot["%s_%s" % (m, c)].update(seeds_common_to_all_fields=int(len(S)), per_seed_total_mean=float(S.mean()), per_seed_total_sd=float(S.std(ddof=1)) if len(S) > 1 else None,
                                              per_seed_total_max=int(S.max()), frac_seeds_total_ge1=float((S >= 1).mean()), frac_seeds_total_ge_real=float((S >= nreal).mean()))
summ = dict(fields=len(plan), tiles=len(TL), tiles_searched=done_tiles, area_deg2=float(plan.searchable_area_deg2.sum()), n_gaia_in_footprint=int(FT.n_gaia_in_footprint.sum()), n_eligible_in_footprint=int(FT.n_eligible_in_footprint.sum()),
            real=dict(std=dict(K1=int(CF[CF["mode"] == "std"].real_K1_chi2.sum()), I1=int(CF[CF["mode"] == "std"].real_I1_isolated.sum()), FINAL=int(CF[CF["mode"] == "std"].real_FINAL.sum())),
                      wide=dict(K1=int(CF[CF["mode"] == "wide"].real_K1_chi2.sum()), I1=int(CF[CF["mode"] == "wide"].real_I1_isolated.sum()), FINAL=int(CF[CF["mode"] == "wide"].real_FINAL.sum()))),
            expected_false_survivors=tot, n_survivor_quartets=int(SV.name.nunique()) if len(SV) else 0)
json.dump(summ, open(os.path.join(OUT, "summary.json"), "w"), indent=1); print(json.dumps(summ, indent=1))
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
c = [x for x in ["field", "mode", "tiles_searched", "real_n_S2_in_footprint", "real_G0_cliques_in_image", "real_K1_chi2", "real_I1_isolated", "real_FINAL", "C2_seeds", "C2_K1_chi2_mean", "C2_I1_isolated_mean", "C2_FINAL_mean", "C3_FINAL_mean", "C3W_FINAL_mean", "C2_frac_seeds_FINAL_ge1"] if x in CF.columns]
print(CF[(CF.real_K1_chi2 > 0) | (CF.real_FINAL > 0)][c].round(2).to_string(index=False))
