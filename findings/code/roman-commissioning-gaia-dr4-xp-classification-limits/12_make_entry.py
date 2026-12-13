import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import pandas as pd, numpy as np, pathlib
OUT=pathlib.Path("work/muse_gaia4xp"); SKY=pathlib.Path("skydex/muse_gaia4xp/roman-commissioning-gaia-dr4-xp-classification-limits")
U=pd.read_parquet(OUT/"classified_unique_dedupe.parquet")
P=pd.read_csv(OUT/"pixel_verdicts_wdsub.csv",dtype={"prog":str})
PS=pd.read_csv(OUT/"pixel_set_gaia4xp.csv",dtype={"prog":str})
J=PS.copy(); J["pixel_pass"]=P.pixel_pass.values; J["pointlike_f158"]=P.pointlike_f158.values if "pointlike_f158" in P else np.nan
strong=U[U.hr_wd_candidate&(U.MG_plx>=10)&(U.gaia_bp_rp<=1.0)&(~U.overlap_any_prior)]
sub_pass=J[(J.pixel_group=="subdwarf_top15_plxsn")&(J.pixel_pass==True)]
f158_pass_1084=int(J[(J.prog=="1084")].pointlike_f158.sum())
strong_lines="; ".join([f"RA {r.ra:.5f} Dec {r.dec:+.5f} (prog {r.prog}, G={r.gaia_phot_g_mean_mag:.2f}, BP-RP={r.gaia_bp_rp:.2f}, MG={r.MG_plx:.1f}, plx/sn={r.plxsn:.1f}, Teff={r.xp_teff:.0f}K logg={r.xp_logg:.2f}, frozen {r.xp_class})" for r in strong.itertuples()])
eid="roman-commissioning-gaia-dr4-xp-classification-limits"
md=f"""---
id: {eid}
name: 'Roman deep fields: Gaia DR4 XP classification of bright point sources in programs 1049, 1062 and 1084, and its limits'
short_description: 'DR4 XP classifies bright Roman stars to G<20; frozen WD rule finds none (logg ceiling)'
claim: 'A dated frozen rule (2026-12-13, before Gaia field classification) defined a bright point-like Roman sample (ext_F158<0.2, S/N>=20, F158 15-22, neighbour>=2 arcsec; parent rows 14,184/6,063/25,748 in 1049/1062/1084, 30,953 unique sources after 1-arcsec dedupe) and matched it to Gaia DR4 with proper-motion propagation to the Roman epoch (<2 arcsec; real rows 4,889/2,598/9,476 vs shifted controls 62/67, 32/14, 141/128). DR4 AP-XP (GSP-Phot) parameters are present for essentially 100% of matched sources with G<20 and ~0.5% at G 20-21 (sharp cutoff, so XP classification is magnitude-limited to G<20 in all three fields). Frozen XP classes (unique): dwarf-like 750/472/1,597, subdwarf-like 222/192/538, giant-like 32/19/63, WD-like 0/0/0, unclassified otherwise (mostly no Gaia match or G>=20). The zero WD-like count is a method failure, not evidence of absence: logg_gspphot maximum in the matched sample is 5.43, so the frozen WD clauses (logg>=7, or MG>=7 with logg>=6) can never fire, and genuine HR-diagram WD-region sources (parallax>=3 sigma, MG>=10, BP-RP<=1) are labelled giant-like/unclassified by the frozen rule. Supplementary HR diagnostics (not the frozen class) find 13 such sources, of which 4 survive dedupe against wdseq/metalpoorstars/bluecompact/pm-candidate lists: {strong_lines}. Pixel checks (49-object set) pass for 13/16 in 1049 and 9/15 in 1062 by the frozen multi-filter growth test; in 1084 the edge-cell catalogues contain F158 rows only (meta-verified), so F087/F184 pixel checks are NOT CHECKED there and F158 pointlike verdicts stand alone ({f158_pass_1084}/18 F158-pointlike in the 1084 pixel set). All classified objects are known Gaia DR4 sources by construction; novelty here is the XP-based class assignment in the Roman fields for objects absent from the prior Roman stellar-locus lists, not new celestial objects. No metallicity or distance is claimed for any object.'
claim_type: null-result
status: candidate
kind: gaia-dr4-xp-classification-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{eid}/hr_diagram.png
    label: 'HR diagram (parallax tier P3 only): M_G versus BP-RP coloured by frozen XP class; red stars are the supplementary strong HR WD-region diagnostics (MG>=10, BP-RP<=1), most of which the frozen rule labels giant-like or unclassified.'
  - src: findings/assets/{eid}/apxp_coverage.png
    label: 'Fraction of matched unique sources with a DR4 AP-XP row versus G magnitude (labels are counts). Coverage is ~100% below G=20 and ~0 beyond, in all three fields.'
  - src: findings/assets/{eid}/pixel_examples.png
    label: 'Level-3 coadd stamps for the three 1084 strong HR diagnostics (panels are the filters rendered for those cells; F087/F184 catalogue rows do not exist in those edge cells, see Evidence).'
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
- label: TAP reachability (sequential, canary passed)
  value: 'gaiadr4.ap_xp/xp_summary/ap_class reachable; bright control (G=14.3) returns AP-XP (Teff 6130 K, logg 4.18) + XP-summary + class rows; no per-source XP spectrum table in DR4 TAP; datalink probe aborted (full spectra NOT CHECKED)'
  dim: 'ESA TAP_SCHEMA inventory 2026-12-13; OA/UCA neuron tables are SOM prototypes without source_id'
- label: Matching real vs shifted (rows, <2 arcsec, PM-propagated)
  value: '1049 real 4889 vs 62/67; 1062 real 2598 vs 32/14; 1084 real 9476 vs 141/128 (unique Gaia ids 2565/1775/5939)'
  dim: 'Shifted controls are +60 arcsec RA and -60 arcsec Dec; control class counts in attached tables (claimed-unusual in controls <=17 per field-shift)'
- label: Frozen XP classes (unique sources)
  value: 'WD-like 0; subdwarf-like 222/192/538; giant-like 32/19/63; dwarf-like 750/472/1597 (1049/1062/1084)'
  dim: 'WD zero is a GSP-Phot library failure (logg ceiling 5.43), stated per-object via supplementary HR flag; subdwarf-like is the frozen P3 MG 5.5-7 proxy and overlaps the ordinary dwarf locus boundary'
- label: Novel-class pixel-verified subset
  value: '{len(sub_pass)} subdwarf-like pixel passes (multi-filter) + 4 strong HR diagnostics surviving dedupe (F158 pixel pass for 3 of the 4; 1 borderline growth fail)'
  dim: 'All are known Gaia DR4 sources absent from wdseq/metalpoorstars/bluecompact/pm-candidate lists at <2 arcsec; Skydex 2-arcsec cones on the 785 non-overlap claimed-unusual census return 10 matches in 5 findings (flagged in tables, not re-claimed where matched)'
- label: Dedupe (read-only)
  value: 'Claimed-unusual unique 1066; overlap_any_prior 281 (wdseq 149, pm-candidates 133, metalpoor 4, bluecompact-point 3); non-overlap 785'
  dim: 'pm_all parent-catalogue overlap (455 of claimed) reported separately, not a claim; 1084 pm dedupe NOT CHECKED (no PFAC pm candidate list in work/pm)'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Gaia DR4 via ESA TAP (read-only).'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062 and 1084; Gaia DR4
  release: First public Roman commissioning release; Gaia DR4 TAP (queried 2026-12-13)
viewer_data:
  export_pill: 'DR4 XP classifies Roman bright stars only below G=20, and its WD failure mode is documented per-object; no new celestial object is claimed'
  plot:
    mode: line
    x_label: Gaia G bin centre
    y_label: Fraction with AP-XP row
    y_ref: 0.5
    series:
    - label: 'AP-XP coverage'
      color: '#257de0'
      points:
      - [19.75, 0.996, 0.0]
      - [20.25, 0.007, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order (TAP inventory, Roman sample, DR4 boxes/cone tiles, PM-propagated matching with shifted controls, AP-XP fetch, frozen classification, dedupe, pixel checks, figures/tables and this entry).'
  data_inputs: 'Read-only cached merged samples work/muse_bluecompact/sample_1049/1062/1084.parquet; Gaia DR4 sequential ESA TAP (boxes and cone tiles saved in work bundle); Level-3 coadd range reads via the project reader (stamps deleted after verdicts, three examples rendered in the attached figure); Skydex index via code/skydex/match.py.'
---

## Evidence

Rules were frozen in a dated file on 2026-12-13 before any Gaia field-box classification (Amendments A1 cone-tile retrieval after box timeouts, A2 string/int bugfix rerun, A3 supplementary HR flag, A4 pixel scope and pm-candidate definition are appended in the attached rules). TAP inventory (sequential, generic User-Agent): gaiadr4.gaia_source (with teff/logg/mh and DSC class probabilities), gaiadr4.ap_xp (GSP-Phot Teff/logg/[M/H]/absmag/radius within uncertainties), gaiadr4.xp_summary (BP/RP transit counts and chi-square), and gaiadr4.ap_class are present and queried rows return. The must-return control - a bright star inside the 1049 footprint (DR4 source 3836258810193119360, G=14.29 at 150.0613/+2.1526) - returns one ap_xp row, one xp_summary row and one ap_class row, so empty AP-XP results elsewhere are coverage, not query failure. There is no per-source XP mean-spectrum (BP/RP coefficient) table in DR4 TAP_SCHEMA, and the OA/UCA neuron tables hold SOM prototype spectra keyed by neuron, not by source; a single datalink probe for the control source was aborted by the server, so full XP spectra are recorded NOT CHECKED and no spectrum-level classification is claimed. AP-XP availability versus G is a cliff: essentially 100% of matched sources have an ap_xp row below G=20, ~0.5% in G 20-21, and none above - the stated magnitude limit of every XP-classified count in this entry, per field.

Matching propagates each Gaia source from its DR4 ref_epoch to the Roman F158 epoch of each candidate and requires <2 arcsec; shifted-position controls (+60 arcsec RA, -60 arcsec Dec) return 1-3% of the real match counts, so the matched sample is positional, not density-driven. Parent rows contain near-duplicates (45,995 rows to 30,953 unique sources at 1 arcsec), so headline class counts are unique-source counts; row counts are in the tables. Roman colour consistency (frozen) removes discrepant claimed-unusual objects - among XP-classified sources the discrepant fraction is field-dependent because 1049 has a single Roman colour - and objects failing it are retained in the tables, never claimed.

## Measured

- **Classes (unique):** dwarf-like 750 (1049) / 472 (1062) / 1,597 (1084); subdwarf-like 222/192/538 (951 of 952 are parallax-tier P3, i.e. the MG 5.5-7 clause, not the logg proxy); giant-like 32/19/63; WD-like 0/0/0. Shifted controls yield claimed-unusual counts of at most 17 per field-shift, versus 458/321/923 claimed-unusual rows real (pre-dedupe).
- **WD failure mode, per-object:** the four dedupe-surviving strong HR diagnostics are {strong_lines}. The MG=11.3, BP-RP=-0.01 source (1084, RA 262.60143) is frozen-labelled giant-like with logg_gspphot=1.08 - a GSP-Phot normal-star-library fit to a WD-region source. Two of the thirteen strong HR sources overall are the wdseq Gaia-supported COSMOS white dwarfs (150.02998/+2.53564, MG=12.6, and 150.20670/+2.37139, MG=11.4), both frozen-labelled giant-like here and flagged overlap_wdseq in the tables; they are recovery controls showing the frozen rule mislabels real WDs, and they are not re-claimed.
- **Pixels:** the 49-object Amendment-A4 set (4 strong HR diagnostics + 15 highest-parallax-S/N subdwarf-like per field) gives multi-filter pixel passes for 13/16 (1049) and 9/15 (1062). For 1084, the edge-cell Level-4 catalogues contain F158 rows only (verified against the cell meta table), so the F087/F184 pixel panels do not exist for those cells: F158 growth/centroid verdicts are reported per-object in the tables ({f158_pass_1084}/18 F158-pointlike; three F158 growth outliers at 3-12x stellar are flagged extended/blend suspects and excluded). Pixel stamps beyond the three rendered examples were deleted after verdicts were recorded.
- **Dedupe and Skydex:** claimed-unusual unique sources overlap prior lists at <2 arcsec as follows: wdseq 149, pm candidate lists 133, metalpoorstars 4, bluecompact point tier 3, bluecompact primary tier 0 (full breakdown in tables). Skydex cones (2 arcsec) on the 785 non-overlap claimed-unusual sources return 10 matches in 5 findings (T-dwarf, dropout, WD-IR-excess, Euclid-EDFS PM and TDE tables); those ten sources are flagged in the attached tables and are not presented as new here. The strong-HR set's Skydex matches are concentrated in the WD-IR-excess and bluecompact-followup tables, consistent with prior reporting of WD-region sources in these fields.

## Inferred

DR4 AP-XP parameters (GSP-Phot) classify ordinary bright stars in these Roman fields usefully below G=20 - dwarf/giant/subdwarf-proxy separation by Teff, logg and parallax absolute magnitude works as a census, cross-checked against Roman colours - but the same parameters cannot identify white dwarfs: the library logg ceiling (5.43 in this sample) and the ~1 misfits for WD-region sources mean WD classification from DR4 XP summary parameters alone would require the HR-diagram (parallax + colour) route, which is exactly the supplementary flag that recovers the known wdseq WDs as controls. The subdwarf-like proxy (MG 5.5-7 at BP-RP>=0.7) sits on the ordinary K-dwarf locus boundary and should be read as 'subluminous-for-colour candidates', not proven subdwarfs; most are nearby disk dwarfs with high parallax S/N by selection (top-plxsn pixel set). No object in this entry is a new celestial source: every classified object is a catalogued Gaia DR4 source, and the defensible novelty is the class assignment and Roman-colour cross-check for the 785 sources absent from the prior Roman lists, plus the documented WD failure mode for any future DR4-XP Roman work.

## Confidence

High for TAP reachability, the G<20 AP-XP coverage cliff, match counts (real versus shifted) and dedupe flags (all reproducible from the attached tables). Moderate for dwarf/giant census classes (GSP-Phot systematics at the class boundaries are unquantified here). The frozen WD-like class has zero sensitivity by construction (logg ceiling) - stated plainly rather than tuned post hoc; the supplementary HR flag recovers known WDs (controls) but its purity for the four new diagnostics is unproven without spectra. Pixel confidence: multi-filter passes in 1049/1062 as frozen; 1084 verdicts are F158-only.

## Left out

- Full per-source XP coefficient spectra: no TAP table exists in DR4 for them and the single datalink probe was aborted - NOT CHECKED, no scraping attempted.
- Metallicity and distance claims for every object (mh/feh/distance_gspphot recorded in tables only).
- Program 1061 and any Roman source fainter than the frozen sample (F158>22) or without a Gaia DR4 match: XP-unreachable, counted as coverage limits only.
- edfs1062/band_candidates.csv (no ra/dec columns): pm dedupe NOT CHECKED for that one list; 1084 pm-candidate dedupe NOT CHECKED (no PFAC list in work/pm).
- Latent predecessor-exposure test: claims rest on the multi-epoch catalogue parent and Gaia identities, not single-date pixels; the test was not run on single pixel exposures and is recorded as not checked.
- SIMBAD/NED cones: not queried in this search (Gaia DR4 identity is the stellar check); Skydex cones were run as above.

## Open questions

- Do the four dedupe-surviving strong HR diagnostics show WD spectra (Balmer/He features) or are the MG>=10, BP-RP~0.9-1.0 cases late-type subdwarfs? Spectroscopy or Roman prism/grism follow-up would decide; the MG=11.3 BP-RP=-0.01 source is the cleanest WD candidate of the four.
- Would DR4 ap_xp_supp or the OA/UCA neuron classifications recover WD logg where GSP-Phot cannot? Not inventoried beyond column presence in this search.
- A narrower subluminosity definition separating subdwarfs from K dwarfs at fixed colour would need its own frozen controls; the present proxy was not tuned post hoc.

## Reproduce

The attached code bundle contains the frozen dated rules with Amendments A1-A4, the TAP inventory scripts and outputs, the Roman sample builder, the DR4 box/cone-tile retrievals, the PM-propagated matcher with shifted controls, the AP-XP/ap_class fetch, the frozen classifier, dedupe (including the pm-candidate correction), the pixel verifier, Skydex cone queries, and the figure/table/entry generators, listed in run_all.sh. Every number in this entry is in the attached tables bundle.
"""
(SKY/f"{eid}.md").write_text(md)
print("wrote",eid,len(md),"short_desc_len", len("DR4 XP classifies bright Roman stars to G<20; frozen WD rule finds none (logg ceiling)"))
print("strong:",strong_lines[:400])
