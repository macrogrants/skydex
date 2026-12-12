import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
ID="roman-lensed-quasar-image-search-limits"
S=f"skydex/muse_lensedqso/{ID}"; os.makedirs(S,exist_ok=True)
cc=pd.read_csv("work/muse_lensedqso/control_counts.csv")
# figure 1 controls
fig,ax=plt.subplots(figsize=(7,3.2))
progs=["1062","1084","1049"]; labels=["real","shift +60,+60","shift -60,-30","blue gal","colour shuffle (mean of 3)"]
x=np.arange(len(progs)); w=0.16
for i,lab in enumerate(labels):
    vals=[]
    for p in progs:
        g=cc[cc.prog.astype(str)==p]
        if lab=="real": v=g[g.control=="real"].n_systems.iloc[0]
        elif lab=="shift +60,+60": v=g[g.control=="shift_p60p60"].n_systems.iloc[0]
        elif lab=="shift -60,-30": v=g[g.control=="shift_m60m30"].n_systems.iloc[0]
        elif lab=="blue gal": v=g[g.control=="bluegal"].n_systems.iloc[0]
        else: v=g[g.control.str.startswith("colshuffle")].n_systems.mean()
        vals.append(v)
    ax.bar(x+(i-1.5)*w,vals,w,label=lab)
ax.set_xticks(x); ax.set_xticklabels([f"prog {p}" for p in progs]); ax.set_ylabel("systems passing frozen cuts")
ax.set_title("Lensed-quasar pair statistic: real vs controls (systems)"); ax.legend(fontsize=8,ncol=2); ax.set_ylim(0,8)
fig.tight_layout(); fig.savefig(f"{S}/controls.png",dpi=110); plt.close(fig)
# shrink pixel panels under 150KB
for name in ["system0","system1"]:
    im=Image.open(f"work/muse_lensedqso/pixel/{name}.png").convert("RGB")
    im.thumbnail((760,760))
    im.quantize(colors=128,method=Image.MEDIANCUT).save(f"{S}/{name}.png",optimize=True)  # under 150 KB per image
    print(name, im.size)
def read(f):
    try: return open(f).read()
    except Exception: return ""
tables=[]
for nm,f in [("sample_counts.csv","work/muse_lensedqso/sample_counts.csv"),("control_counts.csv","work/muse_lensedqso/control_counts.csv"),("passers_real.csv","work/muse_lensedqso/passers_real.csv"),("pixel_photometry.csv","work/muse_lensedqso/pixel/photometry.csv"),("injection_recovery_summary","work/muse_lensedqso/injection_recovery.csv"),("checks_log.txt","work/muse_lensedqso/checks_log.txt"),("checks_ned.csv","work/muse_lensedqso/checks_ned.csv"),("checks_simbad.csv","work/muse_lensedqso/checks_simbad.csv")]:
    t=read(f)
    if nm=="injection_recovery_summary":
        try:
            d=pd.read_csv(f); t=d.groupby("prog").recovered.agg(["sum","count","mean"]).to_string()
        except Exception as e: t=str(e)
    tables.append(f"### {nm}\n{t}\n")
open(f"{S}/tables.txt","w").write("\n".join(tables))

md=f'''---
id: {ID}
name: 'Roman commissioning deep fields: search for multiply-imaged quasar candidates, and its limits'
short_description: 'Paired blue point-source images around red galaxies in programs 1062, 1084, 1049: none verified'
claim: 'A frozen catalogue-level search for multiply-imaged quasars — two blue point sources at lens-plausible positions (radii 0.5 to 3.0 arcsec, at least 140 deg apart about the deflector, agreeing colours, flux ratio at most 10) around red extended galaxies — in the Roman commissioning deep fields (programs 1062, 1084, 1049; 7,414 lens galaxies; 101,108 blue point-source image candidates) returns 2 systems, both in program 1062, against 7 and 5 systems for two shifted-position controls in that field and 1 per colour-shuffle control. Both real passers fail pixel verification: their fainter image(s) are single-visit, sharp specks absent on the other dates, so no lensed-quasar candidate is claimed. The search is blind to images blended into the deflector in the catalogue (the known lens COSMOS5921+0638 is recovered as a lens galaxy but its images are not separate catalogue point sources), so the limit applies to catalogue-separable image pairs.'
claim_type: null-result
status: candidate
kind: lensed-quasar-candidate-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/controls.png
    label: 'Systems passing the frozen pair cuts, per field: real (2 in program 1062, 0 elsewhere) against shifted-position controls (7 and 5 in 1062), blue-galaxy controls (0) and colour-shuffle controls (1 per shuffle in 1062).'
  - src: findings/assets/{ID}/system0.png
    label: 'F068 Poster passer (rejected) in program 1062, cell 057m50x36y56, first-visit F062 (left) and F158 (centre): red plus = lens galaxy (58.820642, -49.108541), cyan plus 1 = persistent blue point source, magenta plus 2 = single-visit speck absent in this visit. Colour panel at right.'
  - src: findings/assets/{ID}/system1.png
    label: 'Second passer (rejected), cell 057m50x37y51: neither marked image is present in this first-visit pair of filters; each appears on only one of the three dates, and the two on different dates.'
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
- Roman WFI program 1062
- Roman WFI program 1084
- Roman WFI program 1049
summary_rows:
- label: Searched
  value: '7,414 red lens galaxies; 101,108 blue point-source candidates (1062/1084/1049)'
  dim: 'lens: F158 aper04 AB 17.0-21.0, red colour, r50>=0.22 arcsec; images: r50<=0.20 arcsec, F158 AB 19.0-26.0, blue'
- label: Frozen pair cuts
  value: 'real 2 systems vs shifted controls 12 (both shifts, 1062), 1 (1084), 0 (1049)'
  dim: 'radii 0.5-3.0 arcsec, angle>=140 deg, lens between images (perp<=0.40 arcsec), colour identity, flux ratio<=10'
- label: Pixel verification
  value: '0 of 2 passers verified; both rejected (single-visit sharp specks, absent other dates)'
  dim: 'L3 cutouts in F062+F158; system 1 images also on different single dates from each other'
- label: Catalogue-logic injection
  value: 'recovery 0.99 (746 of 750) for planted catalogue-level SIS doubles'
  dim: 'tests finder logic only, conditional on colours/radii/fluxes; not pixel detectability'
- label: Positive control (known lens)
  value: 'COSMOS5921+0638: lens galaxy recovered, images NOT catalogue point sources — missed'
  dim: 'finder is blind to catalogue-blended images; limit applies to separable pairs only'
- label: Idealised upper limit
  value: '<3 systems (95%, Poisson, 0 verified) among 7,414 lens galaxies for separable pairs'
  dim: '4e-4 per lens galaxy; optimistic — blended-image systems are outside this limit'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1062, 1084 and 1049; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard mirror TAP), NED TAP, Legacy Surveys DR8.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1062, 1084, 1049
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'No pixel-verified lensed-quasar candidate; 2 catalogue passers rejected at pixel level; separable-pair limit <3 systems (95%)'
  plot:
    mode: line
    x_label: Injected outer-image F158 AB magnitude
    y_label: Fraction recovered by catalogue finder (logic only)
    y_ref: 0.5
    series:
    - label: "Catalogue-level SIS injections (750 trials)"
      color: "#257de0"
      points:
      - [22.5, 1.00]
      - [23.5, 0.99]
      - [24.5, 0.99]
      - [25.25, 1.00]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the tables from the cached L3/L4 catalogues and the public bucket.'
  data_inputs: 'Roman public bucket L3 sky-cell coadds and L4 per-visit coadd catalogues (cached catalogue products under work/highz/cat and work/highz/master, read read-only; program 1049 master rebuilt by the bundled script); SIMBAD Harvard TAP, NED TAP and Legacy Surveys DR8 cone searches (2026-12-12, with canary controls); the Skydex index in this repository'
---

## Evidence

This search looks for multiple images of one quasar around a galaxy-scale deflector: two blue point sources at opposite, lens-plausible positions around a red extended galaxy. It is distinct from the published close-quasar-pair search (PR 618; two distinct quasars, no intervening galaxy required) and from the strong-lens arc search (PR 580; a tangential arc and counter-image at RA 263.570746, Dec +73.300260), neither of which is re-claimed here: systems within 10 arcsec of the PR 580 centre or within 5 arcsec of a PR 618 pair component are excluded, and the two passers below are far from both. The rules (samples, pair definition, controls, pixel criteria) were written to a dated file before any pair statistic was computed.

Catalogues are the per-visit L3 coadd source catalogues linked per sky cell (aper02/aper04 fluxes per filter, r50, ext), as built by the high-redshift search for programs 1062 and 1084 and rebuilt identically for 1049. Colours use aper02: F062-F158 in 1062/1049, F106-F158 in 1084 (F129-F158 fallback). Lens galaxies: F158 (aper04) AB 17.0-21.0, red (F062-F158>=1.5, F106-F158>=0.8, F129-F158>=0.4), r50_F158>=0.22 arcsec — 2,996 (1062), 599 (1084), 3,819 (1049). Image candidates: point-like (r50_F158<=0.20 arcsec, r50<=0.22 in the blue filter, ext<=0.5 where available), F158 aper02 S/N>=8 and blue S/N>=5, AB 19.0-26.0, blue (F062-F158<=1.0, F106-F158<=0.45, F129-F158<=0.30) — 44,784 / 45,736 / 10,588. A system passes if two images lie at radii 0.5-3.0 arcsec from the lens, at least 140 deg apart about it with the lens between them (perpendicular offset <=0.40 arcsec, projection fraction 0.15-0.85), image separation 0.8-5.5 arcsec, outer/inner radius ratio <=3.5, colours agreeing within max(0.35/0.25/0.20 mag by filter set, 2.5 sigma), F158 flux ratio <=10, and both images at least 0.8/0.5/0.4 mag bluer than the lens.

## Measured

- **Real against controls (systems passing all frozen cuts).** Program 1062: real 2, shifted-lens controls 7 (+60,+60 arcsec) and 5 (-60,-30), blue-galaxy control 0 (166 blue galaxies), colour shuffles 1,1,1. Program 1084: real 0, shifts 1 and 0, blue-galaxy 0 (1,318 galaxies), shuffles 0. Program 1049: real 0 in every control. There is no excess of real systems over chance alignments of blue point sources around galaxies; the shifted controls in 1062 produce more systems than the real positions.
- **Pixel verification of both passers (L3 sky-cell coadds, F062 and F158; downloads deleted after use).** System 0, lens at 58.820642, -49.108541 (cell 057m50x36y56, F062-F158=1.86, F158 aper04 AB 20.74): image 1 is a persistent point source (detected in all 3 visits in all filters, visible at the marked position in the first-visit panels); image 2 (1.87 arcsec opposite, AB 25.74) is detected on one date only (MJD 61324.7, 1 of 3 covering visits in every filter) and is absent in the first-visit pixels (aperture flux consistent with zero in both F062 and F158) — in its detection-visit F158 coadd it is a 1-2 pixel speck, not a PSF-like image. System 1, lens at 58.727086, -49.510542 (cell 057m50x37y51, colour 1.83, AB 20.95): image 1 appears only on MJD 61312.2 and image 2 only on MJD 61324.7 (each 1 covering visit, in all filters of that visit, absent otherwise); the two candidate images are not even present on a common date. Both systems therefore fail the frozen pixel criteria (both images point-like and present, colours consistent, no artefact explanation); single-visit sharp sources of this kind are the expected contaminants, consistent with the shifted-control yield. They are not claimed.
- **Positive control.** The known lens COSMOS5921+0638 (149.84071, +2.11063; lens z=0.551, source z~3.1-3.4 in NED/SIMBAD) is recovered in the lens-galaxy sample, but neither quasar image is a separate catalogue point source in the image pool (no pool source within 3 arcsec): the catalogue finder misses this known system because its images are blended with the deflector. This is a measured blind spot, not a recovery.
- **Catalogue-level injection.** Planting synthetic SIS doubles (catalogue rows only) around 250 real lens galaxies per field — radii 0.6-2.9 arcsec, opposite within 15 deg, outer-image F158 AB 22-25.5, colours drawn from the real image pool subject to the blue cuts, flux ratio from the radius ratio with 0.2 dex scatter — the finder recovers 746 of 750 (0.99 in every magnitude bin). This tests the finder logic conditional on catalogue detection with the stated colours and radii; it does not measure pixel detectability against galaxy light.
- **Known-object checks (2026-12-12).** SIMBAD (Harvard TAP) and NED TAP cones of 10 arcsec, each first validated on a must-return canary (COSMOS 0038+4133: 21 SIMBAD and 19 NED rows; the known-lens control position likewise returns its SIMBAD/NED lens and quasar-source entries): both passer lens centres return 0 SIMBAD rows; NED returns a generic WISEA source within 1 arcsec of system 0's lens and two WISEA neighbours ~8 arcsec from system 1's lens, with no quasar or lens classification and no redshift for either system. Legacy Surveys DR8 gives the lens galaxies as extended/Rgalaxy-exp objects with photo-z 0.565 and 0.475 (quality flags clean; no spectroscopy). The Skydex index (10 arcsec, index of 2026-12-12) returns no match at either lens centre or image position, while correctly returning the PR 580 entry at its own position as a control. The Legacy Surveys DR10/DR9 photo-z service failed its canary and is recorded as not checked. No catalogue quasar/lens identification exists at either system, and neither overlaps PR 580 (10 arcsec) or any PR 618 pair component (5 arcsec; nearest catalogued pair parent is degrees away).
- **Latent-image test.** The catalogue stage rests on L3 coadds of multiple visits, so the single-date latent (persistence) test does not apply to the search as a whole. The two rejected passers do rest on single-visit detections, but no claim rests on them; whether their single-visit specks are persistence latents, cosmic-ray residuals or transients was not tested at L2 predecessor-exposure level, because they are rejected either way on persistence and sharpness.

## Inferred

Chance alignments of blue point sources (mostly stars and faint galaxies, plus single-visit catalogue specks) at the pool densities involved produce a few fake doubles per thousand lens galaxies once colour identity is required, as the shifted controls show directly. A genuine multiply-imaged quasar whose images are separate catalogue point sources in both filters, blue, with the stated geometry would pass this finder with ~99% catalogue-logic efficiency; such systems are not present above the chance rate, and the two catalogue passers are not such systems. Images blended with the deflector (the COSMOS5921+0638 case) are outside this search by construction and remain the domain of pixel-residual methods.

## Confidence

Moderate for the stated scope. The real-versus-control comparison uses three independent controls (shifted positions, blue galaxies, colour shuffles) and they agree: no excess. The pixel rejections rest on direct inspection of the detection-visit and other-visit pixels in two filters. The main weakness is the catalogue blind spot for blended images, demonstrated on a known lens: this search cannot speak to close-in images that the source pipeline does not deblend as separate point sources, and its injection recovery is a logic test, not a pixel-level completeness measurement. As an idealised statement for catalogue-separable pairs only, 0 verified systems among 7,414 lens galaxies corresponds to fewer than 3 such systems at 95% Poisson confidence (about 4e-4 per lens galaxy), before any blended-system correction, for which no measurement is made here.

## Left out

- Images blended into the deflector in the catalogue photometry (including separations where the pipeline does not deblend, and the known COSMOS5921+0638 below ~0.75 arcsec): not searched at catalogue level; no pixel-residual survey was run.
- Radii outside 0.5-3.0 arcsec, image separations outside 0.8-5.5 arcsec, flux ratios above 10, and quads without a qualifying opposite pair.
- Colours outside the blue pool (reddened images with F062-F158>1.0, F106-F158>0.45), and images fainter than AB 26.0 or below the S/N cuts in F158 or the blue filter.
- The L2 predecessor-exposure latent test for the two rejected single-visit specks (no claim rests on them), and the Legacy Surveys DR10/DR9 photo-z service (canary failed, recorded not checked).
- Any lens model, Einstein radius or redshift for any system: none is claimed.

## Open questions

- A pixel-level residual search around the same lens sample (the method of the PR 580 arc search, restricted to point-like counter-images) would cover the blended regime where this catalogue search is blind, at the cost of the arc/ring ambiguities that search already documents.
- Whether single-visit blue specks near galaxies in these fields are predominantly latents, cosmic-ray residuals or genuine transients could be settled with the L2 predecessor-exposure test; it does not affect this search's conclusion.

## Reproduce

The attached code bundle contains the dated rules, the program-1049 catalogue builder (the 1062/1084 catalogues are the cached products of the same linking code, read read-only), sample construction, the frozen finder with all controls, the catalogue-level injection, the L3 pixel scripts (downloads are fetched per needed cell/filter/visit from the public bucket and deleted after use), the known-object check driver, and this entry's table/figure builder. `run_all.sh` lists the commands in order. Output tables for every number in this entry are concatenated in the attached `tables.txt`.
'''
# fix a stray token if present
md=md.replace("F068 Poster passer","First catalogue passer")
open(f"{S}/{ID}.md","w").write(md)
print("wrote",ID,len(md))
for f in [f"{S}/controls.png",f"{S}/system0.png",f"{S}/system1.png",f"{S}/tables.txt"]:
    print(f, os.path.getsize(f))
