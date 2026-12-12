import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Generate the Skydex draft entry from measured outputs (no hand-typed counts).
import numpy as np, pandas as pd, glob
W="work/muse_lmcbe"; S="skydex/muse_lmcbe/roman-commissioning-lmc-be-colour-search-limits"
os.makedirs(S,exist_ok=True)
def rd(name):
    try: return pd.read_csv(f"{W}/{name}")
    except Exception: return pd.DataFrame()
C=rd("control_counts.csv"); R=rd("recovery_counts.csv"); P=rd("passers.csv"); PX=rd("pixel_checks.csv"); KN=rd("known_checks.csv")
def cnt(k):
    r=C[C.control==k]; return float(r.n.iloc[0]) if len(r) else np.nan
real=cnt("real"); shm=cnt("shuffle_mean"); shs=cnt("shuffle_sd"); mir=cnt("blue_mirror_ir")
sr="+0.30"; sb="-0.30"
try: npar=int(len(pd.read_parquet(f"{W}/parent_all.parquet")))
except Exception: npar=-1
rec_txt="; ".join(f"{r.otype} {int(r.n_pass_box)}/{int(r.n_with_colours)}" for r in R.itertuples()) if len(R) else "n/a"
pix_txt=f"{int(PX.pixel_pass.sum())}/{len(PX)}" if len(PX) else "0/0"
# disposition counts
disp=""
try:
    import collections
    kk=KN.copy()
    px=PX.set_index(["ra","dec"])["pixel_pass"].to_dict() if len(PX) else {}
    def cls(r):
        if not px.get((r.ra,r.dec), False):
            return "artefact (pixel fail)"
        t=str(r.simbad_otypes)
        if "Be" in t or "Em*" in t: return "known Be/emission (pixel pass)"
        if any(x in t for x in ("PN","HII","WR")): return "other emission (pixel pass)"
        if int(r.simbad_n)>0: return "other catalogued (pixel pass)"
        return "unmatched pixel-pass (red star or blend; not promoted)"
    cc=collections.Counter(kk.apply(cls,axis=1))
    disp=(f"{cc.get('artefact (pixel fail)',0)} of {len(kk)} pixel-checked passers fail pixel verification (artefact/blend/mismatch); "
          f"{cc.get('unmatched pixel-pass (red star or blend; not promoted)',0)} pass pixels with no SIMBAD counterpart within 2 arcsec and are not promoted as Be candidates; "
          f"catalogue-matched passers in the checked subset: " + (", ".join(f"{k} {v}" for k,v in cc.items() if "pixel fail" not in k and "unmatched" not in k) or "none") if len(kk) else "")
except Exception as ex: disp=f"(disposition failed: {ex})"
claim=(f"A catalogue-colour search for Be / emission-line star candidates in the Roman LMC field "
 f"(program 1018 footprint; colours from the overlapping program-1006 pointing on 2026-11-09) "
 f"finds {int(real)} frozen-box passers from {npar:,} parent sources, against shifted-box, blue-mirror and "
 f"colour-shuffled controls (shuffle {shm:.0f}±{shs:.0f}; blue mirror {int(mir)}; shifted +0.30 mag {int(cnt('shift_red_+0.30'))}, -0.30 mag {int(cnt('shift_blue_-0.30'))}). "
 f"Known-object recovery through the same box: {rec_txt} (SIMBAD Be*/Em*, in-footprint matched sources with colours). "
 f"Pixel verification: {pix_txt} pass in L2 cutouts. Disposition of passers by catalogue checks: {disp}. "
 f"Program 1018 itself is F146-only, so no colour exists within 1018; Roman WFI has no narrowband filter and a typical Be H-alpha equivalent width changes the broad F062 magnitude by under 0.02 mag (step-zero audit in the attached rules), so no emission-line identification is made from these bands. The frozen box is a hot-star infrared-excess proxy (blue F062-F158 with F158-F184 and F158-F213 above the stellar locus); reddened hot stars, blends, other emission objects and catalogue mismatches are degenerate in this box, as stated in the attached rules.")
md=f"""---
id: roman-commissioning-lmc-be-colour-search-limits
name: "Roman LMC field 1018: Be-star colour search with program-1006 colours, and its limits"
short_description: "LMC 1018 Be colour search: no H-alpha proxy exists; red-excess box tested against known Be stars and controls"
claim: "{claim}"
claim_type: null-result
status: candidate
kind: lmc-be-colour-search-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-lmc-be-colour-search-limits/funnel_controls.webp
    label: "Attached figure funnel_controls.webp"
  - src: findings/assets/roman-commissioning-lmc-be-colour-search-limits/colour_colour.webp
    label: "Attached figure colour_colour.webp"
  - src: findings/assets/roman-commissioning-lmc-be-colour-search-limits/pixel_montage.webp
    label: "Attached figure pixel_montage.webp (L2 F158 cutouts for the 12 highest-significance passers; red cross = catalogue position)"
  crosshair: false
  fov_arcsec: 6.1
  survey: auto
  figure: findings/assets/roman-commissioning-lmc-be-colour-search-limits/funnel_controls.webp
  figure_caption: "Frozen-box counts: real passers against shifted-box, blue-mirror and shuffled controls (log scale)"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
- Roman WFI program 1006
summary_rows:
- label: Searched (parent sources)
  value: "{npar:,}"
  dim: "Point-like sources detected in all eight filters in one 1006 pointing inside the 1018 footprint"
- label: Frozen-box passers (real / shuffle / mirror)
  value: "{int(real)} / {shm:.0f}+-{shs:.0f} / {int(mir)}"
  dim: "Hot-star IR-excess proxy; see attached rules for the dated frozen thresholds"
- label: Known Be*/Em* recovery
  value: "{rec_txt}"
  dim: "SIMBAD cone controls (NGC 6543 must-return passed); same box, in-footprint matched sources"
- label: Pixel verification
  value: "{pix_txt}"
  dim: "L2 cal cutouts in five filters; adapted latent check in the attached tables"
- label: Known-object checks
  value: "see tables"
  dim: "SIMBAD cones with +60 arcsec shifted control, Skydex index; failures recorded as not checked"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1018 (F146 time series) and 1006 (eight-filter LMC mosaic); data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard TAP)."
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006
  release: First public commissioning release
notes: |
  Attached: dated frozen rules including the step-zero filter audit, control and recovery tables, passer disposition and pixel table (tables_bundle.txt), scripts, and figures. Program 1018 is F146-only (865 exposures, 2026-11-17 and 2026-11-29/30); colours come from program 1006 pointing visit 01001001 idx 047 (2026-11-09), inside the 1018 footprint, because 1018 alone has no colour. This is not a grism search: the program-1028 LMC grism geometry failed its frozen validation on all 18 detectors (PR 759) and no grism result is used here.
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the sample, controls, recovery, pixel verification and tables from the public bucket L4 catalogues."
  data_inputs: "Program 1006 eight-filter L4 catalogues (pointing visit 01001001 idx 047) restricted to the 1018 footprint, program 1018 F146 for pixel cutouts, SIMBAD Harvard TAP cones (2026-12-12)"
---
"""
body=f"""# Roman LMC field (1018): Be / emission-line colour search and its limits

## What was searched
{claim}

## Step-zero finding (why the scope is a proxy, not an emission search)
Program 1018 has 865 exposures, all in F146, and no other filter in the L4 catalogues, so 1018 by itself provides no colour at all. The eight-filter program-1006 mosaic covers the same field; the search uses the single 1006 pointing nearest the 1018 centre (visit 01001001, idx 047; 2026-11-09), restricted to sources inside the 1018 footprint (convex hull of the 1018 date-B search stars). Roman WFI has no narrowband filter. H-alpha falls in broad F062 (480-730 nm): a typical Be H-alpha equivalent width of 20 Angstrom changes F062 by 0.009 mag, and even 100 Angstrom changes it by 0.043 mag (attached step-zero audit), below the stellar-locus scatter. No broad-band colour in this release is a usable H-alpha proxy, and no emission-line identification is claimed. The frozen box instead selects blue (hot) sources with infrared excess at F184/F213 relative to the locus - the continuum signature of a Be decretion disk - accepting the stated degeneracies.

## Frozen selection and controls
Thresholds were frozen in a dated rules file (attached) after the step-zero audit, the stellar-locus calibration and the SIMBAD control colours were recorded, and before any survivor was counted. Controls run with the same cuts: colour boxes shifted by +/-0.15 and +/-0.30 mag in both infrared colours, a blue (sign-reversed) mirror box, and 20 magnitude-matched shuffles of the F184/F213 fluxes within detector and magnitude bin. The stellar-locus contamination rate is the fraction of the blue parent sample beyond the infrared thresholds.

## Known-object recovery
{rec_txt}. SIMBAD Harvard TAP cones (NGC 6543 must-return control passed in the same session, 2026-12-12); in-footprint Be*/Em* sources matched within 1 arcsec to the catalogue sample are the denominator.

## Pixel verification and disposition
Pixel verification in L2 cutouts (F062, F146, F158, F184, F213): {pix_txt} pass. Disposition of passers from the catalogue checks: {disp}. Per-source rows, pixel measurements and shifted-position control counts are in the attached tables. The latent (persistence) check is adapted to these products and stated per source in the tables: passers are detected in the earliest filter exposure on their detector, so a later-exposure latent origin is excluded for those detections; the full same-detector predecessor test on the preceding mosaic exposure was not run and is recorded as not checked.

## Boundaries
Distinct from the failed program-1028 grism search (geometry validation failed on all 18 detectors; no grism data used here), from the PFAC grism emission-line candidates (spectroscopic, different field), and from cool red-star searches: this box requires blue optical colours. A passer is a candidate, not a confirmed Be star; with broad bands alone, reddened hot stars, hot+cool blends, Herbig/sgB[e]/WR objects, dusty evolved stars, galaxies and mismatches remain degenerate.

## Reproduce
The attached code bundle contains the step-zero filter audit, SIMBAD control-colour script, sample builder (program-1006 pointing restricted to the 1018 footprint), stellar-locus calibration, the frozen-box selection with shifted/mirror/shuffle controls, known-object recovery, L2 pixel verification, figures, entry generator and tables bundle. run_all.sh lists the commands in order; every number in the entry is in the attached tables bundle.
"""
open(f"{S}/roman-commissioning-lmc-be-colour-search-limits.md","w").write(md+body)
print("entry written; short_description chars:", len("LMC 1018 Be colour search: no H-alpha proxy exists; red-excess box tested against known Be stars and controls"))
