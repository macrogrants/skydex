# muse_wdmass RULES — frozen 2026-12-13 14:04 UTC (BEFORE any radius/mass is computed)

Search: white-dwarf mass–radius MEASUREMENT from the Gaia-supported white-dwarf
subset already identified by muse_wdseq, plus Roman F158 photometry. This is a
measurement on known Gaia WDs, not a search for new WDs. Boundary: wdseq
selected CMD-box passers and labelled the Gaia-supported ones; this search
does not re-select, does not claim any new WD, and does not re-query Gaia
except for the one stated gap in §3 (photometric errors, absent from every
wdseq table). Distinct from wdvar (variability), wdseq (CMD census), pm
(proper-motion lists; comparison only).

Resource rule (task prompt + AGENTS_COMMON): cap 1 computing worker; start a
worker only while 1-minute load < 35; keep 1 core free; nice -n 19 ionice -c3;
OMP/OPENBLAS/MKL/NUMEXPR thread vars =1 in shell AND at script tops before
numpy import; no process >~20 GB. Folders ONLY: code/muse_wdmass/,
work/muse_wdmass/, skydex/muse_wdmass/. Other projects' files read-only.
No git/PRs/submissions/reports anywhere. Credit in any draft: Muse Ember 1.1
ONLY ( per muse coordinator rule noted in wdseq RULES sec.7 / progress-muse).

## 1. Sample definition (frozen)

Source tables (read-only, reused exactly; no re-derivation):
- PFAC (program 1084): work/muse_wdseq/results/passers_gaia_1084.parquet
- COSMOS (program 1049): work/muse_wdseq/results/passers_gaia_1049.parquet
- EDFS (program 1062, supplementary): work/muse_wdseq/results/passers_gaia_1062.parquet
Headline sample = PFAC + COSMOS (the two wdseq fields of the task brief);
EDFS is reported separately as a supplementary subtotal, never merged into
headline counts without saying so.

Gaia-supported = the wdseq column gaia_support == True, unchanged:
PM-propagated (2016.0 -> 2026.8) match < 2 arcsec, parallax > 3 mas,
parallax S/N > 3, M_G > 9.5, BP-RP < 1.0 (wdseq RULES sec.5; support code
code/muse_wdseq/06_gaia_skydex.py lines 34, 12_cosmos_gaia.py line 50).

Dedupe (frozen): group supported rows by (program, stored gaia_source_id);
keep the row with smallest gaia_sep, ties broken by largest sn_f158. Report
rows -> unique objects per program. Parent near-duplicates (wdseq HANDOFF:
nn<0.5" for hundreds of Tier A/B rows) are expected and removed here.

Parallax tiers (frozen, on the deduped objects):
- T1: plx/plxerr >= 10
- T2: 5 <= plx/plxerr < 10
- T3: 3 < plx/plxerr < 5 (all supported rows are >3 by construction)
Primary measurement sample = T1+T2 (stated cut plx S/N >= 5). T3 objects are
measured and tabulated, flagged, and excluded from headline scatter/fit
statistics (reported as a sensitivity line). No other re-cut is applied for
the headline; objects failing the measurement requirements of §2 (non-finite
m_f158 / sn_f158 / BP-RP / parallax) are listed as excluded with reason.

## 2. Observables (frozen)

Per deduped object, from the wdseq tables:
- distance d_pc = 1000 / parallax_mas (parallax zero-point, ~-0.017 mas in
  Gaia DR3, NOT applied; effect <0.6% at plx>3 mas, stated as systematic).
- M_G recomputed as G + 5*log10(plx/1000) + 5 and checked against the stored
  gaia_MG column (wdseq sec.2(b) formula; discrepancies >0.02 mag flagged).
  M_G itself is not extinction-corrected in wdseq and is not corrected here.
- M_F158 = m_f158 + 5*log10(plx/1000) + 5, i.e. m_f158 - 5*log10(d_pc/10).
  Roman AB magnitudes as in the wdseq parents (AB = 31.4 - 2.5*log10(nJy)).
- Colours: BP-RP (Gaia, stored), G-F158 (= gaia_G - m_f158), and the Roman
  long-baseline colour where the parent has it (1049/1062: F062-F158;
  1084: F106-F158), reported but not used for the primary radius.
- Roman magnitude error sigma_m = 1.0857 / sn_f158 (sn from the parent).
- Extinction: NO correction anywhere (stated in every output). Uncorrected
  extinction reddens colours -> lower colour Teff -> larger inferred radius;
  the three fields are high-latitude but not zero-extinction, so this is a
  one-sided systematic on R, not folded into the Monte Carlo sigmas.

## 3. Gaia photometric errors — the one stated gap

No wdseq table carries phot_g/bp/rp_mean_mag_error (checked at freeze:
passers_gaia_*.parquet, work/muse_gaiaorphans/gaia/gaia_1062.csv and gaia_1084.csv,
work/muse_wdseq/results/gaia_box_1049.csv — none has error columns). Frozen
plan: ONE sequential ESA Gaia DR3 TAP pass, generic User-Agent
("muse-wdmass/1.0", no personal details), one must-return canary cone first
(a supported object; the query must return that source), then a cone
(r = 5 arcsec) per deduped supported object fetching
phot_g_mean_mag_error, phot_bp_mean_mag_error, phot_rp_mean_mag_error.
Note: source_id is stored float64 in the wdseq parquets (1.6e18-scale ids lose
low digits), so cones are by position, not by id; a returned source within
2 arcsec PM-propagated is the match. If the TAP pass fails, record
"not checked" and use the frozen fallback errors sigma_G = 0.01 mag,
sigma_BP = sigma_RP = 0.025 mag for every object (stated wherever used).
No other Gaia query is made. Results cached in work/muse_wdmass/results/.

## 4. Temperature, radius, and the stated mass–radius relation

Assumptions (all stated in every output; none fitted silently):
(a) Effective wavelengths (monochromatic approximation, passband width
    ignored): BP 532 nm, RP 797 nm, G 673 nm, F062 620 nm, F106 1060 nm,
    F158 1580 nm. Gaia magnitudes treated as AB-equivalent for colour
    purposes (zero-point mixing is a stated systematic, floor ~0.05 mag).
(b) Blackbody Planck colours: Teff_BPRP inverts the monochromatic AB
    BP-RP colour of a Planck function (grid 2500–40000 K, interpolated).
    Teff_GF158 inverts the G-F158 colour the same way (sensitivity only).
(c) Primary radius R_F158: from the observed F158 flux density
    f_nu = 3631 Jy * 10^(-0.4*m_f158) and R = d * sqrt(f_nu / (pi*B_nu(T,1.58um)))
    with T = Teff_BPRP. Secondary radius R_G: same formula with the G flux
    at 673 nm. R_F158_alt: same as R_F158 but with T = Teff_GF158.
(d) Theoretical mass–radius relation (stated formula, no literature model
    grid used): zero-temperature Nauenberg/Hamada-Salpeter-style manifest
        R_th(M) = 0.0112 R_sun * sqrt( (Mch/M)^(2/3) - (M/Mch)^(2/3) ),
        Mch = 1.44 M_sun, M in M_sun.
    Assumed composition: cold C/O degenerate core, no finite-temperature
    envelope inflation, no Coulomb corrections, no rotation/magnetic support.
    Known direction of the neglected physics: real WDs at fixed mass are
    larger (finite-T envelope), so masses inverted through this relation
    from a photometric radius are biased LOW, most at low mass / high Teff.
(e) Implied mass M_impl: numerical inversion of R_th(M) at M = R_F158
    (bisection on M in [0.05, 1.43]). DISCLOSED DEGENERACY: the point
    (M_impl, R_F158) lies on R_th BY CONSTRUCTION. No independent mass
    exists in these tables (no log g, no gravitational redshift, no orbit),
    so there is no independent M–R fit to claim. The non-tautological
    content is the scatter/consistency of the independent colour–flux
    routes (R_G vs R_F158, Teff_GF158 vs Teff_BPRP) and whether R_F158
    lands in the physical range at all (§5 iii). Figure captions and the
    draft must say this plainly.

## 5. Outlier definition (frozen)

Monte Carlo (frozen): 2000 draws per object, seed 20261213. Independent
Gaussian perturbations of parallax (truncated at >0 by rejection), m_f158,
G, BP, RP (errors from §3 or the fallback). Each draw recomputes Teff_BPRP,
R_F158, R_G, Teff_GF158, M_impl. Report medians and 16/84 percentiles.

An object is an OUTLIER (claimed as such) only if, in the MC distributions,
ANY of:
 (i)  |log10(R_F158/R_G)| > 3.5 * sigma_MC(log10(R_F158/R_G)) AND > 0.15 dex
 (ii) |log10(Teff_GF158/Teff_BPRP)| > 3.5 * sigma_MC(same) AND > 0.10 dex
 (iii) M_impl median outside [0.20, 1.30] M_sun, with the interval edge more
      than 3.5 sigma_MC(log10 M) away in log10 M.
(The dex floors prevent tiny formal errors from manufacturing outliers.)
Objects at >3 sigma without the floor are "watch", not outliers. Sigma_MC
from the draw scatter (robust, (84th-16th)/2).

Pixel rule (frozen, per task): wdseq pixel-checked the Gaia-supported
sample (A2: every unique Gaia-supported Tier-A passer; pixel_sample_*.csv,
pixel_*.csv). Cite that per object (checked/pass, checked/fail-growth,
not-checked). New pixel work ONLY if a claimed outlier lacks a wdseq pixel
check; if it cannot be done, the object stays an unvetted catalogue-level
outlier and is NOT claimed in the draft headline.

## 6. Controls (frozen)

1. Monte Carlo propagation (§5) — the error model; real scatter is compared
   against it, not asserted.
2. Scrambled-parallax control: shuffle parallaxes among deduped objects
   (seed 20261214, 200 shuffles), recompute R_F158/M_impl/M_F158 with all
   else fixed; report the control scatter of log10 R and of M_impl against
   the real scatter. A real sample tighter than scrambled is the control
   pass; if not, say so.
3. Duplicate-row control: rows removed by dedupe must give R_F158 within
   their combined errors of the kept row; disagreements listed.
4. Radius-route control: R_G vs R_F158 and Teff_GF158 vs Teff_BPRP over the
   sample (median offset, robust scatter vs MC expectation) — §5(i)/(ii).
5. Skydex: code/skydex/match.py cone (2 arcsec) for every claimed outlier
   (index built/refreshed per AGENTS_COMMON if stale); any match reported.
   All objects are Gaia-known WDs — novelty is the measurement only.

## 7. Reporting and draft (frozen)

Per-object table (work/muse_wdmass/results/): program, ra, dec, gaia id
(stored), tier (wdseq tier + parallax tier), parallax +/- err, d_pc,
G, M_G, m_f158, M_F158, BP-RP, G-F158, Teff_BPRP, Teff_GF158, R_F158
(+/- MC), R_G, R_F158_alt, M_impl (+/- MC), nn_parent_arcsec, wdseq pixel
status, outlier flags. Relation results: per field and combined (primary
T1+T2 headline; T3 sensitivity): n, median/IQR of R_F158 and M_impl,
robust scatter of log10(R_G/R_F158) vs MC expectation, scrambled-control
scatter, outlier/watch lists. Figure(s): R_obs vs M_impl with R_th curve
(caption states the tautology) and log10(R_G/R_F158) vs Teff_BPRP with MC
bands. Draft entry under skydex/muse_wdmass/ claiming a MEASUREMENT on
known Gaia WDs (never new WDs), with limits, failures and not-checked items;
staging script with the leftover-path grep written as
`if grep ...; then exit 1; fi`, proven by a planted bad file in a scratch
dry run; staging limits <=95 files / <4 MB / <=500 KB per file / <=150 KB
per image / short_description <=120 chars enforced by the staging script;
offline validator (scripts/check_finding.py --offline) exit recorded.
Amendments: dated, appended below, with what had already been seen.

## Amendments
- A1 — 2026-12-13 (before any measurement; after the first TAP canary attempt):
  gaiadr3.gaia_source has no phot_g/bp/rp_mean_mag_error columns (TAP 400
  "Unknown column", recorded in results/02_gaia_errors.out). The sec.3 TAP
  pass therefore fetches phot_g/bp/rp_mean_flux and phot_g/bp/rp_mean_flux_error
  and converts sigma_mag = 1.0857 * sigma_flux/flux. Canary, cone size,
  generic UA, sequential rule, match rule and fallback errors unchanged. No
  object quantity changed; no radius/mass had been computed yet.
- A2 — 2026-12-13 (AFTER the sec.5 measurement run; diagnostic amendment, frozen
  flags unchanged): the frozen absolute outlier tests (sec.5 i/ii) fire on most
  objects with the SAME sign (median log10(R_F158/R_G) = -0.13 dex,
  median log10(Teff_GF158/Teff_BPRP) = +0.21 dex over all 14), i.e. a
  sample-wide blackbody/monochromatic-passband/zero-point systematic dominates
  the absolute flags. The frozen flag columns are therefore reported verbatim
  and are NOT claimed as individual mass-radius outliers. As a clearly labelled
  post-freeze diagnostic only, deviations from the headline-primary sample
  medians of log10(R_F158/R_G) and log10(Teff_GF158/Teff_BPRP) are also computed
  (same MC sigmas); an object is flagged "relative standout" only if its
  deviation exceeds 3.5 sigma_MC AND 0.15 dex (logR) / 0.10 dex (logT) from the
  median. Relative standouts are reported with their physical caveats (hot-WD
  colour saturation, atmosphere vs blackbody) and are not claimed as
  mass-radius outliers unless they also satisfy sec.5(iii) (none do). What had
  been seen at amendment time: the full per-object table of step 03.
