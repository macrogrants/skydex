import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, json, shutil
W="work/muse_filaments"; R=W+"/results"; ID="roman-commissioning-intercluster-filament-search-limits"
rr=pd.read_csv(R+"/pairs_real_with_ctrl.csv"); inj=pd.read_csv(R+"/injections.csv"); summ=json.load(open(R+"/summary.json"))
rec=inj.groupby("ninj").recovered.agg(["mean","count"]).reset_index()
def pairline(r):
    return (f"- {r.pair_id} (program {int(r.prog)}): {r.a} <-> {r.b}, sep {r.sep:.0f} arcsec, midpoint RA {r.ra_mid:.5f} Dec {r.dec_mid:+.5f}; "
            f"masked bridge Nb={int(r.Nb)} mu(sidebands)={r.mu:.1f} excess={r.excess:.1f} S={r.S:.2f}, halves {r.half1:.0f}/{r.half2:.0f}, "
            f"empirical p={r.p_emp:.2f} (valid controls {int(r.nctrl_valid)}, control S range {r.ctrl_S_min:.1f}..{r.ctrl_S_max_x:.1f}, median {r.ctrl_S_med:.1f}), "
            f"empirical 95% excess limit {r.excess95_empirical:.0f} sources ({100*r.excess95_empirical/r.mu:.0f}% of mu), PASS={r.PASS}")
pairs_txt="\n".join(pairline(r) for r in rr.itertuples())
rec_txt="; ".join(f"{int(row.iloc[0])} injected: {row.iloc[1]:.2f} (n={int(row.iloc[2])})" for _,row in rec.iterrows())
points=(chr(10)+chr(32)*6).join(f"- [{int(row.iloc[0])}, {row.iloc[1]:.3f}, {(row.iloc[1]*(1-row.iloc[1])/row.iloc[2])**0.5:.3f}]" for _,row in rec.iterrows())
short="Galaxy bridges between 4 verified cluster pairs (1049, 1084): no filament passes controls; limits stated"
assert len(short)<=120, len(short)
claim=("A frozen search for galaxy filaments/bridges on the axes between verified cluster pairs in the Roman "
 "commissioning fields finds no filament that passes its pre-set criteria. The verified-centre audit (19 centres from the "
 "wave-1 cluster search, read-only) leaves only four eligible nearest-neighbour pairs with 600-3600 arcsec separation: "
 "three in COSMOS (program 1049) and one in PFAC (program 1084). Programs 1061 (Abell 3128 field) and 1062 each contain "
 "only one verified centre, so they have no pair and are out of scope (the 16 program-1061 cluster-search peaks tile the "
 "single Abell 3128 system and are not distinct verified clusters). For each pair the masked catalogue density in the "
 "bridge strip (along-axis fraction 0.30-0.70, half-width 60 arcsec, sources within 180 arcsec of either cluster centre "
 "or within 20 arcsec of a bright m158<17.5 source excluded) is compared with equal-area sidebands and with 21 rotated/"
 "shifted control axes through the identical pipeline. Masked excesses are -107, +94, -129 and -52 sources (S = -3.8, "
 "+5.3, -5.3, -1.0) with empirical control p-values 0.80, 0.50, 0.82 and 0.65: 0 of 4 pairs pass. The one nominally "
 "positive axis (1049 [KLI2012]_9 to HIROCS_J100103.2+024546) has a negative second-half excess and half its valid "
 "controls score at or above it (control S up to 103), so it is clustered background, not a filament. Pooled over the "
 "four axes the fractional excess is -4.2% with an empirical (control-scatter) 95% upper limit of +7.9%; per-pair "
 "empirical limits and all counts are tabulated. Catalogue-level injections of 25-400 synthetic galaxies along a "
 "45-degree control axis are recovered (S>=5, excess>=20) at pooled fractions 0.25/0.50/0.50/1.00/1.00, but the "
 "injection axes have positive baselines (S=+3.8, +5.7, -2.0, +2.1), so low-density recovery is baseline-driven and "
 "clean sensitivity is only at >=200 injected galaxies per axis. This search covers catalogue galaxy density between "
 "the four frozen pairs only; it is distinct from the PR742 stellar-stream line search (point sources on a free grid) "
 "and from the PR784 intracluster-light measurement (diffuse light around single clusters). No pixel claim is made: "
 "no pair passed the catalogue pass criterion, so no L3 pixel verification was triggered.")
md=f"""---
id: {ID}
name: 'Roman commissioning fields: inter-cluster galaxy filament search and its limits'
short_description: '{short}'
claim: '{claim}'
claim_type: null-result
status: candidate
kind: intercluster-filament-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/profile_excess.webp
    label: 'Masked bridge excess per along-axis bin (5 bins, fraction 0.30-0.70) for the four frozen pairs, bridge strip minus sidebands; errors are Poisson-formula only and understate the clustered-background scatter shown in the control distributions'
  - src: findings/assets/{ID}/controls_S.webp
    label: 'Real-axis S (red star) against valid rotated/shifted control axes (grey) per pair, identical masked pipeline; dashed line is the frozen S>=5 part of the pass criterion'
  crosshair: false
  fov_arcsec: 240
  survey: auto
  blink_surveys: []
  scale_label: catalogue-density profiles, not sky images; see tables for strip parameters
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1061
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Scope from verified-centre audit
  value: '19 verified centres read-only (1049:14, 1061:1 Abell 3128, 1062:1, 1084:3); 4 frozen nearest-neighbour pairs with 600-3600 arcsec separation (3x1049, 1x1084); 1061 and 1062 have no pair'
  dim: 'pair list, strip, masks, controls and pass criterion frozen in RULES.md (2026-12-12 22:32 UTC) before any axis density was computed; 600 arcsec floor is geometric (bridge segment must clear the 180 arcsec cluster masks)'
- label: Per-pair masked bridge excess vs controls (0 of 4 PASS)
  value: '{pairs_txt}'
  dim: 'bridge = fraction 0.30-0.70 along axis, half-width 60 arcsec; mu from equal-area sidebands at 210-330 arcsec perpendicular; masks = 180 arcsec around either original cluster centre plus 20 arcsec around distinct m158<17.5 sources; p_emp from 17 rotated + 4 shifted control axes, identical pipeline; PASS needs S>=5, excess>=20, p<=0.05, valid coverage and both halves positive'
- label: Pooled limit
  value: 'pooled fractional excess {summ["pooled_frac_excess"]*100:.1f}%, Poisson 95% upper {summ["pooled_frac95"]*100:.1f}% (formal, understated), empirical control-scatter 95% upper {summ["pooled_frac95_empirical"]*100:.1f}%; bridge area {summ["bridge_area_arcsec2"]:.0f} arcsec2'
  dim: 'pairs share [KLI2012]_9 and sky, so pooled figures are descriptive; per-pair empirical 95% excess limits (excess + 1.64 x control-excess SD) are in the previous row and tables'
- label: Injection recovery (catalogue level)
  value: '{rec_txt}; injection-axis baselines S=+3.82,+5.67,-2.03,+2.11 for pairs 1-4'
  dim: '20 trials per (pair, Ninj) along each pair 45-degree rotated axis, sigma 30 arcsec perpendicular; recovery = S>=5 and excess>=20 on that axis; low-Ninj recovery is baseline-driven, clean sensitivity >=200 galaxies per axis; injection counts are coverage-unscaled (amendment A1)'
- label: Mask survival and checks
  value: 'unmasked S: -3.76, +4.51, -5.78, -2.57 (same signs as masked); Skydex index positions at the four midpoints (300 arcsec) return only unrelated table rows, no filament entry'
  dim: 'index commit bc40040 (2026-12-12T20:31:28Z, 657 findings); no pair passed, so no L3 pixel verification was triggered and no pixel claim is made; pooled multi-visit catalogue, latent test not applicable'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1084 (and the audited 1061/1062 centre lists); data processed and served by the Roman Science Operations Center at STScI (MAST). Verified cluster centres: wave-1 muse_clusters search via SIMBAD (Harvard mirror TAP).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No inter-cluster galaxy filament passes controls; empirical pooled overdensity limit +7.9%
  plot:
    mode: line
    x_label: Injected galaxies along a 45-degree control axis
    y_label: Fraction recovered at S>=5, excess>=20 (catalogue level)
    y_ref: 0.5
    series:
    - label: "Pooled over 4 pairs (baselines positive on 2 axes)"
      color: "#257de0"
      points:
      {points}
reproduce:
  command: 'See attached code bundle and run_all.sh; they rebuild every table from the public bucket products and the read-only wave-1 catalogues.'
  data_inputs: 'Public Roman bucket products via wave-1 muse_clusters sample2 catalogues (programs 1049, 1084); verified centres from work/muse_icl cluster_final.csv as frozen in RULES.md'
---

## What was searched

Galaxy (catalogue source) density on the axes between verified cluster
pairs — not a free-grid line search (that is the PR742 stellar-stream
search, point sources), and not diffuse light around single clusters
(that is PR784 intracluster light). The pair list comes only from the 19
verified centres of the wave-1 cluster search (PR700, read-only): program
1061 has one (Abell 3128; its 16 cluster-search peaks tile that single
system) and program 1062 has one, so neither has a pair. The frozen
nearest-neighbour, 600-3600 arcsec rule leaves four pairs (three in
program 1049 COSMOS, one in program 1084 PFAC), listed in the summary.

Rules, strip geometry, masks, controls and the pass criterion were frozen
in a dated file before any bridge density was computed (amendments A1 in
the attached rules record an injection-count approximation and an added
empirical pooled diagnostic, both after the main search; no pass criterion
changed). Sources are the wave-1 sample2 catalogues (140,022 sources in
1049; 658,682 in 1084): extended sources kept, image flags not used as a
rejection. The bridge strip is the middle 40% of the pair axis
(fraction 0.30-0.70) with half-width 60 arcsec; the background is two
equal-area sidebands 210-330 arcsec to either side. Sources within
180 arcsec of either cluster centre and within 20 arcsec of a distinct
bright (m158<17.5) source are masked in the primary test, identically for
real and control axes. Coverage below 0.75 invalidates an axis (by the
30-arcsec-cell rule in the rules); all four real axes and 19-21 of 21
controls per pair are valid.

## Result

No pair passes. Masked excesses are -107 (S=-3.8, p=0.80), +94 (S=+5.3,
p=0.50, second half negative), -129 (S=-5.3, p=0.82) and -52 (S=-1.0,
p=0.65) sources. Control axes through this cluster-rich field routinely
score high: control S reaches 103, 25 and 15 on the three COSMOS pairs,
and the median control excess on pair 2 is +89 sources, essentially the
real-axis value of +94. Removing the masks does not change any sign
(unmasked S = -3.8, +4.5, -5.8, -2.6), so no excess is created or hidden
by the cluster/halo masks. Because no pair passed, no L3 pixel
verification was triggered and no filament is claimed from any axis.

Pooled over the four (non-independent) axes, the fractional excess is
-4.2%. The formal Poisson 95% upper limit (-1.3%) understates the scatter;
using the control-axis excess scatter instead gives a 95% upper limit of
+7.9% fractional overdensity in the bridge strips (per-pair empirical
limits are +24%, +102%, +25% and +9% of the sideband level). Those
empirical limits, not the Poisson ones, are the sensitivity of this
search: clustered galaxy background, including other clusters crossed by
rotated axes, dominates over counting noise.

Catalogue-level injections (25-400 galaxies along each pair 45-degree
control axis, 20 trials per amplitude) are recovered at pooled fractions
0.25, 0.50, 0.50, 1.00 and 1.00, but two injection axes already pass at
baseline (S=+3.8 and +5.7 before any injection), so the low-amplitude
recovery is chance association with background structure, as in PR742.
Clean sensitivity is only at 200 or more injected galaxies per axis.
Injections are catalogue-level only and do not measure pixel completeness.

## Checks and limits

Skydex index checks at the four pair midpoints (300 arcsec, index commit
bc40040 of 2026-12-12) return only unrelated table rows (quasar-pair
control samples, transient and lens tables); there is no existing Roman
inter-cluster filament entry. The measurement pools many visits, so the
single-exposure latent-image test does not apply (stated; no single-date
source is claimed). Not done: colour-slice density (the pairs may mix
redshifts, and no redshift is measured here), all non-nearest pairs,
pairs closer than 600 arcsec (no unmasked bridge exists by the frozen
geometry), and L3 pixel surface-brightness bridges (no catalogue pass
triggered them; diffuse-light bridges are the PR784 method around single
clusters). A future search would need redshift-separated pair members
and a background model for the clustered galaxy field, not more pairs of
the same kind.
"""
out=f"skydex/muse_filaments/{ID}"; os.makedirs(out,exist_ok=True)
open(f"{out}/{ID}.md","w").write(md)
for n in ["profile_excess","controls_S"]:
    shutil.copy(W+f"/figs/{n}.webp",out+f"/{n}.webp")
open("work/muse_filaments/results/entry_id.txt","w").write(ID+"\n")
print("wrote",len(md),"short",len(short))
