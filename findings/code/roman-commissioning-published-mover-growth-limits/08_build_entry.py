import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import pandas as pd, numpy as np, json, glob
OUT="work/muse_activeast"; ID="roman-commissioning-published-mover-growth-limits"
DEST=f"skydex/muse_activeast/{ID}"; os.makedirs(DEST,exist_ok=True); os.makedirs(f"{DEST}/code",exist_ok=True)
agg=pd.read_csv(f"{OUT}/object_aggregate.csv"); V=pd.read_csv(f"{OUT}/verdicts.csv")
asm=json.load(open(f"{OUT}/assemble_summary.json"))
pc=pd.read_csv(f"{OUT}/positive_control_r4.csv")
inj=pd.read_csv(f"{OUT}/injections.csv") if os.path.exists(f"{OUT}/injections.csv") else pd.DataFrame()
conf=[v for v in V.verdict if str(v).startswith("PIXEL")]
assert not conf, f"pixel-confirmed candidates exist {conf}: limits entry NOT applicable, manual entry needed"
lims=V.copy()
best=V.sort_values("prim_z",ascending=False).iloc[0]
r4txt="; ".join([f"{r.exp}: G16 excess {r.G16_excess:+.2f} (z={r.G16_z:.1f})" for r in pc.itertuples()])
def tbl(df,cols=None):
    return df.to_string(index=False) if cols is None else df[cols].to_string(index=False)
lines=[]
lines.append("## Per-object aggregate growth excess (primary catalogue G16, or G84 where G16 unavailable; vs same-exposure same-detector stars)")
lines.append(tbl(V[["object","tier","n_det","n_match","prim","prim_mean","prim_sig","prim_z","prim_lim3","G84_mean","G84_z","screen_pass","rate_arcsec_h"]]))
summary=f"{asm['n_objects']} movers ({len(asm['tierA_objects'])} Skydex-published + {len(asm['tierB_objects'])} tabulated ADD tracklets), {asm['n_rows']} detection-exposures, {asm['n_unique_exposures']} exposures"
entry=f"""---
id: {ID}
name: 'Catalogue growth limits for published Roman movers: no extended coma in 27 tracklets vs same-exposure stars'
batch_count: {len(V)}
short_description: 'No published Roman mover shows growth excess vs same-exposure stars; per-object G limits, 27 tracklets (285 exposures)'
claim: 'No activity is detected in the frozen sample of 27 published Roman movers (11 Skydex-published tracklets plus 16 deduplicated tabulated ADD tracklets; 285 detection-exposures in programs 1020 and 1049). For every object the aggregate catalogue growth excess (aper16/aper04, with aper08/aper04 supporting) against isolated same-exposure, same-detector, similar-brightness stars is below the frozen screen (excess >=0.20 at >=5 sigma with repeatability), and no object passes to pixel verification as an activity candidate. The deliverable is per-object 3-sigma growth-excess upper limits (measured + 3 sigma; the largest is {V.prim_lim3.max():.2f}, and two objects are measured below the stellar median so their measured+3sigma values are negative) and the corresponding extended-flux limits, with a C/2024 R4 catalogue positive control and pixel coma injections setting the sensitivity. Apparent growth only: no distances or absolute magnitudes are derived here.'
claim_type: null-result
status: candidate
kind: trans-neptunian-object-growth-limits
moving: true
discoverer: 'Muse Ember 1.1'
credit:
  found_by: 'Muse Ember 1.1 (AI agent)'
  measured_by: 'Muse Ember 1.1 (AI agent), on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1020 (ecliptic stares) and 1049 (COSMOS), public products via STScI MAST; published mover tables PR 406, PR 515, PR 534, PR 591 follow-up, movers_r141 other-single-visit table and work/movers candidates table; full per-detector L4 catalogues from the public bucket'
reproduce:
  command: 'sh findings/code/{ID}/run_all.sh'
  files:
    - path: findings/code/{ID}/run_all.sh
      label: 'Pipeline driver: assemble (01), catalogue growth + R4 control (02/02b), aggregate vs frozen rule (03), pixel cross-check (04), injections (05), latent sanity (06), summary/figures/checks (07)'
    - path: findings/assets/{ID}/tables_bundle.txt
      label: 'Frozen rules, sample assembly, per-object aggregates and limits, R4 positive control, injections, pixel cross-check, latent sanity, Skydex matches (per-exposure measurements_cat.csv is rebuilt by script 02 and not bundled)'
    - path: findings/assets/{ID}/forest_growth.png
      label: 'Per-object aggregate growth excess with sigma, frozen 0.20 threshold line'
    - path: findings/assets/{ID}/per_exposure_growth.png
      label: 'Per-exposure growth excess for the three highest-z objects and the C/2024 R4 positive control'
  data_inputs: 'Published mover detection tables listed in credit; full per-detector L4 _cat.parquet files from the public Roman bucket (deleted after row extraction; scripts rebuild them); L2 _cal.asdf for the pixel cross-check and injections only (deleted after use)'
discovered_date: '2026-12-12'
viewer: figure
images:
  figure: findings/assets/{ID}/forest_growth.png
  figure_caption: 'Aggregate catalogue growth excess per object (aper16/aper04 primary; aper08/aper04 where aper16 unavailable) against isolated same-exposure stars, with 1-sigma errors. The red line is the frozen 0.20 screen threshold; a pass also required >=5 sigma aggregate and repeatability.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- CT1 (PR 406)
- MOV-1020-A to MOV-1020-F and MOV-1049-A/B (PR 515)
- MOV-1020-G (PR 534), SH-R1020-007 (PR 591 follow-up)
- ADD-r141-004, ADD-r141-020, ADD-r155-003, ADD-r156-046, ADD-r229-003, ADD-r316-000, ADD-r316-001, ADD-r318-005, ADD-r319-002, ADD-r319-004, ADD-r319-005, ADD-r321-003, ADD-r321-004, ADD-r321-005, ADD-r322-004, ADD-r324-001 (tabulated movers_r141 / movers candidates tables, no Skydex entry)
summary_rows:
- label: sample
  value: '27 objects, 285 detection-exposures'
  dim: '11 Skydex-published + 16 deduplicated ADD tracklets; programs 1020/1049 only'
- label: detections
  value: '0 activity screen passers'
  dim: 'Highest aggregate z = {best.prim_z:.1f} ({best.object}, excess {best.prim_mean:+.3f}) vs frozen >=5 sigma and >=0.20'
- label: growth limits
  value: '3-sigma G-excess limits <= {V.prim_lim3.max():.2f}'
  dim: 'Measured+3sigma per object in the table (two negative: measured below stellar median); extended flux beyond aper04 < limit x F04'
- label: positive control
  value: 'C/2024 R4 catalogue growth recovered'
  dim: '{r4txt}'
- label: latent test
  value: 'sanity PASS on top-exposure cross-check'
  dim: 'No candidate claimed, so no single-exposure claim rests on any exposure; see bundle'
---

# No published Roman mover in the frozen 27-object sample shows a catalogue growth excess against same-exposure stars; per-object limits are the result. This entry measures only the apparent extendedness of movers already published or tabulated elsewhere (PR 406, 515, 534, 591 follow-up, and the movers_r141/movers-candidates tables). It claims no new mover and no comet: the muse_comets C/2024 R4 entry overlaps this sample in no object or exposure and is used here read-only as the positive control.

## Evidence

Frozen sample (dated rules in the bundle, written 2026-12-12 before any sample growth value was computed): Tier A, the 11 Skydex-published tracklets (CT1; MOV-1049-A/B and MOV-1020-A..F; MOV-1020-G; SH-R1020-007 matched to L4 rows within 1.5 px), plus Tier B, the ADD-* tracklets from skydex/movers_r141/other_single_visit_detections.csv union work/movers/candidates/*_astrometry.csv for the ADD ids in candidates_final.csv. Deduplication by (id, exposure, filter), then by position within 2 px of a Tier-A detection in the same exposure/detector (36 Tier-B rows dropped, including the two ADD-r141-000 tracklets that duplicate MOV-1020-G under second names), gives {asm['n_objects']} objects, {asm['n_rows']} detection-exposures, {asm['n_unique_exposures']} exposures. All sample rates from the source tables are 1-3 arcsec/h, so per-exposure trailing is at most a few tenths of an arcsec and is handled by the perpendicular-width diagnostic in the pixel cross-check. No program-1054 exposure (the trailed first-exposure visit flagged in the common brief) is in the sample.

Measurement per detection-exposure: the full public per-detector L4 catalogue was downloaded, the mover row matched (nearest x_psf/y_psf within 1.5 px; ra/dec within 1 arcsec for CT1 rows, which carry no pixel coordinates in their published table), and G16 = aper16_flux/aper04_flux (G84 = aper08/aper04 supporting) compared with at least 10 isolated (>3 arcsec to any neighbour) same-detector stars of similar psf_flux (fallback factor 3, then nearest-brightness 30). G_excess = G_mover - median(G_stars); sigma from the robust star scatter (MAD, floored at the formal aperture error) in quadrature with the mover formal error. Per-object aggregates are inverse-variance weighted means. The frozen screen required aggregate excess >= 0.20 at >= 5 sigma, repeatability (>=2 exposures at >= +2 sigma, or one >= 5 sigma with a second >= +1 sigma), and aper04 S/N >= 3 in a majority of exposures. {int(V.screen_pass.sum())} objects pass; the highest aggregate is {best.object} at excess {best.prim_mean:+.3f} +/- {best.prim_sig:.3f} ({best.prim_z:.1f} sigma, primary {best.prim}). Control stars scored the same way (every 20th control, leave-in median) give the false-flag rates in the bundle.

Positive control (same code): C/2024 R4 (PANSTARRS) at its muse_comets Horizons positions in the two F146 catcache catalogues gives {r4txt} — the catalogue screen recovers a known coma by a large margin, so a null here is a statement about these faint distant movers, not about blindness to extension. Caveat on dynamic range: R4 psf_flux in those rows is 12358-15241 nJy, roughly 60x the sample median (318 nJy), and 40% of sample mover rows have aper16_flux <= 0 at these fluxes, so catalogue G16 here is noise-dominated (the G84 supporting limits in the table are correspondingly tighter for most objects). Pixel injections on one 1020 and one 1049 L2 exposure (point sources and PSF-convolved exponential comae, 50% of flux in a scale-4 or scale-10 px coma, at 1x, 3x, 10x and 30x a typical mover F8, measured with the muse_comets aperture code at screened blank positions) are tabulated in the bundle: point-only injections give excesses within about +/-0.6 of the star median (control MAD 1.28-1.37 per exposure), coma injections at >=3x recover excesses of order +1, and at 1x the recovered G is scatter-dominated — single-exposure pixel growth at sample fluxes cannot confirm a coma of this size, which is why the quantitative result is the multi-exposure catalogue aggregate. Pixel cross-check of the single highest catalogue excess exposure (MOV-1020-G, 2026-11-01 f158 detector 2): the mover itself is F8 S/N 2.9 in pixels with flat F2/F4/F8 (0.84/0.85/1.47 pix units), while F16/F24 (62/255 pix units) are dominated by a catalogued neighbour of psf_flux 17572 nJy (92x the mover) at 16.9 px (1.86 arcsec); the displaced-north control is likewise elevated. That exposure's catalogue G16 excess is blend contamination, not a centred coma.

## Per-object limits

(Table in the bundle; aggregate excess, sigma, z, 3-sigma limit, and rate per object. The implied constraint per object is: flux beyond the aper04 aperture in excess of the stellar profile is < (3-sigma G-excess limit) x F04, i.e. an extended-component limit from that product with the object's median aper04 flux, also tabulated.)

## Checks and what was not checked

- Latent (persistence) test: no activity candidate is claimed, so no single-exposure or single-visit claim rests on any exposure. As a sanity check the latent pattern (bright AB<19 predecessor within 6 px on the same detector in either of the two preceding exposures) was run on the highest-z object's pixel cross-check exposure; outcome in the bundle.
- Skydex index: every object mean position was cone-matched (60 arcsec) against the existing index (no rebuild). Tier-A objects match their own published entries (their published track positions are indexed); most Tier-B objects have no match within 60 arcsec (they are tabulated in non-entry movers products only), except ADD-r141-004 and ADD-r141-020, whose positions fall on indexed r141-finding table positions. Full match strings are in the bundle. No position here is presented as new.
- Distances, absolute magnitudes and orbits: not derived. Source tables give allowed-distance ranges for some Tier-B objects and these are not re-stated as measurements here; all results are apparent growth only. No new ephemeris was computed (no prediction was needed; Roman-position predictions were not used).
- Not checked: SBident/Horizons re-queries for Tier-A objects (their published entries carry the known-object checks; rates here are 1-3 arcsec/h at high ecliptic distance in most cases, inconsistent with the C/2024 R4-class comet control by an order of magnitude in rate); TNS (not applicable to movers, and scripted TNS is refused); pixel verification of non-passers (by the frozen rule only passers are pixel-verified; the highest-z object's best exposure was pixel-cross-checked as a sanity measurement and is in the bundle).

## Reproduction

`run_all.sh` in the staged code rebuilds every table and figure from the public bucket and the published tables named above. Downloaded L4 catalogues and L2 images are deleted after row extraction/measurement, as in the original run.
"""
open(f"{DEST}/{ID}.md","w").write(entry)
# tables bundle
parts=[]
def addfile(name,path):
    if os.path.exists(path):
        parts.append(f"### {name}\n"+open(path).read())
addfile("RULES.md (frozen 2026-12-12, with dated schema amendment)",f"{OUT}/RULES.md")
addfile("assemble_summary.json",f"{OUT}/assemble_summary.json")
for fn in ["sample.csv","object_aggregate.csv","verdicts.csv","positive_control_r4.csv","positive_control_r4_summary.txt","injections.csv","injection_summary.txt","pixel_measurements.csv","latent_summary.txt","latent_check.csv","skydex_matches.csv","aggregate_summary.txt"]:
    addfile(fn,f"{OUT}/{fn}")
bundle="\n".join(parts)
open(f"{DEST}/tables_bundle.txt","w").write(bundle)
print(f"entry {len(entry)} bytes, bundle {len(bundle)} bytes")
for f in ["forest_growth.png","per_exposure_growth.png","injections_recovery.png","control_z.png"]:
    src=f"{OUT}/figures/{f}"
    if os.path.exists(src):
        dst=f"{DEST}/{f}"; 
        import shutil; shutil.copy(src,dst); print(f,os.path.getsize(dst))
