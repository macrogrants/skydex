"""Resolved neighbours of white dwarfs (rules R1, R2): catalogue sources 0.15-3.0 arcsec from a primary-sample white dwarf in non-crowded fields.
-> work/wd/resolved_neighbours.csv (every neighbour cluster with its measurements and chance-alignment probability), printed summary."""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import pandas as pd, json
from wdexcess import ALLF, PIV, rsd
T = pd.read_csv(W + "/wd_table.csv").set_index("iwd"); NB = pd.read_parquet(W + "/neighbours.parquet"); E = pd.read_parquet(W + "/phot_exposure.parquet"); DEN = pd.read_parquet(W + "/local_density.parquet")
kf = E.drop_duplicates("key").set_index("key"); NB["filt"] = kf.filt.reindex(NB.key.values).values; NB["visit"] = kf.visit.reindex(NB.key.values).values; NB["prog"] = kf.prog.reindex(NB.key.values).values
DEN["filt"] = kf.filt.reindex(DEN.key.values).values
FL = pd.read_csv(W + "/wd_filter.csv"); wdflux = FL.set_index(["iwd", "filt"]).flux.to_dict()
BAD = json.load(open(W + "/calib_flags.json"))["bad_bits"]
NB = NB[(NB.d >= 0.15) & (NB.d <= 3.0) & NB.iwd.isin(T.index[(T["sample"] == "primary") & ~T.crowded_prog])].copy(); rows = []
cov = E[E.onchip].groupby(["iwd", "filt"]).key.nunique().to_dict()
for iwd, t in NB.groupby("iwd"):
    t = t.sort_values("psf_flux", ascending=False); used = np.zeros(len(t), bool); x = t.dxi.values; y = t.deta.values
    for i in range(len(t)):
        if used[i]: continue
        m = (~used) & (np.hypot(x - x[i], y - y[i]) < 0.12); used |= m; c = t[m]
        r = dict(iwd=iwd, wd=T.loc[iwd, "wd"], ra=T.loc[iwd, "ra"], dec=T.loc[iwd, "dec"], G=T.loc[iwd, "G"], pm=T.loc[iwd, "pm"], progs=" ".join(map(str, sorted(set(c.prog)))), n_exp=int(c.key.nunique()), n_visit=int(c.visit.nunique()),
                 sep=float(np.hypot(c.dxi.median(), c.deta.median())), sep_rsd=float(rsd(c.d)), pa=float(np.degrees(np.arctan2(c.dxi.median(), c.deta.median())) % 360), frac_ext=float(c.is_extended.fillna(False).astype(bool).mean()),
                 filters=" ".join(f for f in ALLF if f in set(c.filt)))
        ratios = {}
        for f, cf in c.groupby("filt"):
            r["flux_" + f] = float(cf.psf_flux.median()); r["nexp_" + f] = int(cf.key.nunique()); r["ncov_" + f] = int(cov.get((iwd, f), 0)); w = wdflux.get((iwd, f), np.nan); r["ratio_" + f] = r["flux_" + f] / w if np.isfinite(w) else np.nan; ratios[f] = r["ratio_" + f]
        fs = [f for f in ALLF if f in ratios and np.isfinite(ratios[f])]; wd_f = [f for f in ALLF if np.isfinite(wdflux.get((iwd, f), np.nan))]
        if len(fs) >= 2: r["redder"] = bool(ratios[fs[-1]] > ratios[fs[0]])
        elif fs and wd_f and PIV[wd_f[0]] < PIV[fs[0]] and cov.get((iwd, wd_f[0]), 0) > 0: r["redder"] = True     # seen only in redder filters than the bluest one in which the white dwarf is measured
        else: r["redder"] = None
        fr = fs[-1] if fs else c.filt.iloc[0]; d = DEN[(DEN.iwd == iwd) & (DEN.filt == fr)]
        if len(d):
            rho = float(np.mean([(fl >= r["flux_" + fr]).sum() for fl in d.fluxes]) / d.area.iloc[0]); r["rho_brighter"] = rho; r["p_chance"] = float(1 - np.exp(-np.pi * rho * r["sep"] ** 2)); r["p_filter"] = fr
            r["n_brighter_in_60arcsec"] = float(np.mean([(fl >= r["flux_" + fr]).sum() for fl in d.fluxes]))
        rows.append(r)
R = pd.DataFrame(rows)
if len(R):
    R["passes_R1"] = (R.n_exp >= 2) & (R.frac_ext < 0.5) & (R.redder == True); R["reported"] = R.passes_R1 & (R.p_chance < 0.01)
    R = R.sort_values(["reported", "p_chance"], ascending=[False, True]); R.to_csv(W + "/resolved_neighbours.csv", index=False)
    print("neighbour clusters within 3 arcsec of %d primary white dwarfs in non-crowded programs: %d; detected in >=2 exposures: %d; pass R1: %d; pass R1 and P<0.01: %d" % (
        NB.iwd.nunique(), len(R), int((R.n_exp >= 2).sum()), int(R.passes_R1.sum()), int(R.reported.sum())))
    print("sum of chance probabilities over all >=2-exposure clusters (expected chance pairs if all were unrelated):", round(float(R[R.n_exp >= 2].p_chance.sum()), 2))
    pd.set_option("display.width", 250); print(R[R.reported][["wd", "ra", "dec", "G", "sep", "pa", "n_exp", "filters", "p_chance", "p_filter", "progs"]].to_string())
else: print("no neighbours")
