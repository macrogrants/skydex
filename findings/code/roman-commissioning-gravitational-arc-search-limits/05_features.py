import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
from scipy import stats

# Feature table: visual measurements from Stage-C zooms (method stated per row).
# Coordinates of strand midpoints are visual estimates from the native-res zooms.
rows = [
 dict(fid="FA3128-1", tid="Abell3128", kind="cluster", prog="1061",
      ra=52.7352, dec=-52.4706, cra=52.7347, cdec=-52.4720,
      length_arcsec=15.0, width_arcsec=0.7, tau_deg=15.0, tau_method="visual from F158/F062 zoom: strand wraps SW side of BCG, runs NW-SE; tangential dir wrt frozen centre at strand position is NW-SE",
      zone="core/central boundary", cls="arc-like-rejected",
      fail="criterion 6 (galaxy-centred: two concentric strands wrap the catalogued BCG NAME CMB2024 SPT-CL J0330-5228 BCG, rvz 0.44, ~10arcsec away) and criterion 4 borderline (r~5-18arcsec from frozen Abell centre, visual); criterion 5 not met by nearest catalogue sources (C1 1.38-2.80 vs blue threshold 1.21)",
      catalogue="nearest sample2: 2.5arcsec m158=20.70 C1=2.80; 3.5arcsec m158=19.12 C1=1.82; 4.0arcsec m158=20.52 C1=1.38 (strand itself uncatalogued); annulus med C1=1.51",
      companion="YES - bright BCG nucleus within ~10arcsec of strands, strands concave toward BCG",
      simbad="nearest galaxy-like to strand: ACT-CL J0330.9-5228 (ClG) 4.5arcsec; to BCG approx position: NAME CMB2024 SPT-CL J0330-5228 BCG (rG, rvz 0.43969) 6.3arcsec - background cluster at z~0.44 projected on Abell 3128 (foreground z~0.061)",
      skydex="30arcsec: 1 table-row match (roman-j033138-522330-lsb-galaxy-candidate table row 24, 10.9arcsec); no primary finding",
      note="Two concentric curved strands (outer ~15arcsec, inner ~10arcsec) in both F158 and F062. NOT claimed here: galaxy/BCG-centred wrt frozen Abell centre; possible BCG-scale lens in background SPT cluster - referred to coordinator/lens scope. Distinct from PR580 (263.570746,+73.300260), >200deg away."),
 dict(fid="FA3128-2", tid="Abell3128", kind="cluster", prog="1061",
      ra=52.75981, dec=-52.48256, cra=52.7347, cdec=-52.4720,
      length_arcsec=np.nan, width_arcsec=np.nan, tau_deg=np.nan, tau_method="n/a - no feature at flagged position in zoom (either filter)",
      zone="outer (r~67arcsec flagged)", cls="rejected-none",
      fail="no feature at Stage-B flagged position at native resolution; nearest elongated objects are ordinary centred edge-on galaxies ~12arcsec away",
      catalogue="nearest sample2: 4.4arcsec m158=26.21 C1=1.67; 6.2arcsec m158=24.08 C1=1.01 (faint, unrelated)",
      companion="n/a",
      simbad="nearest galaxy SMH J033100.7-522850.8 (G, rvz 0.44565) 15.9arcsec",
      skydex="not queried individually (no feature); cone runs for FA3128-1 covered the field",
      note="Stage-B ds2 smudge did not survive native zoom."),
 dict(fid="F1062-1", tid="1062_NAME_RRB2014_RM_J035250.8-492809.2", kind="cluster", prog="1062",
      ra=58.2023, dec=-49.4695, cra=58.209221, cdec=-49.450038,
      length_arcsec=8.0, width_arcsec=1.5, tau_deg=20.0, tau_method="visual from F158 zoom: faint wisp S of group elongated roughly E-W; tangential at r~72arcsec S of centre is roughly E-W",
      zone="outer", cls="tidal/merger",
      fail="criterion 6 (bright companions within 2-4arcsec, diffuse connecting light) and criterion 5 unmeasured (F062 zoom panel has no coverage at group in chosen cell visit)",
      catalogue="sources in group: m158=18.66 C1=2.27 (2.1arcsec), 18.86/1.93, 19.68/2.01, 20.03/2.26, 20.72/1.39; annulus med C1=2.15, blue threshold 1.85 - group is red overall",
      companion="YES - multiple bright galaxies within 3.5arcsec of wisp centroid",
      simbad="nearest galaxy-like: the cluster itself NAME RRB2014 RM J035250.8-492809.2 (ClG) 24.2arcsec, no rvz",
      skydex="30arcsec: 0 matches",
      note="Galaxy group with diffuse intra-group/tidal light; wisp is group light, not a detached arc."),
 dict(fid="C1084-1", tid="CTRL1084_2", kind="control", prog="1084",
      ra=264.4210, dec=73.67835, cra=264.445635, cdec=73.679738,
      length_arcsec=np.nan, width_arcsec=np.nan, tau_deg=np.nan, tau_method="n/a - ordinary centred edge-on galaxy offset ~8arcsec from flagged approx position (A1 exclusion)",
      zone="control r~40arcsec wrt fake centre", cls="rejected-ordinary-galaxy",
      fail="criterion 6/A1: centred disk galaxy light, not a detached feature",
      catalogue="nearest sample2: 2.3arcsec m158=25.80 C1=0.21; 7.7arcsec m158=18.27 C1=0.53",
      companion="n/a (the galaxy itself)",
      simbad="NOT CHECKED (60arcsec cone returned empty/TAP fail on 2026-12-12; control cone OK)",
      skydex="30arcsec: 0 matches",
      note="Control recording-set member rejected at zoom; controls yield 0 recorded features."),
]
F = pd.DataFrame(rows)
def rpa(r):
    de = (r.ra - r.cra) * np.cos(np.radians(r.cdec)) * 3600
    dn = (r.dec - r.cdec) * 3600
    return np.hypot(de, dn), np.degrees(np.arctan2(de, dn)) % 360
rr = [rpa(r) for _, r in F.iterrows()]
F["r_centre_arcsec"] = [x[0] for x in rr]; F["pa_from_centre_deg"] = [x[1] for x in rr]
F.to_csv("work/muse_arcs/results/features.csv", index=False)
print(F[["fid", "cls", "r_centre_arcsec", "pa_from_centre_deg", "tau_deg"]].to_string(index=False))

# Orientation test on recorded features with tau (clusters + controls)
S = F[np.isfinite(F.tau_deg.values)]
ntang = int((S.tau_deg.values <= 30).sum()); nrad = int((S.tau_deg.values >= 60).sum()); n = len(S)
binom = stats.binomtest(ntang, n, 1/3, alternative="greater") if n else None
print(f"orientation: n={n} tangential(tau<=30)={ntang} radial(tau>=60)={nrad} intermediate={n-ntang-nrad}")
print("binomial vs p=1/3 (greater):", None if binom is None else binom.pvalue)
if n >= 3:
    print("KS vs Uniform(0,90):", stats.kstest(S.tau_deg.values, "uniform", args=(0, 90)))
else:
    print("KS not meaningful for n<3; counts only")

# Areas inspected
C = pd.read_csv("work/muse_jellyfish/results/clusters_frozen.csv", dtype={"prog": str})
cov = {}
for p in ["1049", "1061", "1062", "1084"]:
    for suf in ["", "_fix2"]:
        try:
            d = pd.read_csv(f"work/muse_arcs/results/rendered_{p}{suf}.csv")
        except Exception:
            continue
        for _, r in d[d.stage == "A"].iterrows():
            cov[str(r.tid)] = float(r["cov"])  # fix2 overwrites 1049 controls
tot_arcmin2 = 0.0; tot_nominal = 0.0
print("\nper-cluster annulus area (arcmin^2, coverage-weighted using StageA cov):")
for _, r in C.iterrows():
    R = float(r.R); area_nom = np.pi * (R**2 - 100) / 3600.0
    c = cov.get(str(r.cluster_id), np.nan)
    tot_arcmin2 += area_nom * c; tot_nominal += area_nom
    print(r.cluster_id, r.prog, f"R={R:.0f} nominal={area_nom:.3f} covA={c} weighted={area_nom*c:.3f}")
print(f"TOTAL cluster annulus: nominal {tot_nominal:.2f} arcmin^2, coverage-weighted {tot_arcmin2:.2f} arcmin^2 = {tot_arcmin2/3600:.3f} deg^2")
with open("work/muse_arcs/results/orientation_summary.txt", "w") as fh:
    fh.write(f"recorded features with tau: n={n} (cluster {int((S.kind=='cluster').sum())}, control {int((S.kind=='control').sum())})\n")
    fh.write(f"tangential tau<=30: {ntang}; radial tau>=60: {nrad}; intermediate: {n-ntang-nrad}\n")
    fh.write(f"binomial test vs p=1/3 greater: p={binom.pvalue:.3f}\n" if binom else "n=0\n")
    fh.write(f"cluster annulus coverage-weighted area {tot_arcmin2:.2f} arcmin^2 ({tot_arcmin2/3600:.4f} deg^2) of nominal {tot_nominal:.2f} arcmin^2\n")
print("saved features.csv + orientation_summary.txt")
