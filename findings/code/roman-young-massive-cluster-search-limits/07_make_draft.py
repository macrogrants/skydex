import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import shutil, glob, numpy as np, pandas as pd
ID="roman-young-massive-cluster-search-limits"
L=pd.read_csv("work/muse_ymclusters/results/limits.csv").set_index("target")
S=pd.read_csv("work/muse_ymclusters/results/summary_all.csv").set_index("target")
ORDER=["NGC1433","NGC3213","NGC7145","PGC028923"]
P=pd.read_csv("work/muse_ymclusters/results/pixel_all.csv")
try:
    C=pd.read_csv("work/muse_ymclusters/results/catalogue_matches.csv")
except Exception:
    C=pd.DataFrame()
print("passed_all:", {n: bool(L.loc[n,"passed_all"]) for n in ORDER})
print("pixel classes:\n", P.groupby(["target","tier","class_auto"]).size().to_string())
def fexc(n): return format(float(L.loc[n,"excess"]),"+.0f")+"+-"+format(float(L.loc[n,"sigma_pois"]),".0f")
def flim(col,n):
    v=L.loc[n,col]
    return "no meaningful limit (recovery below 0.02)" if not np.isfinite(v) else format(float(v),".0f")
exc=", ".join(fexc(n) for n in ORDER)
nsig=", ".join(format(float(L.loc[n,"nsig"]),"+.1f") for n in ORDER)
counts=", ".join(str(int(L.loc[n,"n_disc"]))+"/"+format(float(L.loc[n,"expected"]),".1f") for n in ORDER)
limA10=", ".join(flim("N95_extrap_hl10",n) for n in ORDER)
limB=", ".join(flim("N95_tierB_hl5_extrap",n) for n in ORDER)
recs=", ".join("/".join(format(float(L.loc[n,c]),".3f") if np.isfinite(L.loc[n,c]) else "NA" for c in ["rec_hl3","rec_hl5","rec_hl10"]) for n in ORDER)
nprov=int((P.class_auto=="cluster_provisional").sum()) if len(P) else 0
pos_notes="; ".join(f"{n}: {int(L.loc[n,'pos_known'])} SIMBAD Cl/HII-typed object(s) in the 20 kpc cone, {int(L.loc[n,'pos_tierA'])} in Tier A, {int(L.loc[n,'pos_tierB'])} in Tier B" for n in ORDER)
per=[]
for n in ORDER:
    r=L.loc[n]; s=S.loc[n]
    per.append(f"- {n}: Tier A disc count {int(r.n_disc)} vs {float(r.expected):.1f} expected from the 30-60 kpc annulus (annulus count {int(r.n_ann)}), excess {fexc(n)} ({float(r.nsig):+.2f} sigma); Tier B (point-like blue) disc count {int(r.n_tierB_disc)}, excess {float(r.excess_tierB):+.0f}; bright-core (M158 -13 to -8.5) Tier A excess {float(r.excess_bright):+.0f} ({float(r.nsig_bright):+.2f} sigma); offsets {int(r.offset_n)} usable (mean {float(r.offset_mean):.1f}, sd {float(r.offset_sd):.1f}, coverage-corrected; real corrected {float(r.real_corr):.1f}); colour-scramble diagnostic mean {float(r.scramble_mean):.1f}; disc coverage {float(r.f_disc):.3f}, annulus coverage {float(r.f_ann):.3f}; sideband excesses (bright M -17 to -15 / faint -8.5 to -6.5) {float(r.excess_bright_side):+.0f} / {float(r.excess_faint_side):+.0f}. Criteria (i) 5 sigma, (ii) bright-core 3 sigma, (iii) offsets mean+3sd: {'PASS' if bool(r.passed_all) else 'fail'} (i={bool(r.crit_i)}, ii={bool(r.crit_ii)}, iii={bool(r.crit_iii)}).")
per_target="\n".join(per)
os.makedirs("skydex/muse_ymclusters/"+ID,exist_ok=True)
shutil.copy("work/muse_ymclusters/results/ymc_radial_excess.png","skydex/muse_ymclusters/"+ID+"/ymc_radial_excess.png")
with open("skydex/muse_ymclusters/"+ID+"/tables.txt","w") as f:
    for fn,path in [("summary_all.csv","work/muse_ymclusters/results/summary_all.csv"),("limits.csv","work/muse_ymclusters/results/limits.csv"),("injection.csv","work/muse_ymclusters/results/injection.csv"),("pixel_class_counts.csv",None),("catalogue_matches.csv","work/muse_ymclusters/results/catalogue_matches.csv"),("simbad_known_cluster_hii.csv","work/muse_ymclusters/results/simbad_known_cluster_hii.csv"),("err_vs_flux.csv","work/muse_ymclusters/results/err_vs_flux.csv")]:
        f.write("### "+fn+"\n")
        if path is None:
            f.write(P.groupby(["target","tier","class_auto"]).size().reset_index(name="n").to_csv(index=False))
        elif os.path.exists(path):
            f.write(open(path).read())
        else:
            f.write("(absent)\n")
        f.write("\n")
    for path in sorted(glob.glob("work/muse_ymclusters/results/*_bins.csv")+glob.glob("work/muse_ymclusters/results/*_excess.csv")+glob.glob("work/muse_ymclusters/results/*_offsets.csv")):
        f.write("### "+os.path.relpath(path,"work/muse_ymclusters")+"\n"+open(path).read()+"\n")
    f.write("### RULES.md\n"+open("work/muse_ymclusters/RULES.md").read()+"\n")
    for n in ORDER:
        f.write(f"### results/{n}_calibration.txt\n"+open(f"work/muse_ymclusters/results/{n}_calibration.txt").read()+"\n")
    if os.path.exists("work/muse_ymclusters/results/catalogue_log.txt"):
        f.write("### catalogue_log.txt\n"+open("work/muse_ymclusters/results/catalogue_log.txt").read()+"\n")
    for extra in ["visual_notes.txt","skydex_match_provisional.txt"]:
        p="work/muse_ymclusters/results/"+extra
        if os.path.exists(p):
            f.write("### "+extra+"\n"+open(p).read()+"\n")
claim=(f"A frozen search for young massive clusters (blue, compact, mildly resolved: S/N cuts in F158/F062, F062-F158 between -0.6 and 0.9, M158 between -15 and -8.5, catalogue r50 in F158 between 0.18 and 0.45 arcsec) in the 1-20 kpc discs of NGC 1433 (9.04 Mpc, program 1089), NGC 3213 (21.984 Mpc, 1020), NGC 7145 (23.60 Mpc, 1020) and PGC 028923 (27.79 Mpc, 1049) finds no disc excess meeting the pre-set criteria: Tier A excesses over the scaled 30-60 kpc annulus are {exc} sources ({nsig} sigma in the same target order). No individual young massive cluster is claimed. Point-like blue sources (Tier B) are counted separately and are star-dominated. Catalogue-level injections (Amendment A2 model) give Tier A recovery at half-light radii 3/5/10 pc of {recs} (target order; per-magnitude values in the attached tables); where recovery is below 0.02 no Tier A limit is quoted. 95% upper limits for Tier A clusters with 10 pc half-light radius are N below {limA10}, and inclusive Tier B upper bounds (all Tier B excess attributed to clusters, hence conservative and star-contaminated) are N below {limB} (same target order). Pixel classification of every Tier A disc survivor and the Tier B brightest-30-per-target probe, SIMBAD/NED catalogue checks, and the latent-image status are stated in the entry; see caveats on inner-disc completeness and on the resolution limit at 22-28 Mpc.")
entry=f"""---
id: {ID}
name: "Young-massive-cluster search around four nearby galaxies: limits"
short_description: "YMC search in four Roman galaxy discs: no excess meets frozen criteria; limits stated"
claim: "{claim}"
claim_type: null-result
status: candidate
kind: young-massive-cluster-search-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: figure
images:
  figure: findings/assets/{ID}/ymc_radial_excess.png
  figure_caption: "Tier A (blue, mildly resolved) excess over the scaled 30-60 kpc annulus in radial bins (left) and in the 1-20 kpc disc aperture (right), per target. No target reaches the frozen 5-sigma population criterion."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1089
- Roman WFI program 1020
- Roman WFI program 1049
- NGC 1433
- NGC 3213
- NGC 7145
- PGC 028923
summary_rows:
- label: Tier A disc (1-20 kpc) excess vs 30-60 kpc annulus
  value: "{exc} (target order NGC 1433, NGC 3213, NGC 7145, PGC 028923)"
  dim: "disc counts vs annulus expectations {counts}; sigma is Poisson with annulus scaling; offsets and sidebands in the text"
- label: 95% limits, Tier A at 10 pc half-light radius (extrapolated to full disc)
  value: "N below {limA10} (same target order)"
  dim: "catalogue-level injection model (Amendment A2 in the attached rules); recovery at 3/5/10 pc is {recs}; a limit is not quoted where recovery is below 0.02"
- label: 95% inclusive Tier B upper bounds at 5 pc (star-contaminated, conservative)
  value: "N below {limB} (same target order)"
  dim: "Tier B is the point-like blue tier; attributing its whole excess to clusters makes the bound conservative; it is not a clean YMC count"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1089, 1020 and 1049; data processed and served by the Roman Science Operations Center at STScI (MAST). Galaxy distances and visit sets: parent globular-cluster search PR 739 and its 50MGC host table (NED-D and CF3-Z methods as labelled per target)."
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1089, 1020 and 1049
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No young-massive-cluster disc excess around any of the four galaxies meets the frozen criteria; scoped limits stated
  plot:
    mode: line
    x_label: Radius (kpc)
    y_label: Tier A excess vs annulus
    y_ref: 0.0
    series:
    - label: "See attached figure and tables for per-target radial excesses"
      color: "#257de0"
      points:
      - [3, 0, 0]
      - [25, 0, 0]
reproduce:
  command: "See attach/ scripts and run_all.sh in the attached code bundle; they rebuild every table in the bundle from the cached matched catalogues described in the text (gated launcher: one worker, load gate in the bundle)."
  data_inputs: "Public Roman bucket L3/L4 sky-cell catalogues (cached matched set from the parent PR 739 search, read-only) and L3 coadd images read by HTTP range requests (anonymous, read-only); SIMBAD Harvard TAP and NED TAP cone searches; Skydex index match.py"
---

## What was searched

Young massive clusters (YMCs) are blue, compact, mildly resolved star clusters a few to a hundred Myr old. This search looks for them in the discs of the same four nearby galaxies as the published globular-cluster (GC) searches (PR 739 at 2-35 kpc and PR 853 at 35-250 kpc, both old/red and point-like), with the opposite selection: NGC 1433 (55.506354, -47.222014; 9.04 Mpc NED-D; program 1089), NGC 3213 (155.322197, +19.651721; 21.984 Mpc CF3-Z; 1020), NGC 7145 (328.334196, -47.882563; 23.60 Mpc NED-D; 1020) and PGC 028923 (150.043203, +2.155949; 27.79 Mpc CF3-Z; 1049). PGC 028923 keeps the parent caveat (CF3-Z distance only, no SIMBAD name confirmation). It is distinct from the field-wide very-blue compact-source search (PR 845, whose point-like blue tier was counted but never promoted and which used no host aperture) and from the LMC cluster searches. Novelty was checked first (2026-12-12): the Skydex index (match.py as-is, no rebuild) lists no young-cluster entry for these hosts or programs, and no other muse_ym* search exists.

The dated rules file (attached) was frozen on 2026-12-12 before any YMC-box count, with two dated amendments (A1: Tier B pixel-probe scope, before counts; A2: an injection unit correction found in the first chain log before any limit was used; thresholds unchanged in both). The sample is the parent search pre-cut matched catalogue (F158 seeds matched within 0.35 arcsec in every visit filter; 255561, 184406, 186609 and 103124 rows), read-only. Frozen primary box (Tier A): S/N at least 8 in F158 and 5 in F062 (aper02), colour error at most 0.35 mag, nearest-neighbour distance at least 0.8 arcsec, |sharpness| at most 2.0 (image flags not used as cuts), F062-F158 between -0.6 and 0.9, M158 between -15 and -8.5 at the adopted distance, and resolved-compact morphology 0.18 < r50 in F158 at most 0.45 arcsec with r50 in F062 at most 0.40 and ellipticity in F158 at most 0.45. The bright-source calibration (parent search, confirmed in the attached calibration files) puts the point-source r50 locus at 0.126-0.130 arcsec in F158, so single stars fall in the separate point-like tier (Tier B, r50 at most 0.18) whatever their colour; background galaxies and HII complexes are mostly larger, redder or more elliptical than the Tier A window, and their rate in a disc-sized aperture is measured by the controls below. HII knots can enter the Tier A size window, so they are separated only at the pixel/catalogue stage (irregular, multiple, or catalogued HII = not a cluster). Signal is the 1-20 kpc disc (the <1 kpc nucleus is never used); controls are the 30-60 kpc annulus scaled by covered area (coverage grid as in the parent search), offset/shuffled discs (seed 20261212 in the rules), a colour-scramble diagnostic, and magnitude sidebands.

## Real against controls

{per_target}

The pre-set population criteria (annulus excess at least 5 sigma; bright-core excess at least 3 sigma; real count above offset mean + 3 sd with at least 8 offsets) are met by no target, so no YMC system is claimed. The colour-scramble control is a diagnostic only (it cannot test radial concentration), as in the parent search.

Positive control: SIMBAD all-types cones to the 20 kpc disc radius (control cone on NGC 1433 returns NGC 1433) contain no Cl*- or HII-typed object in any disc; the regex-matched rows are one Em* star field object at NGC 7145 and four EmG emission-line galaxies in the PGC 028923 COSMOS field, i.e. no catalogued young cluster or H II-region complex inside any searched disc to recover (counts: {pos_notes}). None passes the frozen Tier A or Tier B box. The positive control is therefore the catalogue-level injections below, and a non-detection cannot be read as proof that these discs contain no young clusters at all (see the resolution caveat); the catalogued-object recovery through the box is 0 of 0 cluster/HII-typed objects, stated plainly rather than as a rate.

Pixel classification: every Tier A disc survivor and the 30 brightest Tier B disc survivors per target (Clarification A1) were checked in L3 F158 and F062 coadd stamps with a frozen automated rule (peak position, moment ellipticity and radius, second-peak ratio, single-peak fraction, second-filter detection), classifying each as cluster-provisional, star, galaxy/HII-multiple, or artefact; class counts per target and tier are in the attached tables, and a montage of the provisional passers was rendered for visual inspection. {nprov} survivor(s) are classified cluster-provisional by the automated rule. No individual source is claimed as a new YMC in this entry: a claim would additionally require the frozen catalogue checks to be clear within 2 arcsec and the latent-image test to be run, and the per-source latent test was not run (see below), so any provisional passer is an unclaimed survivor, listed with its SIMBAD/NED/Skydex check outcome in the attached catalogue table. Catalogue checks were run through SIMBAD Harvard TAP and NED TAP (must-return controls on a known high-redshift quasar field, run first; query log attached) plus Skydex match.py (10 arcsec radius on all 29 provisional passers: 0 matches), failures recorded as not checked in the attached log. On visual inspection of the montages (notes attached), the NGC 7145 and NGC 1433 provisional stamps are compact and symmetric with no artefact morphology, while both PGC 028923 provisional passers are catalogued galaxies (SIMBAD and NED within 0.2 arcsec, redshifts 0.64 and 0.15) and are classified as known galaxies; the NGC 3213 Tier B passer has an NED galaxy counterpart at 1.4 arcsec, and both NGC 1433 provisional passers have NED counterparts within 2 arcsec. The remaining NGC 7145 provisional passers mostly show only untyped WISEA counterparts at 3-10 arcsec (two within 2 arcsec) and no SIMBAD match within 10 arcsec; they remain unclaimed survivors for the reasons above, not candidates.

## Sensitivity, limits, and caveats

Catalogue-level injections (20000 per target per half-light radius 3, 5 and 10 pc; empirical flux errors; Amendment A2 size model r50 = sqrt(stellar-locus^2 + theta_hl^2)) give Tier A recovery (in-box) at 3/5/10 pc of {recs} (target order). The honest reading of that model is important: a 5 pc cluster subtends about 0.11 arcsec at NGC 1433 and about 0.04 arcsec at the three far targets, so after convolution with the point-source locus most 3-5 pc clusters land in Tier B, not Tier A, at every distance here. Tier A therefore selects only the largest young clusters (half-light radii of order 10 pc and above, distance-dependent), and the Tier A limits below are limits on that resolved subset. The inclusive Tier B bounds attribute the whole Tier B excess to clusters and are conservative upper bounds, not detections. Pixel-level injection was not done. Inner-disc completeness is worse than the field model (catalogue sources on bright galaxy light fail size/neighbour cuts; the parent search measured this inside 2-10 kpc for point sources), so all limits here apply to clusters passing the frozen cuts as catalogued and understate any population hidden on the bright disc light; distances carry the usual caveats (largest for PGC 028923, CF3-Z only).

95% upper limits (excess floored at zero plus 1.645 conservative sigma, divided by recovery and coverage; conservative sigma is the larger of Poisson and, where at least 8 offsets exist, the offset scatter rescaled to the covered disc) are: Tier A at 10 pc, N below {limA10} in the full 1-20 kpc disc; Tier B inclusive at 5 pc, N below {limB}. Covered-area-only values are in the attached limits table. Where Tier A recovery at a given radius is below 0.02 no limit is quoted at that radius (escaping the box is not evidence of absence).

Latent-image (persistence) test: no individual source is claimed, so there is no claimed source for the per-source predecessor-exposure test to pass or fail, and this is stated as not-applicable-to-a-claim rather than as a passed test. The catalogue is multi-filter matched and the stamps are L3 coadds, which by themselves do not exclude latents (AGENTS_COMMON); the reasoning that latent images, being field-uniform, cannot manufacture a disc-versus-annulus excess is the same reasoning as in the parent entry and is not a completed per-source test. Any future claim on a provisional survivor must run that test first.
"""
open("skydex/muse_ymclusters/"+ID+"/"+ID+".md","w").write(entry)
print("wrote draft, claim chars",len(claim),"short",len("YMC search in four Roman galaxy discs: no excess meets frozen criteria; limits stated"))
