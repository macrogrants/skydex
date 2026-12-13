"""01: deepvar searchable sample x wdseq PFAC (1084) box passers (RULES sec.1).
Read-only reuse of deepvar sample/lc_coverage and wdseq passers_1084 /
passers_gaia_1084. Threads=1 before numpy. Outputs own work folder only."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

OUT = "work/muse_wdpuls/results"; os.makedirs(OUT, exist_ok=True)
log = []
def say(s): print(s, flush=True); log.append(str(s))

def sph(ra, dec):
    r = np.radians(np.asarray(ra, float)); d = np.radians(np.asarray(dec, float))
    return np.c_[np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)]
def sep_arcsec(ra1, dec1, ra2, dec2):
    c = np.clip(np.sum(sph(ra1, dec1) * sph(ra2, dec2), axis=-1), -1, 1)
    return np.degrees(np.arccos(c)) * 3600

# unit check: synthetic pair 3.14 arcsec apart must return 3.14 (arcsec units)
chk = float(sep_arcsec(265.0, 73.0, 265.0, 73.0 + 3.14 / 3600.0))
say(f"UNIT CHECK synthetic 3.14as pair -> {chk:.3f} arcsec (require 3.14+-0.01)")
assert abs(chk - 3.14) < 0.01

samp = pd.read_csv("work/muse_deepvar/results/sample.csv")
cov = pd.read_csv("work/muse_deepvar/results/lc_coverage.csv")
searchable = cov.loc[cov.searchable == True, "rid"].astype(int)  # noqa: E712
dv = samp[samp.rid.astype(int).isin(searchable)].copy()
say(f"deepvar frozen sample rows={len(samp)} searchable={len(dv)}")
dv["m158_deepvar"] = 31.4 - 2.5 * np.log10(dv.f_f158.values)

pas = pd.read_parquet("work/muse_wdseq/results/passers_1084.parquet",
                      columns=["ra", "dec", "tier", "C1", "C2", "m_f158", "m_f106", "nn_parent_arcsec"])
say(f"wdseq passers_1084 rows={len(pas)} tiers={pas.tier.value_counts().to_dict()}")
tree = cKDTree(sph(pas.ra.values, pas.dec.values))
dist, idx = tree.query(sph(dv.ra.values, dv.dec.values), k=1)
dv["match_sep"] = np.degrees(2 * np.arcsin(np.clip(dist / 2, 0, 1))) * 3600
dv["passer_idx"] = idx
for c in ["tier", "C1", "C2", "m_f158", "m_f106", "nn_parent_arcsec"]:
    dv[f"wdseq_{c}"] = pas[c].values[idx]
dv["dm158"] = dv.m158_deepvar.values - dv.wdseq_m_f158.values

# multiplicity diagnostic: count passers within 1 arcsec via radius query on a subset count
pairs = tree.query_ball_point(sph(dv.ra.values, dv.dec.values), r=np.radians(1.0 / 3600.0) * 2)  # chord approx for 1as at these coords (radians on unit sphere ~ chord)
nmult = np.array([len(p) for p in pairs])
dv["n_passers_1as_approx"] = nmult
say(f"matches <1as: {(dv.match_sep < 1.0).sum()} ; <0.5as: {(dv.match_sep < 0.5).sum()} ; "
    f"<2as: {(dv.match_sep < 2.0).sum()} ; median sep of <1as matches: {dv.loc[dv.match_sep < 1.0, 'match_sep'].median():.4f}as ; "
    f"stars with >1 passer within ~1as (chord approx): {int((nmult > 1).sum())}")
m1 = dv[dv.match_sep < 1.0]
say(f"<1as matches by wdseq tier: {m1.wdseq_tier.value_counts(dropna=False).to_dict()}")

primary = m1[m1.wdseq_tier == "A"].copy()
say(f"PRIMARY sample (tier A, <1as) N={len(primary)} ; median |dm158|={primary.dm158.abs().median():.4f} mag ; "
    f"dm158 p10/p90={primary.dm158.quantile(0.1):.3f}/{primary.dm158.quantile(0.9):.3f} ; "
    f"C2 finite frac={np.isfinite(primary.wdseq_C2.values).mean():.3f}")
ens = dv[~(dv.match_sep < 1.0)].copy()
say(f"non-box ensemble N={len(ens)}")

# Gaia flags via wdseq provenance only: match primary passer position to passers_gaia_1084 (<1as)
gcols = ["ra", "dec", "gaia_sep", "gaia_source_id", "gaia_MG", "gaia_plx", "gaia_support", "gaia_refute"]
g = pd.read_parquet("work/muse_wdseq/results/passers_gaia_1084.parquet", columns=gcols)
gtree = cKDTree(sph(g.ra.values, g.dec.values))
gd, gi = gtree.query(sph(primary.ra.values, primary.dec.values), k=1)
primary["gaia_wdseq_sep"] = np.degrees(2 * np.arcsin(np.clip(gd / 2, 0, 1))) * 3600
primary["gaia_row"] = primary.gaia_wdseq_sep.values < 1.0
for c in gcols[2:]:
    primary[c] = np.where(primary.gaia_row.values, g[c].values[gi], np.nan)
say(f"Gaia (wdseq file) rows matched <1as: {int(primary.gaia_row.sum())}/{len(primary)} ; "
    f"support={int((primary.gaia_support == True).sum())} refute={int((primary.gaia_refute == True).sum())}")  # noqa: E712

# flag fractions on deepvar light-curve points of the primary sample (measured, not cut)
lc = pd.read_parquet("work/muse_deepvar/results/lightcurves.parquet", columns=["rid", "image_flags"])
for nm, rids in [("primary", primary.rid.values), ("ensemble", ens.rid.values)]:
    sub = lc[lc.rid.isin(set(rids.astype(int)))]
    f30 = float(((sub.image_flags.values.astype(np.int64) >> 30) & 1 == 1).mean()) if len(sub) else np.nan
    f0 = float(((sub.image_flags.values.astype(np.int64) & 1) == 1).mean()) if len(sub) else np.nan
    say(f"FLAG fractions {nm}: points={len(sub)} bit30_OTHER_BAD_PIXEL={f30:.4f} bit0={f0:.4f} (measured, no cut)")

keep = ["rid", "ra", "dec", "m158_deepvar", "match_sep", "wdseq_tier", "wdseq_C1", "wdseq_C2",
        "wdseq_m_f158", "wdseq_m_f106", "wdseq_nn_parent_arcsec", "dm158", "n_passers_1as_approx",
        "gaia_wdseq_sep", "gaia_row", "gaia_sep", "gaia_source_id", "gaia_MG", "gaia_plx",
        "gaia_support", "gaia_refute"]
primary[keep].to_csv(f"{OUT}/sample_box.csv", index=False)
dv.assign(is_primary=((dv.match_sep < 1.0) & (dv.wdseq_tier == "A"))).to_csv(f"{OUT}/match_all_searchable.csv", index=False)
ens[["rid", "ra", "dec", "m158_deepvar"]].to_csv(f"{OUT}/ensemble_rids.csv", index=False)
m1[["rid", "ra", "dec", "match_sep", "wdseq_tier", "wdseq_C1", "wdseq_C2", "wdseq_m_f158", "dm158"]].to_csv(f"{OUT}/matches_by_tier.csv", index=False)
with open(f"{OUT}/build_log.txt", "w") as f: f.write("\n".join(log) + "\n")
say("DONE01")
