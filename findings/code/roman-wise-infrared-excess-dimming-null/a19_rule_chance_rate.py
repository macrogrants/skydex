"""Channel A descriptive control for the Roman contamination rule (written after the verdict counts were seen; changes no
verdict). How often would the rule flag a star by chance? For stars with a W3 excess the same neighbour criteria
(EXTENDED or RED with S_excess/S_nir <= 3000; unclassified with ratio <= 3000; point-like RJ >= 30 percent) are evaluated
on Roman sources in the OUTER annulus 6.5-12 arcsec (outside the W3 beam, same stamp, same depth), giving a surface
density per star; the chance probability of at least one such source between r_blind and 6 arcsec follows from Poisson
statistics with that density. Compared with the observed flagged fraction. Output: rule_chance_rate.csv"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "code/dyson"); from a_lib import *
V = pd.read_csv(OUT + "/vetting_verdicts.csv", dtype={"id": str}); NB = pd.read_csv(OUT + "/roman_neighbours_all.csv", dtype={"id": str}); S = pd.read_csv(OUT + "/excess_main.csv", dtype={"source_id": str})
V = V[(V.verdict != "UNDETERMINED")].merge(S[["source_id", "ex3", "ex4"]], left_on="id", right_on="source_id"); V = V[V.ex3]; NB = NB.merge(V[["id", "Sx3_mJy", "r_blind"]], on="id")
NB["ratio3"] = NB.Sx3_mJy * 1e6 / NB.S_nir_nJy; NB["rj3"] = NB.S_nir_nJy * 1e-6 * (1.5 / 11.6) ** 2 / NB.Sx3_mJy
NB["q_ext"] = (NB.EXTENDED | NB.RED) & (NB.ratio3 <= 3000); NB["q_unc"] = ~NB.classified & (NB.ratio3 <= 3000); NB["q_rj"] = ~NB.EXTENDED & ~NB.RED & (NB.rj3 >= 0.3); NB["q_any"] = NB.q_ext | NB.q_unc | NB.q_rj; NB["q_extrj"] = NB.q_ext | NB.q_rj
A_out = np.pi * (12.0 ** 2 - 6.5 ** 2); rows = []
for nm, col in (("extended/red or RJ (verdict CONTAMINATION-PLAUSIBLE)", "q_extrj"), ("any incl. unclassified", "q_any")):
    out = NB[(NB.sep > 6.5) & (NB.sep <= 12.0)].groupby("id")[col].sum().reindex(V.id).fillna(0).values; rin = np.where(col == "q_rj", 3.0, V.r_blind.values); A_in = np.pi * (6.0 ** 2 - V.r_blind.values ** 2)
    p = 1 - np.exp(-out / A_out * A_in); dens = out.sum() / (A_out * len(V)); pglob = 1 - np.exp(-dens * A_in)
    obs = NB[(NB.sep <= 6.0)].groupby("id")[col].sum().reindex(V.id).fillna(0).values > 0
    rows.append(dict(criterion=nm, n_stars=len(V), observed_flagged=int(obs.sum()), observed_frac=round(obs.mean(), 3), chance_frac_per_star_density=round(p.mean(), 3), chance_frac_global_density=round(pglob.mean(), 3), density_per_arcmin2=round(dens * 3600, 1), expected_chance_flagged=round(pglob.sum(), 1)))
    # radial profile of qualifying sources (per arcsec^2 per star)
    for lo, hi in ((0.75, 2), (2, 4), (4, 6), (6.5, 9), (9, 12)):
        k = (NB.sep > lo) & (NB.sep <= hi) & NB[col]; print("%-52s %4.1f-%4.1f arcsec: %5d sources, %.4f per arcsec2 per star" % (nm, lo, hi, k.sum(), k.sum() / (np.pi * (hi ** 2 - lo ** 2) * len(V))))
R = pd.DataFrame(rows); R.to_csv(OUT + "/rule_chance_rate.csv", index=False); pd.set_option("display.width", 250); print(R.to_string(index=False))
