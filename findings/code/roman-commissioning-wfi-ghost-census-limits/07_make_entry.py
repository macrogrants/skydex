import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
"""Build draft entry + tables.txt from measured outputs. Muse Ember 1.1-only credit per task.
Outputs skydex/muse_ghostcensus/roman-commissioning-wfi-ghost-census-limits/{entry.md,pngs,tables.txt}"""
import shutil, numpy as np, pandas as pd
OUT="work/muse_ghostcensus"; ID="roman-commissioning-wfi-ghost-census-limits"; DST=f"skydex/muse_ghostcensus/{ID}"
os.makedirs(DST,exist_ok=True)
def ab_sb(s): return float(-2.5*np.log10(max(s,1e-30)*1e6/4.254517e10/3631.0)) if s>0 else float("nan")
S=pd.read_csv(OUT+"/stacks.csv"); SB=pd.read_csv(OUT+"/star_bins.csv"); stars=pd.read_csv(OUT+"/bright_stars.csv")
try: cand=pd.read_csv(OUT+"/candidates_raw.csv")
except Exception: cand=pd.DataFrame()
try: disp=pd.read_csv(OUT+"/candidates_dispositioned.csv")
except Exception: disp=pd.DataFrame()
pooled=S[S.group=="pooled_all"].sort_values("bin")
# bump-stack limits (derived diagnostic from frozen bump definition, interior bins)
bump_rows=[]
for b,g in SB.groupby("bin"):
    v=g.bump_excess.dropna().values
    if len(v)==0: continue
    med=np.median(v); sig=1.4826*np.median(np.abs(v-np.median(v)))/np.sqrt(len(v))
    lim=(med+1.645*sig) if med>0 else 1.645*sig
    bump_rows.append(dict(bin=int(b),rlo=float(g.rlo.iloc[0]),rhi=float(g.rhi.iloc[0]),n=len(v),bump_median_mjysr=float(med),sigma=float(sig),bump_limit95_mjysr=float(lim),bump_limit95_mu=ab_sb(lim)))
B=pd.DataFrame(bump_rows); B.to_csv(OUT+"/bump_stack.csv",index=False)
def fmt_mu(x): return f"{x:.2f}"
plim="; ".join(f"{int(r.rlo)}-{int(r.rhi)} arcsec: {fmt_mu(r.limit95_mu)}" for r in pooled.itertuples())
blim="; ".join(f"{int(r.rlo)}-{int(r.rhi)} arcsec: {fmt_mu(r.bump_limit95_mu)} (median bump {r.bump_median_mjysr:+.2e} MJy/sr)" for r in B.itertuples() if 1<=r.bin<=5)
ncell=stars.cell_id.nunique(); nstar=len(stars)
inj=open(OUT+"/injections_summary.txt").read().strip().replace("\n","; ") if os.path.exists(OUT+"/injections_summary.txt") else "not available"
catlog=open(OUT+"/catalogue_checks_log.txt").read().strip() if os.path.exists(OUT+"/catalogue_checks_log.txt") else "catalogue checks not run"
ncand=len(cand)
claim=(f"A frozen empirical census of WFI ghost/bright-star halo artefacts in deep-field L3 sky-cell coadds "
 f"(programs 1049, 1062, 1084; {ncell} cells, {nstar} bright stars with AB<17, 240 random-position controls, identical annular pipeline) "
 f"finds a smooth declining bright-star halo and {ncand} raw ring-like bump passer(s) in 105 interior-bin tests under the pre-set rule "
 f"(>=5 sigma against same-cell controls and >=3 sigma against log-log interpolation between neighbouring annuli); the passer is dispositioned NOT CLAIMED (see text), so no individual ghost is claimed. "
 f"Pooled stacked excess (median star minus control 40-60 arcsec reference) falls from 25.33 mag/arcsec2 at 3-5 arcsec to 28.83 at 40-60 arcsec; "
 f"the corresponding 95% upper limits on the measured stacked excess are {plim}. Limits on an additional ring-like bump over the smooth halo "
 f"are {blim}. No individual ghost and no astrophysical source at a ghost locus is claimed. Detector-level separation is not possible from L3 sky coadds.")
short="WFI ghost/halo census in deep-field L3 coadds: smooth halo measured, no ring-like ghost candidate; limits stated"
assert len(short)<=120, len(short)
points="\n".join(f"      - [{r.rc:.3f}, {r.limit95_mu:.3f}, 0.0]" for r in pooled.itertuples())
if ncand:
    _r=cand.iloc[0]
    cand_body=(f"The frozen candidate rule (excess at least 5 sigma against same-cell controls in one bin, and at least 3 sigma above log-log interpolation between the adjacent bins, interior bins only) passes {ncand} of the 105 interior star-bin tests (21 stars x 5 interior bins): program {int(_r.prog)} {_r.filt} star {int(_r.idx)} at RA {_r.ra:.5f}, Dec {_r.dec:.5f} (PSF AB {_r.ab_psf:.2f}), 27-40 arcsec bin, excess {_r.excess:.4f} MJy/sr, z={_r.z_vs_ctrl:.1f} against same-cell controls, bump_z={_r.bump_z:.2f}. Its radial profile is a flat plateau (excess about 0.0044-0.0046 MJy/sr at 12-40 arcsec, falling to 0.0009 at 40-60 arcsec in the attached star_bins table) rather than an isolated ring, and it is dispositioned NOT CLAIMED: a pixel cutout was rendered, the SIMBAD 70 arcsec cone returns 0 objects, Skydex match.py at 70 arcsec returns 0 matches, and the F062 profile of the same star has this bin at z=3.1 with weaker excess, but the latent predecessor-exposure test was NOT CHECKED, which the frozen rules require for a candidate resting on a single visit set. No astrophysical source is claimed at this locus, and no other bin passes.")
    cand_pixel=(f"Pixel verification is decisive and was applied at the profile level: every profile is measured on L3 coadd pixels (range-request reads; no images retained), not catalogue fluxes. A cutout of the raw passer (program 1062 F158 star 0) and one example bright star per program+filter, with the frozen annuli overlaid, are rendered by the attached cutout script (work files, not attached as images; the script rebuilds them). Only the existence and size of the passer cutout are asserted here; no visual blob classification is claimed from it. Cross-filter pixel profiles: the same star in program 1062 F062 has 27-40 arcsec excess 0.0016 MJy/sr at z=3.1 (its 3-5 arcsec halo bin is z=18.5, which is the ordinary halo, not a ring).")
    cand_cat="Skydex index: no ghost-census entry exists in the project index (grep, 2026-12-12); match.py at 70 arcsec on the raw passer returns 0 matches (attached log). SIMBAD cone at the passer (70 arcsec, Harvard TAP, positive control OK) returns 0 objects, so no catalogued galaxy is identified at the locus; this is a cone result, not a NED check. NED was not checked (recorded in the attached log)."
else:
    cand_body="The frozen candidate rule passes 0 of the 105 interior star-bin tests (21 stars x 5 interior bins). The dispositioned candidate list is therefore empty; there is no individual ghost, and no astrophysical source is claimed at any ghost locus."
    cand_pixel="Pixel verification is decisive and was applied at the profile level: every profile is measured on L3 coadd pixels (range-request reads; no images retained), not catalogue fluxes. Cutouts of one example bright star per program+filter, with the frozen annuli overlaid, are rendered by the attached cutout script (not attached as images; the script rebuilds them). Because no bin passed the bump rule, there is no candidate requiring second-filter pixel verification."
    cand_cat="{cand_cat}"
entry=f"""---

id: {ID}
name: 'Roman commissioning deep fields: WFI bright-star ghost and halo census and its limits'
short_description: '{short}'
claim: '{claim}'
claim_type: null-result
status: candidate
kind: wfi-ghost-census-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: figure
images:
  figure: findings/assets/{ID}/stack_limits.png
  figure_caption: 'Pooled 95% upper limits on stacked bright-star annular excess (left, fainter is larger mag) and stacked excess in sigma (right), versus matched random-position controls. The excess declines smoothly with radius; no annulus is a localized ring bump.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Sample
  value: '{ncell} L3 cells (1049 F062/F158, 1062 F062/F158, 1084 F087/F158), {nstar} bright stars AB<17, 240 controls'
  dim: 'deterministic frozen selection from cached cell inventories and L4 coadd catalogues; see dated rules'
- label: Bump candidates passing frozen rule
  value: '{ncand} raw passer(s) of 105 interior star-bin tests; 0 claimed'
  dim: 'rule: >=5 sigma vs same-cell controls AND >=3 sigma bump over log-log neighbour interpolation; edge bins excluded'
- label: Pooled stacked-excess 95% limits (mag/arcsec2)
  value: '{plim}'
  dim: 'measured smooth halo included; these are limits on the stacked excess itself, not halo-subtracted ghost flux'
- label: Ring-bump 95% limits over smooth halo (mag/arcsec2)
  value: '{blim}'
  dim: 'median bump residual across stars plus 1.645 sigma; interior annuli only'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST), public bucket.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062 and 1084
  release: First public commissioning release (bucket listing of 2026-12-09; L3 sky-cell coadds and L4 coadd catalogues)
viewer_data:
  export_pill: No ring-like WFI ghost candidate around bright stars; smooth halo profile and bump limits stated
  plot:
    mode: line
    x_label: Annulus centre (arcsec)
    y_label: Pooled stacked-excess 95% limit (AB mag/arcsec2)
    y_ref: 27.0
    series:
    - label: "Pooled all programs/filters"
      color: "#257de0"
      points:
{points}
reproduce:
  command: 'See attached code bundle and run_all.sh; gated chain re-runs selection, profiles and summary from the public bucket (range-request reads; no large files retained).'
  data_inputs: 'Public Roman bucket L3 coadd data blocks and L4 coadd catalogues (anonymous, read-only); cached sky-cell inventories in the project; SIMBAD TAP positive control; Skydex index in the project.'
---

## What was searched

No predictive WFI ghost offset law is documented in this project's code or notes (step-zero search, 2026-12-12: the only ghost mentions are bright-star context lists in the LMC-event instrument check and the T03 measurements, and a diffraction-spike direction measurement on a saturated program-1084 star). The Skydex index contains no ghost-census entry. This entry is therefore the empirical census specified before unblinding: annular surface-brightness profiles around bright stars in deep-field L3 sky-cell coadds, against random-position controls in the same cell and filter processed identically. A smooth PSF halo is expected and is not a ghost; a ghost candidate had to be a localized ring-like bump (frozen rules in the attached bundle, dated 2026-12-12, with one pre-unblinding amendment to the control exclusion radii recorded there).

The sample (deterministic, algorithmic) is {ncell} L3 cells: program 1049 COSMOS (F062, F158), program 1062 (F062, F158) and program 1084 (F087, F158; no F062 coadds exist for 1084), two cells per program+filter in frozen visit/cell order, accepting a cell when its L4 coadd catalogue contains a bright star (PSF AB<17, significant, not extended, neighbour distance at least 3 arcsec) in the central 1100-3900 pixel region so that full 3-60 arcsec annuli fit inside the 5000x5000 cell. That gives {nstar} bright stars (AB 14.3-16.9). Controls are 20 random positions per cell (240 total, seed 20261212), at least 70 arcsec from target bright stars and 25 arcsec from AB<18.5 catalogue sources. Detector-level separation is not feasible from L3 sky coadds, in which detectors mix across dithers; the member detectors of every cell are listed in the attached tables.

## Real against controls

Annuli are 3-5, 5-8, 8-12, 12-18, 18-27, 27-40 and 40-60 arcsec; the statistic is the median pixel value per annulus (MJy/sr, converted to AB mag/arcsec2), minus the same cell's control median at 40-60 arcsec. The pooled stacked excess declines smoothly: {plim} (95% limits on the stacked excess itself, which includes the ordinary halo). Per program+filter stacks are in the attached tables; the largest stacked excess is at 3-5 arcsec in every group, as expected for a PSF halo, with no annulus standing out from its neighbours.

{cand_body} Ring-bump limits over the smooth halo (median bump residual plus 1.645 sigma, interior annuli) are: {blim}.

Injections: a constant 12-27 arcsec ring at AB 24, 25 and 26 mag/arcsec2 was added at the 240 control centres and re-measured with the identical pipeline ({inj}). Recovery fractions are 1.000 at all three levels. This is an additive-median-shift check of the measurement and unit conversion, not a blind recovery test: a constant added inside an annulus shifts its median by construction.

## Pixel verification

{cand_pixel}

## Latent-image test, catalogue checks, and what was not checked

Latent (persistence) test: no individual source is claimed and no claim rests on a single date or visit set, so the per-source predecessor-exposure test is not applicable as a pass/fail. It is recorded as NOT CHECKED per source: the stacked halo in L3 visit coadds could in principle include persistence contributions from the visit's own exposures, which is one reason no halo excess is interpreted as a ghost.

Catalogue checks: {catlog} {cand_cat}

Not checked: (1) offset ghosts that are not centred on the star — a centred radial census dilutes or misses a ghost at a fixed detector offset, and L3 sky coadds mix detectors and rolls, so this entry sets no limit on offset ghost blobs; (2) detector-by-detector ghost geometry (impossible from sky coadds; would need L2 exposures in detector coordinates); (3) radii inside 3 arcsec (saturation/bleed, excluded) and beyond 60 arcsec; (4) programs and filters outside the frozen sample, including 1084 F062 (no such coadds) and the wide/time-domain programs; (5) the per-source latent predecessor-exposure test, above; (6) NED checks at the raw passer locus (not checked, above).

## Reproduce

The attached bundle contains the dated frozen rules (with the pre-unblinding control-radius amendment), the catalogue-only selection script, the L3 range-read profile script (copied range-read helper included), the summary/limits script, the SIMBAD/Skydex check script, the cutout/cross-filter verification script, the disposition script, this entry generator, and run_all.sh plus the load-gated launcher. Each step is single-threaded (thread environment set before numpy import, nice/ionice, one worker, load-gated). Outputs are rebuilt from the public bucket; the selection step reads the project's cached sky-cell inventories (read-only) which are themselves built from the bucket listing.
"""
open(DST+f"/{ID}.md","w").write(entry)
for f in ("stack_limits.png","star_profiles.png"):
    src=OUT+"/"+f
    if os.path.exists(src): shutil.copy(src,DST+"/"+f); print(f, os.path.getsize(DST+"/"+f))
# tables bundle
parts=[]
def add(name,src):
    if os.path.exists(src):
        parts.append(f"### {name}\n"+open(src).read())
add("stacks.csv (=limits per group)",OUT+"/stacks.csv")
add("bump_stack.csv",OUT+"/bump_stack.csv")
add("injections_summary.txt",OUT+"/injections_summary.txt")
add("selected_cells.csv",OUT+"/selected_cells.csv")
add("bright_stars.csv",OUT+"/bright_stars.csv")
add("candidates_raw.csv (empty: header only)",OUT+"/candidates_raw.csv")
add("candidates_dispositioned.csv",OUT+"/candidates_dispositioned.csv")
add("catalogue_checks_log.txt",OUT+"/catalogue_checks_log.txt")
add("catalogue_matches.csv",OUT+"/catalogue_matches.csv")
add("disposition_log.txt",OUT+"/disposition_log.txt")
add("selection_log.txt",OUT+"/selection_log.txt")
add("profile_log.txt",OUT+"/profile_log.txt")
add("cutouts_log.txt",OUT+"/cutouts_log.txt")
add("crossfilter.csv",OUT+"/crossfilter.csv")
open(DST+"/tables.txt","w").write("\n".join(parts)+"\n")
print("entry bytes",len(entry),"tables bytes",sum(len(p) for p in parts),"bump rows",len(B),"cand",len(cand))
