# muse_satclumps RULES — frozen 2026-12-12 17:26 UTC (before any survivor search)

Search: resolved point-source overdensity clumps (distant dwarf-galaxy satellite
candidates) in COSMOS (1049) and EDFS (1062) deep fields via catalogue spatial
clustering of point-like sources. No distance is claimed for any survivor;
apparent richness and angular size only. Classes are tentative.

## Boundary vs the paused dwarfgal search (stated before searching)
`work/dwarfgal/HANDOFF.md` targeted ONE published low-surface-brightness (LSB)
candidate near NGC 1433 (Roman J034248.2-473222, PR 619, program 1089) with
smooth-model + surface-brightness-fluctuation analysis at that position, plus a
1061 control/Abell 3128 batch and a host-list queue. This search differs in:
(1) it is field-wide and blind in programs 1049/1062 (no prior LSB detection,
no host galaxy assumed); (2) the signal sought is a spatial overdensity of
already-catalogued point sources, not diffuse LSB light at a known position;
(3) no SBF/distance test is attempted and no distance is claimed.
Exclusion cones (applied to candidates, flagged not silently dropped):
- PR 619 candidate 52.7008,-47.3705 (03:42:48.2,-47:22:13): 600 arcsec cone.
- Roman J033137.9-522330 (52.9079,-52.3916, program 1061, PR 658): 600 arcsec.
Both lie far outside 1049/1062, so these cones are expected no-ops; any hit is
reported. The PR 619 object's follow-up positions are NOT mined or re-claimed.

## 1. Sample (cached catalogues, read-only)
Source: `work/muse_streams/linked/<prog>.parquet` (built by code/muse_streams/01_build.py
from cached L3 L4 cats in work/highz/cat/; not recomputed here).
Point-source sample per field, all cuts frozen here:
- F158 aper02 combined S/N >= 5 and F062 aper02 S/N >= 4 (coprimary);
- point-like in F158: ext_f158 < 0.5, fluxfrac r50 in [0.03,0.30] arcsec,
  fwhm in [0.08,0.45], sharpness in [0.0,1.2] (streams morphology cuts);
- 20.0 <= F158 AB <= 25.5 (1049) / 26.5 (1062);
- colour C = F062-F158 (AB magnitudes from aper02 fluxes).
Primary "old-population-like slice": 0.5 <= C <= 2.0 (red-giant-like colours;
the PR 619 dwarf's resolved sources measured F062-F158 = +1.51 +- 0.40).
Denominator sample = point sources above with finite C (slice or not).
Counts at each cut are reported. No OTHER_BAD_PIXEL-style flag rejection.

## 2. Spatial statistic (frozen)
For aperture radii R = 30, 60, 120 arcsec, grid step R/2 over the sample bbox:
- N = slice count inside R; Nt = all denominator sources inside R;
- annulus 2R-4R: Na slice, Nat total; f = Na/Nat; mu = Nt * f;
- S = (N-mu)/sqrt(Nt f (1-f) (1 + Nt/Nat)); excess = N - mu (slice-fraction
  statistic, as in muse_clusters v3 amendment A2, to cancel depth steps).
- Absolute-density excess (annulus density x aperture area) recorded too.
Gates: annulus total >= 50, aperture total >= 15, aperture+annulus inside bbox
(centre > 4R from bbox edge).
FROZEN candidate threshold at every scale: S >= 7.0, excess >= 10, N >= 10.
Peaks deduped across scales within 120 arcsec (highest S kept); the deduped
list is the above-threshold list. Trial-factor honesty: significance is
calibrated by control maxima/counts (section 3), not by S alone.

## 3. Controls (frozen, per field)
(a) colour-shuffle x3: permute C among denominator sources (positions fixed;
destroys colour-coherent clumps, keeps all spatial clustering/depth steps).
(b) 180-degree rotation about field centre x2 (rotated catalogue preserving
small-scale clustering and internal correlations; breaks coverage/depth
registration).
(c) uniform position scramble within bbox x1 (baseline only).
Same statistic, gates, threshold; report counts above threshold and maximum S
per scale/mode. A real excess is credited only if its count/maximum exceeds
the controls; displaced-colour (+1.25 mag shift) run also recorded.

## 4. Injections (frozen plan)
Inject into the real catalogue (and repeat into one colour-shuffled catalogue):
clumps of N_inj = 10, 20, 40, 80 members; positions Gaussian sigma = R_inj/2
for R_inj in {30,60,120} matched-scale trials (10 trials per config);
member (C, F158 mag) drawn jointly by resampling real slice sources, so the
colour-magnitude distribution is empirical. Recovery = any above-threshold
deduped peak within 0.5*R_inj of the injected centre (blind), and centre
statistic S/excess (at-centre). Report recovery vs N_inj and scale.

## 5. Exclusions / masking (frozen)
- Wave-1 cluster list: any candidate within 180 arcsec of a muse_clusters v3
  real candidate (1049/1062) OR of a SIMBAD ClG match (<=180 arcsec in
  work/muse_clusters/results/nearest_clg_all.csv) is flagged KNOWN-CLUSTER
  and excluded from novelty claims (still listed with the flag).
- Bright-star / coverage-edge flags come from pixel checks (section 6), not
  pre-masks, except: candidates whose centre is within 4R of the sample bbox
  edge are already gated out (section 2).
- PR 619 / PR 658 cones: 600 arcsec (above).

## 6. Pixel verification (frozen criteria)
Every above-threshold deduped group NOT flagged known-cluster gets L3 F158
(and F062 if available) cutouts (needed cells only, via range fetch, nothing
retained). Classes:
- dwarf-clump candidate: many faint point sources visibly concentrated inside
  the aperture vs surroundings, complete coverage, no central extended galaxy,
  no single bright star/spike system explaining the members;
- galaxy cluster/projection: >=2 extended galaxies or a central bright galaxy
  with extended companions inside the aperture;
- foreground star cluster: concentration dominated by brighter point sources
  with a compact core / bright members (m158 < 22 majority);
- artefact: coverage wedge/edge, diffraction spikes/halo, or members on a
  detector pattern.
Only "dwarf-clump candidate" passes to catalogue checks and drafting.

## 7. Catalogue checks per passing candidate (frozen)
SIMBAD cones (Harvard TAP, Abell 3128 control query first; radii 120 and
600 arcsec, known dwarfs/clusters/GCs flagged), Skydex index via
code/skydex/match.py (120 + 600 arcsec), wave-1 cluster exclusion (section 5),
PR 619/PR 658 cones. Failures recorded as NOT CHECKED with reason.
Latent-image test: this search rests on multi-exposure L3 coadd catalogues
(100+ exposures per field), not a single date/visit source; the
predecessor-exposure latent test is therefore inapplicable to a clump claim
(stated in any draft). Individual member sources are not claimed.

## 8. Drafting rule (frozen)
Draft in skydex/muse_satclumps/ only for candidates passing frozen cuts +
pixel "dwarf-clump" class + catalogue checks; else a scoped limits/search
entry (coordinator decides). Staging proven with planted bad file
(grep-before-sed form `if grep ...; then exit 1; fi`), scratch dry-run,
offline validator, limits <=95 files / <4MB / <=500KB per file /
<=150KB per cutout / short_description <=120 chars, default three-name
credit. No distance claimed; tentative classes only.

Amendments: dated, appended below with what had been seen.

## Amendment A1 (2026-12-12, after 1049 first run, before 1062)
Reporting only: maxima_S now records the true grid maximum S (over centres
passing Nt/Nat/N gates) per mode, not only above-threshold peaks (previously
0 when none passed). Thresholds, scales and sample unchanged. 1049 rerun
under A1; counts unchanged expected.
## Amendment A2 (2026-12-12, pixel rendering fix, before classification)
04_pixel.py initially used 0.055 arcsec/pix; WFI is 0.11 arcsec/pix. Circle
radius and cut half-width corrected (no cut/threshold change). Panels with
the wrong scale (1049 k0 first render, 1062 k0-k3 partial) discarded and
rerendered; nothing was classified from them.
## Amendment A3 (2026-12-12, panel cell ordering fix)
04_pixel.py took alphabetically-first cells; centre pixel often outside them
(empty cuts, panels=0 for 1062 k1/k2/k4/k6). Cells now ordered by member
count descending. Discarded panels0 renders; no classification had been made
from them (k0/k3/k5 panels were valid: centre cell included).
