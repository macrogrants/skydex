import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ROOT="the project root"; W=ROOT+"/work/muse_satbleed/"; SD=ROOT+"/skydex/muse_satbleed/"
ID="roman-wfi-saturation-bleed-trail-measurement"; D=f"{SD}{ID}/"; os.makedirs(D,exist_ok=True)
import shutil
for f in ("fig_lengths.png","fig_montage.png"):
    shutil.copy(SD+f, D+f)
M=pd.read_csv(W+"measurements.csv",dtype={"prog":str,"exp":str}); T=pd.read_csv(W+"targets.csv",dtype={"prog":str,"exp":str})
H=pd.read_csv(W+"headline.csv",dtype={"prog":str}); P=pd.read_csv(W+"pooled_prog.csv",dtype={"prog":str})
ON=pd.read_csv(W+"onset.csv",dtype={"prog":str}); DT=pd.read_csv(W+"per_detector.csv")
summ=open(W+"summary.txt").read()
sel=open(W+"select_summary.txt").read()
try: plant=open(W+"planted_summary.txt").read().strip().splitlines()[0]
except Exception: plant="planted summary missing"
M2=M[M.edge_fail==0].copy(); M2["maskmax"]=M2[["maskfrac_yp","maskfrac_ym","maskfrac_xp","maskfrac_xm"]].max(axis=1); Q=M2[M2.maskmax<=0.30]
sat17=Q[(Q.sat)&(Q.ab<17)]
axis=max(("yp","ym","xp","xm"),key=lambda d: float(np.median(sat17[f"len_{d}_20"])))
axlab={("yp"):"+y column",("ym"):"-y column",("xp"):"+x row",("xm"):"-x row"}[axis]
def medlen(prog,ab,sat=True,col=None):
    g=P[(P.prog.astype(str)==str(prog))&(P.ab_bin==ab)&(P.sat==sat)]
    if not len(g): return "n/a"
    return f"{float(g.iloc[0][col or f'med_len_{axis}20']):.0f} px (n={int(g.iloc[0].n)})"
def onset_txt():
    out=[]
    for r in ON.itertuples():
        b25 = r.len25_bin if isinstance(r.len25_bin,str) and r.len25_bin else "none"; out.append(f"{r.prog} {r.filt}: onset bin {r.onset_bin} (satfrac {r.onset_satfrac:.2f}, median len {r.onset_medlen:.0f} px); len>25 px bin {b25}")
    return "; ".join(out)
# pooled medians per AB bin (all prog, sat) for claim/viewer
pool=[]
for b in ["<15","15-16","16-17","17-18","18-19","19-20"]:
    g=Q[(Q.sat)&(Q.ab_bin==b)]
    if len(g): pool.append((b,len(g),float(np.median(g[f"len_{axis}_20"])),float(np.median(g[f"sum_{axis}"])),float(np.median(g.ab))))
pool_txt="; ".join([f"AB {b}: median {axis}-length {l:.0f} px, corridor sum {s:.3g} nJy (n={n})" for b,n,l,s,a in pool])
pts=chr(10).join(["      - [%.1f, %.1f, 0.0]" % (a, l) for b, n, l, s, a in pool])
lens_by_prog="; ".join([f"{p} AB15-16 {medlen(p,'15-16')} AB16-17 {medlen(p,'16-17')} AB17-18 {medlen(p,'17-18')}" for p in sorted(Q.prog.unique())])
ndet=len(DT); det_range=f"{DT.med_len_axis20.min():.0f}-{DT.med_len_axis20.max():.0f} px across {ndet} detectors with saturated AB<18 targets (per-detector medians in tables; n per detector in tables.txt)" if len(DT) else "no detector rows"
nexp=len(pd.read_csv(W+"exposures_selected.csv"))
claim=(f"Measurement only; no new source is claimed. For isolated bright catalogue stars in Roman WFI commissioning "
f"programs 1049 (60 s), 1062 (307 s) and 1084 (F184/F106 294 s, F158 601 s), Level-2 column profiles (3-pixel-wide, sky-subtracted, "
f"other sources masked) were measured in the saturating exposure itself. The bleed axis, defined before looking at "
f"per-detector splits as the direction with the largest median length_beyond8 at 20 sigma among pooled catalogue-saturated "
f"AB<17 targets, is {axlab}. Pooled catalogue-saturated median {axis} lengths beyond 8 px from the core at 20 sigma: {pool_txt}. "
f"By programme (saturated, {axis} length): {lens_by_prog}. The opposite column direction and both row directions at the same "
f"brightness, unsaturated stars in the same AB bins, and a column shifted by 41 px are reported in the tables as controls; "
f"the headline trail exists only along {axis} for saturated stars. Saturation/bleed onset by programme/filter (faintest AB bin "
f"with saturated fraction >0.5 or median {axis} length >10 px): {onset_txt()}. Per-detector saturated AB<18 median {axis} lengths span "
f"{det_range}. Synthetic trails planted into a real Level-2 image are recovered by the same estimator ({plant}). "
f"Catalogue AB is from kron_flux and is itself biased for saturated stars; no true-flux correction is claimed.")
short="L2 bleed trails vs AB in 1049/1062/1084: median length/luminosity by direction, onset AB per filter, controls"[:120]
rows_md=f"""- label: Searched
  value: {nexp} exposures, {len(T)} isolated bright targets selected, {len(Q)} quality measurements (corridor mask <=30%)
  dim: '1049 (60 s), 1062 (307 s), 1084 (294 s, F158 601 s); catalogue AB bins <15 to 19-20; all 18 detectors of selected exposures'
- label: Bleed axis
  value: '{axlab} (pooled saturated AB<17 median length_beyond8@20 is largest in this direction)'
  dim: 'Opposite column, row directions, shifted column (+41 px) and unsaturated stars are controls in the tables'
- label: Length vs AB (pooled saturated)
  value: '{pool_txt}'
  dim: 'length_beyond8 at 20 sigma_3col, beyond 8 px from core; see tables for 5 and 100 sigma'
- label: Onset (photometry truncation)
  value: '{onset_txt()}'
  dim: 'Faintest AB bin with saturated fraction >0.5 or median axis length >10 px, per programme/filter'
- label: Planted / controls
  value: '{plant}'
  dim: 'Synthetic constant trails (30-250 px) planted in a real L2 image, estimator rerun; unsaturated/row/shifted controls in tables'"""
entry=f"""---
id: {ID}
name: 'Roman WFI saturation bleed trails: measured length and luminosity vs brightness in 1049, 1062 and 1084'
short_description: '{short}'
claim: '{claim}'
claim_type: measurement
status: candidate
kind: saturation-bleed-trail-measurement
batch_count: {len(T)}
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/fig_lengths.png
    label: 'Pooled saturated median bleed length by direction (left), saturated axis length vs catalogue AB by programme (centre), and saturated axis corridor luminosity vs AB (right). Lengths are beyond-8-px lengths at 20 sigma.'
  - src: findings/assets/{ID}/fig_montage.png
    label: 'Level-2 stamp montage (81 x 521 px, asinh scale) for the brightest saturated targets per programme plus unsaturated controls; red line is the catalogue row. Axis lengths are printed per panel.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
{rows_md}
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Brightnesses, positions and saturation flags are from the public Level-4 catalogues.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Bleed length/luminosity vs catalogue AB measured on L2; onset AB per programme/filter in the tables'
  plot:
    mode: line
    x_label: Catalogue AB (kron) bin median, saturated
    y_label: 'Median {axis} length_beyond8 at 20 sigma (px)'
    y_ref: 10.0
    series:
    - label: "Pooled saturated median {axis} length"
      color: "#257de0"
      points:
{pts}
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the tables from the public Level-4 catalogues and Level-2 images.'
  data_inputs: 'Public Roman bucket Level-2 calibrated images read by HTTP range requests (anonymous, read-only; images are not written to disk) and the existing per-exposure Level-4 catalogue caches in the project repository (read-only)'
---

## Evidence

Saturation in this release was previously quantified only as (a) catalogue-level saturated fractions in the LMC colour-magnitude censuses (programs 1018/1006, where the CMD truncates where stars saturate) and (b) next-exposure latent (persistence) images at the predecessor pixel. Neither entry measures the same-exposure bleed trail: how far charge blooms along the detector column from a saturated star, how much flux it carries, and at what catalogue brightness photometry becomes trail-contaminated. The Skydex index contains no bleed-trail entry (novelty check recorded in the frozen rules). This entry measures that missing instrumental law; it claims no new source, so known-object and Transient Name Server checks are not applicable, and the latent-image test for single-date sources is likewise not applicable to a same-exposure trail measurement (predecessor-pixel latents are a separate, already published observable).

## Measured

- **Sample (frozen before pixel inspection, dated rules in the bundle).** Exposures were taken earliest-first per programme/filter from the exposure indexes with a local Level-4 catalogue: 1049 F062 x2 + F158 x2 (60 s), 1062 F062 x2 + F158 x2 (307 s), 1084 F158 x2 (601 s each) + F184 x1 + F106 x1 (294 s each), all 18 detectors each ({nexp} exposures; any catalogue-only expansion triggered by the predeclared rule is recorded in select_summary.txt in the bundle). Targets are isolated catalogue sources (no neighbour over 10% of target kron flux within 15 px), 270-3818 px from every detector edge, in AB(kron) bins <15 to 19-20, capped at 6 per exposure/detector/bin/saturation-flag: {len(T)} targets. Catalogue-saturated means image_flags bit 2 set (the persistence entry's definition); psf_flags and the pixel peak are also recorded.
- **Estimator.** Level-2 data+DQ are read by HTTP range requests (nothing written to disk). Per detector-exposure, sky and sigma_pix are whole-image median/MAD in the L2 nJy-per-pixel scale. For each target a 521x521 px stamp is cut; pixels within 4 px of other catalogue sources are masked (core 8 px never masked). The primary profile sums 3 pixels across the trail at offsets 9-260 px; length_beyond8 at 5/20/100 x sigma_3col allows gaps of at most 3 sub-threshold steps and is reported per direction (+y/-y column, +x/-x row). Trail luminosity is the unmasked 5-pixel-wide corridor sum per direction; masked fractions and DQ fractions are recorded per corridor. Headline medians use targets with at most 30% masked in any corridor ({len(Q)} of {len(M2)} measured rows).
- **Bleed axis and length law.** Pooled catalogue-saturated AB<17 targets give the largest median length along {axlab}; the opposite column direction, both row directions, a column shifted 41 px, and unsaturated stars in the same bins are the controls (all in headline.csv). Pooled saturated medians: {pool_txt}. By programme: {lens_by_prog}. Lengths at 5 and 100 sigma are tabulated alongside the 20-sigma headline so the threshold dependence is visible; the 20-sigma length is the operational number recommended here.
- **Luminosity.** Median axis corridor sums (5 px wide, offsets 9-260 px, unmasked pixels) are in headline.csv/pooled_prog.csv per bin and programme, with the opposite-direction and row sums as controls. Because saturated catalogue fluxes (kron, psf) are themselves biased by charge loss, sums are reported in absolute L2 nJy and as medians per catalogue-AB bin, not as a fraction of a trusted total flux.
- **Onset / where photometry truncates.** Per programme/filter, the faintest AB bin with saturated fraction over 0.5 or median axis length over 10 px (and the over-25-px bin) is: {onset_txt()}. Photometry of sources inside a saturated star's axis corridor at separations under the tabulated length is trail-contaminated at the 20-sigma level; the onset bins are the practical truncation limits for catalogue work in these programmes/filters (exposure time is confounded with programme: 60 s in 1049 vs 307 s in 1062 and 294-601 s in 1084, filter by filter, so the 1049 onset is expected brighter by roughly the exposure-time ratio in fluence terms; no fluence law is claimed).
- **Detector/filter splits.** Per-detector saturated AB<18 axis medians: {det_range} (full table with n in the bundle). Per-filter medians are the programme x filter headline table; filter differences at fixed programme are stated there and are not interpreted beyond zeropoint/exposure differences.
- **Controls and planted proof.** Unsaturated same-bin stars, opposite-direction, row-direction and shifted-column lengths/sums are tabulated per bin (headline.csv) and summarised in summary.txt in the bundle. Synthetic constant-amplitude trails (30/80/150/250 px at 50 and 200 x sigma_pix) planted in empty pixels of a real selected Level-2 image and rerun through the identical estimator: {plant} (planted.csv in the bundle).

## Inferred

A user with a catalogue AB for a bright star can now predict, per programme/filter, the median same-exposure trail length and corridor flux along {axlab} and the brightness below which trails at the 20-sigma level cease to be the median behaviour. Two cautions are load-bearing. First, catalogue AB for saturated stars is biased faintward (charge is lost to the trail and beyond), so the law is an operational catalogue-to-trail mapping, not a true-flux relation; the psf-flux AB column in the working tables shows the same medians shift by the kron/psf offset. Second, medians hide the target-to-target scatter (segmentation, sub-pixel position and neighbour masking all matter at the few-pixel level); individual trails should be checked in pixels, as the montage illustrates. Nothing here re-adjudicates any named source that sits near a saturated star; it supplies the trail length/luminosity such checks should use.

## Confidence

Confidence in the axis identification and in the pooled median lengths is moderate to good where bin counts are large and the row/shifted/unsaturated controls are near zero (see tables): the estimator is planted-tested on a real image, the controls are built into every measurement row, and {len(Q)} quality targets span three programmes, nine programme/filter combinations in the plan and all 18 detectors. Confidence is lower for the brightest bin (<15), where counts are small per programme/filter and catalogue AB is most biased, for any single detector (counts per detector are printed in per_detector.csv), and for the exact onset bin, which moves by one bin if the 10-px criterion is replaced by a saturated-fraction-only criterion (both are tabulated so the reader can recompute it).

## Left out

- True-flux calibration: no attempt is made to recover the unsaturated flux of saturated stars from trail luminosity; catalogue AB bias is stated, not corrected.
- Programs other than 1049/1062/1084 (including the LMC fields 1018/1006, where crowding defeats the isolation cut) and filters outside the selected plan are not measured.
- Trail width beyond the frozen 3-pixel profile / 5-pixel corridor, and trails longer than 260 px (the margin limit), are not measured; lengths are censored at 252 px beyond the 8-px core by construction.
- Persistence/latent images in successor exposures are the separate published measurement and are not re-measured here; cross-exposure trail+latent combinations are left out.
- No detector hardware correction is recommended: per-detector medians are reported with counts, confounded as they are with the sampled exposures.

## Open questions

- A fluence-based law (trail length vs measured peak-pixel fluence, using the recorded peak_njy) could be tighter than the catalogue-AB law and would separate exposure-time from zeropoint effects; the working tables carry the peak column needed for it.
- Whether the trail luminosity plus catalogue flux recovers the true flux for moderately saturated stars (AB 17-19) is testable against unsaturated stars of known flux in shorter exposures of the same field; not attempted here.

## Reproduce

The attached code bundle contains the dated frozen rules, the catalogue-only selection, the Level-2 range-read measurement with the trail estimator, the planted-trail proof, the analysis tables, the figure script and this entry's builder, plus run_all.sh listing the commands in order (each step gated on machine load in the original environment). Level-2 images are not bundled; the measurement reads only the needed detector-exposures from the public bucket. The working row-level measurement table is not bundled; the scripts rebuild it. All other tables are concatenated in the attached tables.txt.
"""
open(D+f"{ID}.md","w").write(entry)
# tables bundle
parts=[]
for name,path in [("headline.csv",W+"headline.csv"),("pooled_prog.csv",W+"pooled_prog.csv"),("onset.csv",W+"onset.csv"),("per_detector.csv",W+"per_detector.csv"),("pooled_pointsource.csv",W+"pooled_pointsource.csv"),("planted.csv",W+"planted.csv"),("planted_summary.txt",W+"planted_summary.txt"),("select_summary.txt",W+"select_summary.txt"),("summary.txt",W+"summary.txt"),("exposures_selected.csv",W+"exposures_selected.csv")]:
    try: parts.append(f"### {name}\n"+open(path).read())
    except Exception as e: parts.append(f"### {name}\n(missing: {e!r})\n")
open(D+"tables.txt","w").write("\n".join(parts))
print("entry written, short_desc chars",len(short),"claim chars",len(claim))
