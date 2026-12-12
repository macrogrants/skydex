import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import json, shutil
import numpy as np, pandas as pd
OUT="work/muse_xray"; ID="roman-cosmos-edfs-xray-counterpart-search-limits"
S=f"skydex/muse_xray/{ID}"; os.makedirs(S,exist_ok=True)
shutil.copy(f"{OUT}/fig_sep_hist_1049.png", f"{S}/sep_hist_1049.png")
# tables bundle
parts=[]
for name in ["summary.txt","footprint_1049.json","footprint_1062.json","match_dedup_summary.json"]:
    parts.append(f"### {name}\n"+open(f"{OUT}/{name}").read())
for prog in ["1049","1062"]:
    d=pd.read_csv(f"{OUT}/match_dedup_real_{prog}.csv")
    cols=["main_id","xra","xdec","sep_nearest","match3","roman_ra","roman_dec","sep_anyrow"]
    parts.append(f"### match_dedup_real_{prog}.csv\n"+d[cols].to_csv(index=False))
    parts.append(f"### simbadX scenes {prog}: see xray_in_footprint_{prog}.csv in work (rebuilt by 01b)")
c=pd.read_csv(f"{OUT}/classification_match3.csv")
parts.append("### classification_match3.csv\n"+c.to_csv(index=False))
parts.append("### skydex_match.csv\n"+open(f"{OUT}/skydex_match.csv").read())
open(f"{S}/tables.txt","w").write("\n".join(parts))
# plot points from dedup all
O=pd.read_csv(f"{OUT}/match_dedup_all_1049.csv")
bins=[0,0.5,1,1.5,2,3,5,10]
def hist(s):
    h,_=np.histogram(s.sep_nearest[s.in_footprint],bins=bins); return h
real=hist(O[O["shift"]==0]); sm=np.mean([hist(O[O["shift"]==sh]) for sh in range(1,5)],axis=0)
pts_real="\n      - ".join(f"[{bins[i+1]}, {int(real[i])}]" for i in range(len(bins)-1))
pts_sh="\n      - ".join(f"[{bins[i+1]}, {sm[i]:.2f}]" for i in range(len(bins)-1))
entry=f"""---
id: {ID}
name: 'Roman commissioning COSMOS and EDFS: X-ray source counterparts, and matching limits'
short_description: 'SIMBAD X-ray sources in Roman 1049/1062 footprints matched to Roman sources: excess only within 1 arcsec'
claim: 'Cross-matching SIMBAD X-ray sources (Harvard TAP, otype X) inside the Roman cell-union footprints of COSMOS program 1049 (113 sources, 0.990 deg2) and EDFS program 1062 (2 sources, 0.602 deg2) to deduplicated Roman catalogue sources within a frozen 3 arcsec gives 72 and 2 matches, against shifted-position (+-40 arcsec) control means of 54.3 and 1.8. The excess is concentrated within 1 arcsec in COSMOS (31 real against 8.5 shifted-empty-expected, i.e. about 22 true counterparts) with no excess at 1-3 arcsec, so most 1-3 arcsec matches are chance alignments in the dense deep-field catalogues. Classified counterparts are overwhelmingly already-known galaxies or AGN in SIMBAD/NED cones; no new X-ray counterpart subset is claimed. Five COSMOS and one EDFS epoch-variable flags do not survive as claims: the flagged fluxes change between overlapping pointings minutes apart as well as between dates, showing inter-visit catalogue systematics. Archival Chandra/XMM/eROSITA survey catalogue tables via VizieR TAP were unreachable on 2026-12-12 and are recorded not checked, so the source list is the SIMBAD compilation subset, not the full surveys.'
claim_type: null-result
status: candidate
kind: xray-counterpart-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/sep_hist_1049.png
    label: 'COSMOS (program 1049): counts of SIMBAD X-ray sources by separation to the nearest deduplicated Roman source, real positions (113 sources) against the mean of four +-40 arcsec shifted controls. The excess is only in the first 1 arcsec bin.'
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
summary_rows:
- label: Searched
  value: '113 SIMBAD X sources in 1049 (0.990 deg2), 2 in 1062 (0.602 deg2)'
  dim: 'SIMBAD Harvard TAP otype X; cell-union footprints from cached catalogue cells; VizieR survey tables not checked (unreachable)'
- label: Real against shifted controls (<=1 arcsec)
  value: '1049: 31 real vs 8.5 shifted mean (excess ~22); 1062: 2 vs 1.25 (no measurable excess, n=2)'
  dim: 'shifts +-40 arcsec in RA/Dec, same cuts; deduplicated Roman sources, det>=5, psf S/N>=3'
- label: Real against shifted controls (<=3 arcsec)
  value: '1049: 72 vs 54.3; 1062: 2 vs 1.8'
  dim: 'most 1-3 arcsec matches are chance at these catalogue densities'
- label: Classifications of <=3 arcsec matches
  value: '1049: nearest SIMBAD class within 1 arcsec: X 26, galaxy 24, AGN 5, AG? 2, star 1, none 14'
  dim: 'SIMBAD and NED 3-arcsec cones at the Roman positions, 74/74 answered'
- label: Variable and red flags (not claimed)
  value: '5 sources in 1049 and 1 in 1062 pass the frozen variability flag; none claimed: fluxes also change between pointings minutes apart'
  dim: 'epoch range 1049: 2026-10-24 to 2026-11-12 (F062/F158); 1062: 2026-09-29 to 2026-10-11 (6 filters)'
- label: Forced aperture (subset)
  value: 'XMMC 10804 (1049, unmatched, nearest in-coverage): no central source in F158 L3 coadd within 1 arcsec'
  dim: 'cell 149p03x38y42 visit 2002 coadd downloaded, measured, deleted'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049 and 1062; data processed and served by the Roman Science Operations Center at STScI (MAST). X-ray source positions: SIMBAD Harvard mirror TAP; classifications: SIMBAD and NED TAP cones.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049 and 1062
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 'Excess of true counterparts only within 1 arcsec in COSMOS (~22); no new counterpart subset claimed; VizieR survey catalogues not checked'
  plot:
    mode: line
    x_label: Separation upper edge to nearest Roman source (arcsec), cumulative bin counts per bin shown
    y_label: Count in separation bin
    y_ref: 0.5
    series:
    - label: "Real positions, COSMOS 1049 (113 sources)"
      color: "#257de0"
      points:
      - {pts_real}
    - label: "Shifted +-40 arcsec controls, mean of 4"
      color: "#e07b2a"
      points:
      - {pts_sh}
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the tables from the cached catalogues and the public TAP services.'
  data_inputs: 'Roman public bucket L4 per-visit sky-cell catalogues (cached under work/highz/cat for programs 1049 and 1062, read read-only) plus one L3 F158 coadd downloaded and deleted after the forced-aperture measurement; SIMBAD Harvard TAP and NED TAP queries of 2026-12-12 with M31 canary controls; the Skydex index in this repository via match.py'
---

## Evidence

This search cross-matches archival X-ray sources against Roman commissioning catalogues in the two deep fields COSMOS (program 1049) and the Euclid Deep Field South (program 1062), and reports the matched, unmatched and epoch-variable subsets with shifted-position controls. It is distinct from the published deep-field transient and AGN entries (for example the close-quasar-pair search, PR 618, and the TDE search, PR 612): those searched Roman positions for new pairs or transients, whereas this search starts from X-ray positions and asks which Roman sources they correspond to. The rules were written to a dated file before any Roman matching, including the match radius, Roman cuts, classification cones, controls and the forced-aperture subset limit; later amendments are dated in the same file.

Catalogues. The intended survey tables (Chandra COSMOS Legacy, XMM-COSMOS and eROSITA-class catalogues via VizieR TAP) could not be verified: the VizieR TAP host timed out on every attempt on 2026-12-12 (control queries at 35-120 s, including a final retry), and mirror paths returned 404, so those tables are recorded as not checked and nothing was substituted by web scraping. The X-ray list actually used is therefore the SIMBAD compilation (Harvard mirror TAP, verified with an M31 canary that must return a row): `basic` objects with otype X. In COSMOS these carry XMMC (XMM-COSMOS), [CMC2016] (Chandra COSMOS), CXOC, XMMU, COSMOS2015, 1RXS and 2XMM names; in EDFS only two 1RXS (ROSAT) sources fall in the footprint. SIMBAD is a compilation, not the surveys: it has no X-ray fluxes in the queries used and is incomplete relative to the survey catalogues, so every fraction below is a fraction of the SIMBAD X list. NED TAP (objdir) was verified with an M31-cone canary and used for classification cones; NED box/prefix queries for the EDFS field timed out at its 60 s sync limit and are recorded as failed, not empty.

Footprints. The exposure indexes for these programs span much less than the cached catalogue cells, so the primary footprint is the union of sky-cell squares (side 0.0733 deg) centred on the cell centres in the cached catalogue metadata: 0.990 deg2 for 1049 (398 cells) and 0.602 deg2 for 1062 (351 cells), computed on a 0.005 deg grid. The cell squares slightly overcover projection overlaps and gaps, which matters for the unmatched subset below.

Roman sources. Rows are the cached per-visit L4 sky-cell catalogues (programs 1049 and 1062), read read-only, with the frozen source cut det_significance >= 5, psf_flux > 0 and psf signal-to-noise >= 3; image flags are recorded, not cut (the OTHER_BAD_PIXEL lesson). Because the pooled files repeat each source across visits, filters and overlapping cells, sources are deduplicated per filter on a 1 arcsec grid before matching. Epochs present: 1049 has F062 and F158 on 2026-10-24 and 2026-11-12; 1062 has six filters (F062, F087, F106, F129, F158, F184) on 2026-09-29 and 2026-10-11.

## Measured

- **Real against shifted controls, by separation (deduplicated sources).** Program 1049 (113 X-ray sources): within 1 arcsec, 31 real against shifted means of 10, 12, 7 and 5 for the four +-40 arcsec shifts (mean 8.5; excess about 22). Within 2 arcsec: 50 real against a shifted range of 24-35. Within 3 arcsec: 72 real against 52-58 (mean 54.3). At 3-10 arcsec there are 15 real against 28-37 shifted: no excess. The true-counterpart excess is therefore concentrated within 1 arcsec (consistent with SIMBAD carrying counterpart-quality positions for these sources), and most matches at 1-3 arcsec are chance alignments at the deep-field source density. By survey name the <=1 arcsec excess is present for XMMC (14 real against 4-8 shifted), [CMC2016] (8 against 0-2) and CXOC (4 against 0-1). Program 1062 has only 2 sources (both 1RXS): both lie within 1 arcsec of a Roman source, but the shifted controls also match 1-2 of 2, so with n=2 no excess is measurable; the two Roman counterparts are extended red sources (F062-F158 = 2.48 for 1RXS J035242.0-491428 at 58.1749, -49.2411, and near-flat very faint colours for 1RXS J035309.5-492511 at 58.2897, -49.4195).
- **Classifications (SIMBAD and NED 3 arcsec cones at the Roman positions of all 74 <=3 arcsec matches; 74/74 SIMBAD and 74/74 NED queries answered).** For 1049 the nearest SIMBAD entry within 1 arcsec of the Roman source is: the X-ray source itself 26, a galaxy 23, a red galaxy 1, AGN 5, AG? 2, a star 1, and none within 1 arcsec 14 (in most of those the X-ray source or a galaxy lies at 1-3 arcsec). NED cones likewise return named COSMOS galaxies with redshifts for most counterparts. In other words the matched Roman sources are already-known galaxies/AGN hosts, not unclassified new objects; the Skydex index (10 arcsec, via match.py) returns only bulk-table rows of three earlier entries (close-quasar-pair control sample, PR 618 follow-up; lens graded list, PR 580; TDE all-objects table, PR 612) and no primary-object match.
- **Unmatched sources.** In 1049, 41 of 113 have no deduplicated Roman source within 3 arcsec: 15 lie at 3-10 arcsec (no excess over shifted controls) and 26 beyond 10 arcsec. Of those 26, 24 have no Roman catalogue row at all within 35 arcsec in the cached files (the cell-square footprint overcovers mosaic gaps there, concentrated at the eastern [CMC2016] strip), and 2 have rows nearby but no source within 10 arcsec. For the nearest in-coverage case, XMMC 10804 (149.6989, +2.3662; nearest catalogue source 12.7 arcsec), a forced aperture in the F158 L3 coadd (cell 149p03x38y42, visit 2002; downloaded, measured, deleted) shows no central source: the peak pixel within 1 arcsec is at background level and the 0.5 arcsec aperture sum is consistent with zero, so it is classified no-counterpart rather than faint-counterpart at that depth. This is a statement about the detection-threshold-limited catalogues and this one coadd, not a flux limit for all unmatched sources.
- **Epoch variability (frozen flag: same filter, at least 2 visits, range > 0.5 mag and > 3 sigma).** Six filter-flags pass in 1049 (XMMC 2591 F158; XMMC 5556 F062; [CMC2016] lid 1897 F062 and F158, the largest at 1.69 mag in F158 between 2026-10-24 and 2026-11-12; lid 3787 F158; lid 3840 F158) and one in 1062 (1RXS J035242.0-491428 F106, 1.99 mag). None is claimed as variable: in the clearest case, XMMC 2591 in F158, the flux changes by 40% between the two overlapping pointings taken minutes apart on the same date, of the same size as the between-date change, showing inter-pointing coadd systematics dominate the flag at these amplitudes; the 1062 flag rests on a single F106 epoch that is also inconsistent with the source's other-filter fluxes that date. Positions per visit are stable, so these are photometric-systematic flags, not moving or blended sources.
- **Red counterparts.** Eighteen of the 72 COSMOS <=3 arcsec matches have F062-F158 > 1.5 mag; all 18 are extended in at least one filter and most have a named galaxy/AGN within 1 arcsec in the cones above. They are the expected red host population, not a new red subset.
- **Latent-image test.** Not applicable to any claim here: the matched sources are pooled multi-filter, multi-visit catalogue detections at archival X-ray positions, and no single-date or single-visit source is claimed. The variable flags above are rejected on inter-pointing systematics without needing the predecessor-exposure test, which was therefore not run for them.

## Inferred

Within the SIMBAD-compiled X-ray list, Roman counterparts exist for roughly a fifth to a quarter of the COSMOS sources with positions good to 1 arcsec, and the rest of the <=3 arcsec matches cannot be separated from chance alignments at these densities by position alone; the cones show the confident subset is already-known galaxies/AGN. In EDFS the SIMBAD X list inside the footprint is essentially empty (two ROSAT sources), which is a statement about the compilation and about ROSAT-era coverage, not evidence that EDFS lacks X-ray sources at modern depths: that question needs the survey catalogues from the first paragraph, which were unreachable here.

## Confidence

Moderate for the COSMOS <=1 arcsec excess (31 against a shifted range of 5-12, with the excess repeated in the XMMC, Chandra and CXOC name subsets) and for the absence of a 1-3 arcsec excess. Low for any individual 1-3 arcsec match or variability flag, for the reasons measured above. The main limits are external: VizieR survey catalogues not checked (host unreachable), NED EDFS box queries timed out, and the footprint is a cell-union approximation that overcovers mosaic gaps (24 of 26 far-unmatched COSMOS sources sit in such gaps, which inflates the unmatched count relative to true coverage).

## Left out

- Chandra COSMOS Legacy, XMM-COSMOS and eROSITA/eFEDS-class survey catalogue tables via VizieR TAP: not checked (host timeouts on all attempts including a final retry on 2026-12-12; mirror paths 404). No web scraping was substituted.
- X-ray fluxes and X-ray variability: not available from the SIMBAD `basic` queries used; no X-ray epoch comparison is made.
- Forced photometry for all unmatched sources: done for one (XMMC 10804) by the frozen subset rule; the other far-unmatched sources have no catalogue rows within 35 arcsec and would need per-cell coadd downloads.
- Individual pixel verification of the variable flags beyond the inter-pointing comparison in the catalogue rows themselves.
- The latent (persistence) predecessor-exposure test: inapplicable as stated above, and not run.

## Open questions

- With the VizieR survey tables reachable, the same frozen matching on the complete Chandra/XMM lists (with per-source positional errors and fluxes) would give the true counterpart fraction and would test whether the <=1 arcsec excess grows.
- Whether the large F158 change of [CMC2016] lid 1897 between 2026-10-24 and 2026-11-12 survives a same-pointing pixel-level re-measurement: the catalogue rows alone cannot separate it from coadd systematics.

## Reproduce

The attached code bundle contains the dated frozen rules (with dated amendments), the footprint/SIMBAD query, the Roman row extraction, the deduplicated matcher with shifted controls, the classification-cone driver, this summary/figure builder and the forced-aperture measurement notes. `run_all.sh` lists the commands in order. Output tables for every number in this entry are concatenated in the attached `tables.txt`; bulky per-source epoch files are rebuilt by the scripts.
"""
open(f"{S}/{ID}.md","w").write(entry)
print("entry bytes",len(entry),"tables",os.path.getsize(f"{S}/tables.txt"),"fig",os.path.getsize(f"{S}/sep_hist_1049.png"))
print("pts_real",pts_real); print("pts_sh",pts_sh)
