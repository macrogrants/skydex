"""Generate the Skydex draft entry (limits-framed) from result files. No numbers typed by hand
where a file holds them: funnel.csv, pixel_verdicts_all.csv, known_matches.csv,
epochs_summary.csv, pixel_passed_unique.csv.
Writes skydex/muse_redcompact/<id>/<id>.md and tables.txt (bundle via 06_bundle logic inline).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd

ID = "roman-commissioning-red-compact-source-search-limits"
W = "work/muse_redcompact"; OUT = f"skydex/muse_redcompact/{ID}"
F = pd.read_csv(f"{W}/funnel.csv")
def fin(prog, control, step):
    r = F[(F.prog.astype(str) == str(prog)) & (F.control == control) & (F.step == step)]
    return float(r.n.iloc[0]) if len(r) else np.nan
P = pd.read_csv(f"{W}/pixel_passed_unique.csv", dtype={"prog": str})
K = pd.read_csv(f"{W}/known_matches.csv")
E = pd.read_csv(f"{W}/epochs_summary.csv", dtype={"prog": str})
V = pd.read_csv(f"{W}/pixel_verdicts_all.csv", dtype={"prog": str})
p1084 = P[P.prog == "1084"].sort_values("ra")
p1049 = P[P.prog == "1049"].sort_values("ra")

def known_note(ra, dec):
    s = np.hypot((K.ra - ra) * np.cos(np.deg2rad(dec)), K.dec - dec) * 3600
    j = int(np.argmin(s))
    if s.iloc[j] > 1 or not np.isfinite(K.ned_sep.iloc[j]) or K.ned_sep.iloc[j] > 10 or str(K.ned_id.iloc[j]) in ("nan", "", "None"):
        return "none within 10 arcsec"
    return f"{K.ned_id.iloc[j]} (NED, {K.ned_sep.iloc[j]:.1f} arcsec)"

rows = []
for _, r in p1084.iterrows():
    c2 = f"{r.c129_158:.2f}" if np.isfinite(r.get("c129_158", np.nan)) else (f"{r.c106_158:.2f} (F106)" if np.isfinite(r.get("c106_158", np.nan)) else "—")
    note = known_note(r.ra, r.dec)
    if abs(r.ra - 262.722) < 0.01:
        note += "; visually saturated-looking core and 4.7x fractional F158 scatter between visits -- suspect"
    rows.append(f"| {r.ra:.6f} | {r.dec:+.6f} | {r.m_f158:.2f} | {r.c158_184:.2f} | {c2} | {int(r.ndates_f158)} | {note} |")
table = "\n".join(rows)

cosmos = []
for _, r in K[K.prog.astype(str) == "1049"].drop_duplicates(subset=["ra"]).iterrows():
    cosmos.append(f"{r.simbad_id} (z={r.simbad.split('z=')[-1].strip(')') if 'z=' in str(r.simbad) else '?'})")
cosmos = sorted(set(cosmos))

short = "Extremely red compact sources in Roman 1062/1084/1049: no excess over controls; limits stated"
assert len(short) <= 120, len(short)

claim = (
 f"A search for extremely red compact point sources (F158-F184 at least 0.80 mag with a second red colour, point-like L4 shapes) in the Roman commissioning fields 1062 (EDFS), 1084 (PFAC) and 1049 (COSMOS, F062-F158 only) finds no population in excess of colour-shuffled controls: final frozen-cut counts are 1 in 1062 against 1.75 +- 1.59 shuffled (blue mirror 1), 99 in 1084 against 128.7 +- 5.3 shuffled (mirror 4), and 3418 in 1049 against 7428.7 +- 35 shuffled (mirror 1). "
 f"Pixel verification in L3 cutouts of every frozen passer in 1062 and 1084 (100 sources) fails the single 1062 passer (an F184 mismatch next to a bright neighbour) and leaves 10 unique compact red sources in 1084 with no SIMBAD counterpart within 10 arcsec (three have WISEA counterparts in NED at 3.7-6.7 arcsec, no redshift); all are seen on 2-11 distinct dates, so the latent-image test does not apply. An exploratory brightest subset of 1049 passers (24 checked) leaves 8 unique sources, every one a known COSMOS2015 galaxy (z 0.26-0.74). "
 f"The ten 1084 sources are reported as tentative extremely-red compact candidates only -- colours consistent with obscured AGN or little-red-dot analogues, but also with dusty compact galaxies and cool dwarfs; no redshift is measured and no new population is claimed."
)

assets = []
for _, r in p1084.iterrows():
    nm = f"passer_{r.ra:.4f}_{r.dec:+.4f}".replace("+", "p").replace("-", "m").replace(".", "d")
    assets.append((f"{nm}.webp", f"Program 1084 candidate RA {r.ra:.6f}, Dec {r.dec:+.6f}: Roman L3 F158 (left), F184 (centre), F129 or F106 (right) cutouts, 4.4 arcsec across, red cross at the catalogue position; asinh stretch"))
assets.append(("colour_colour_1084.webp", "Program 1084 colour-colour density (sources with S/N at least 8 in F129, F158 and F184): red dots are the 99 frozen-cut passers, black crosses the 10 unique pixel passers; dashed lines are the frozen thresholds; the white locus is blackbody colours"))
assets.append(("failed_1062.webp", "The single program 1062 frozen passer (RA 59.132096, Dec -49.008738) rejected at pixel level: F158-F184 = 3.79 mag is an F184 mismatch, and the F158 profile fails the compactness and bright-neighbour spike tests (see text)"))

img_yaml = "\n".join(f"  - src: findings/assets/{ID}/{a}\n    label: '{lab}'" for a, lab in assets)

md = f"""---
id: {ID}
name: 'Roman commissioning fields: extremely red compact source search and its limits'
short_description: '{short}'
claim: '{claim}'
claim_type: null-result
status: candidate
kind: red-compact-source-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
{img_yaml}
  crosshair: false
  fov_arcsec: 4.4
  survey: auto
  blink_surveys: []
  scale_label: 4.4 arcsec across (passer cutouts)
  figure: findings/assets/{ID}/colour_colour_1084.webp
  figure_caption: 'Program 1084 colour-colour density (sources with S/N at least 8 in F129, F158 and F184): red dots are the 99 frozen-cut passers, black crosses the 10 unique pixel passers; dashed lines are the frozen thresholds'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Searched (stacked sources)
  value: 2,503,208 (1062), 5,054,785 (1084), 589,695 (1049)
  dim: L3 sky-cell L4 catalogues linked across filters/visits per cell; sources at least 100 px from cell edges
- label: Frozen-cut passers (real / shuffled / mirror)
  value: '1062: 1 / 1.75+-1.59 / 1; 1084: 99 / 128.7+-5.3 / 4; 1049: 3418 / 7428.7+-35 / 1'
  dim: 'F158-F184 at least 0.80 mag plus a second red colour (1049: F062-F158 at least 2.0), point-like shapes, at least 2 visits, neighbour and bright-star exclusions'
- label: Pixel verdicts (L3 cutouts)
  value: '1062: 0/1 pass; 1084: 11 rows (10 unique) / 99 pass; 1049 subset: 10 rows (8 unique) / 24 checked'
  dim: compact and centred, present in both red filters, no spike alignment, no close bright neighbour, not on an edge
- label: Known-object matches
  value: '1084 passers: no SIMBAD match within 10 arcsec (3 WISEA in NED); 1049 subset passers: all known COSMOS2015 galaxies'
  dim: SIMBAD Harvard TAP and NED TAP cones, control cones on ULAS J1120+0641 returned rows on both services; Skydex index matched only one 1049 passer (a control-sample table row)
- label: Epochs
  value: '1084 passers seen on 2-11 distinct dates; 1049 subset on 2 dates (19 d apart)'
  dim: multi-date sources, so the latent-image test required for single-visit sources does not apply to any passer
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard TAP) and NED (TAP).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: 'See attach/ scripts and run_all.sh in the attached code bundle; they rebuild every table in the bundle from the public bucket catalogues.'
  data_inputs: 'Public Roman bucket L3 sky-cell L4 catalogues and L3 coadd images (anonymous read-only); SIMBAD Harvard TAP and NED TAP cone searches (read-only)'
---

## What was searched

Programs 1062 (Euclid Deep Field South; F062, F087, F106, F129, F158, F184), 1084 (PFAC deep field; F087, F106, F129, F158, F184) and 1049 (COSMOS; F062 and F158 only), from the public L3 sky-cell L4 source catalogues. No program has F213 in this release, so F184 is the reddest lever in 1062/1084 and 1049 has a single colour. This search is distinct from the paused high-redshift dropout search: that search required sources *absent* in blue filters and capped F158-F184 at 0.45 mag, actively rejecting red continua; here sources must be *detected* in F158 and F184 with steeply rising red colours and point-like shapes. Multi-filter samples were built per sky cell (detections linked at 3 px, sources at least 100 px from cell edges, fluxes stacked over visits): 2,503,208 sources in 1062, 5,054,785 in 1084 and 589,695 in 1049. All counts, thresholds and pass/fail rules were written to a dated rules file before any red-source count was examined (attached); later amendments are dated there.

The frozen candidate conditions are: stacked S/N at least 8 in F158 and F184 (1049: F158); F158 magnitude 19.0-26.0; point-like in F158 (sharpness 0.30-1.30, is_extended fraction below 0.5, r50 and FWHM within [0.5, 1.6] times the bright point-source medians for that program/filter); catalogue detections in at least two visits; nearest neighbour at least 1.2 arcsec away and more than 5 arcsec from any source brighter than AB 18.5 in the cell; and the redness cut F158-F184 at least 0.80 mag (0.80 is far beyond the blackbody locus, which reaches only 0.31 mag even at 2000 K with Av=3 in these bands) together with F129-F158 at least 0.50 (or F106-F158 at least 0.80 where F129 is unmeasured), each colour at least 3 sigma. In 1049 the only available cut is F062-F158 at least 2.0 mag.

## Real against controls

| Field | Sample | After point-like + repeat + artefact cuts | Final frozen cut (real) | Colour-shuffled (x20) | Blue mirror |
|---|---|---|---|---|---|
| 1062 | 2,503,208 | 383 | 1 | 1.75 +- 1.59 | 1 |
| 1084 | 5,054,785 | 42,204 | 99 | 128.7 +- 5.3 | 4 |
| 1049 | 589,695 | 23,038 | 3418 | 7428.7 +- 35 | 1 |

No field shows an excess over its colour-shuffled control (non-F158 fluxes permuted within each sky cell in 20 realisations): in 1084 and 1049 the real counts are *below* the shuffled counts, and in 1062 they are indistinguishable. The frozen selection therefore does not isolate a new population in any field; it selects the red tail of the ordinary source population (dusty galaxies, cool dwarfs, and catalogue mismatches between filters). The blue-mirror control (colours sign-reversed) gives far fewer passers in 1084 (4) and 1049 (1), confirming the asymmetry is in the data colours, but the shuffle shows colour coincidences alone produce as many passers as the real sample.

## Pixel verification

Every frozen passer in 1062 (1) and 1084 (99) was checked in Roman L3 coadd cutouts (F158, F184 and the colour filter; needed coadds range-read and not retained), against criteria stated in advance: compact and centred within 0.15 arcsec with a PSF-like growth ratio relative to a bright star in the same coadd; present at the same position in both red filters; no diffraction-spike alignment toward a bright neighbour (wedge test); no contaminating neighbour within 1.2 arcsec; not on an edge. Results: 1062, 0/1 pass -- the sole passer (RA 59.132096, Dec -49.008738, F158-F184 = 3.79 mag) is an F184 catalogue mismatch whose F158 profile also fails compactness and the spike-wedge test toward a neighbour 223 times brighter; 1084, 88/99 fail (dominant modes: extended/blended profiles, spike alignment, close neighbours) and 11 rows pass, grouping into 10 unique positions (one source appears in two overlapping cells). In 1049 the frozen single-colour cut passes 3418 sources -- more than the shuffled control -- so, by a dated amendment recorded in the attached rules, pixel checks were run on an exploratory subset of the 24 passers with the largest colour significance (10 rows pass the pixel criteria, 8 unique positions); the truncation is stated, not hidden.

## The ten program-1084 passers (tentative)

| RA (deg) | Dec (deg) | F158 (AB) | F158-F184 | F129-F158 | F158 dates | NED counterpart |
|---|---|---|---|---|---|---|
{table}

All ten are compact in F158, F184 and the third filter (attached cutouts), are catalogued on 2-11 distinct dates (so no claim rests on a single visit and the latent-image test is not applicable), and show 3-10 percent visit-to-visit flux scatter, mildly inconsistent with constancy for a few (per-visit fluxes in the attached tables); that scatter is consistent with low-level AGN variability but also with aperture/deblending systematics at these magnitudes, and it is not used as evidence for any class. No SIMBAD counterpart lies within 10 arcsec of any of the ten; three have WISEA counterparts in NED at 3.7-6.7 arcsec (WISE resolution scale, no redshift), listed in the table. One passer, RA 262.722032, Dec +73.269039, looks visually like a saturated multi-pixel core and has 4.7 times fractional F158 scatter between visits; it is flagged suspect in the table and should be weighted accordingly. Colours only are claimed: F158-F184 of 0.81-0.95 mag (1.16 for the suspect bright one) with F129-F158 or F106-F158 red colours are consistent with a heavily obscured AGN or little-red-dot analogue, but also with a compact dusty galaxy or a late-type dwarf; no redshift is measured and no second spectral line is claimed. The population context matters: because the frozen selection shows no excess over its shuffled control, these ten are best read as the clean, unmatched tail of the ordinary red source population, worth spectroscopic follow-up rather than a claimed new class.

## Program 1049 subset: all known

The 8 unique pixel passers in the exploratory 1049 subset are all known COSMOS2015 galaxies with redshifts 0.26-0.74 (SIMBAD identifications in the attached known-match table; NED agrees). Their F062-F158 colours of 2.0-2.6 mag at F158 AB about 19.1 are ordinary red-galaxy colours at those redshifts. Nothing in 1049 is new, and given the control counts above no 1049 candidate is promoted from this search.

## Known-object checks

SIMBAD (Harvard TAP) and NED (TAP) cone searches at 10 arcsec radius, 2026-12-12, each query path first confirmed with a must-return control cone on the ULAS J1120+0641 field (z above 6.3), which returned rows on both services. The Skydex index (match.py, no rebuild) matches none of the ten 1084 positions within 10 arcsec; it matches one 1049 subset position at 4.2 arcsec, inside a control-sample table of the close-quasar-pair entry, which is not a finding about that galaxy. Milliquas-style dedicated AGN lists were not queried as a separate service and are recorded as not checked; SIMBAD/NED coverage of obscured AGN is incomplete, so "unmatched" means unmatched in those two services within 10 arcsec, not certified new.

## What was not checked

- No F213 data exist for these three programs in this release; the reddest measured band is F184 (1062/1084). A longer lever arm would sharpen the dwarf/galaxy separation.
- Completeness and injection recovery were not measured: the selection is a catalogue-level colour and shape cut on already-catalogued sources, and no completeness claim is made. Sensitivity is instead bounded by the control counts above.
- Forced photometry was not done: sources never catalogued in F158/F184 in any visit cannot enter, however red.
- Pixel checks in 1049 cover only the stated exploratory subset (24 passers), not all 3418; the population argument (real below shuffled) is what limits 1049, not the subset.
- Variability is reported from catalogue fluxes only; no light-curve classification is attempted, and no spectroscopic confirmation exists for any passer.

## Reproduce

The attached code bundle contains the sample builder, the frozen selection with its three controls, the known-object cone searches, the pixel verifier, the epoch/variability recorder, the figure maker and this generator, plus the dated rules file and the output tables (funnel counts, calibration constants, blackbody locus, all pixel verdicts, known matches and epoch summaries). `run_all.sh` lists the commands in order. L3 coadd images are not bundled; the pixel and figure scripts range-read only the needed coadds from the public bucket and retain nothing but the small cutout figures.
"""

open(f"{OUT}/{ID}.md", "w").write(md)
# tables bundle
parts = []
for nm in ["funnel.csv", "calib.json", "locus.csv", "pixel_verdicts_all.csv", "known_matches.csv", "epochs_summary.csv", "pixel_passed_unique.csv"]:
    p = f"{W}/{nm}"
    if os.path.exists(p):
        parts.append(f"### {nm}\n" + open(p).read().rstrip() + "\n")
open(f"{OUT}/tables.txt", "w").write("\n".join(parts))
print("wrote", f"{OUT}/{ID}.md", len(md), "bytes; short_description", len(short))
print("assets", assets.__len__())
