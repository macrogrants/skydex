import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import numpy as np, pandas as pd
ID="roman-pfac-mira-long-period-red-variable-search-limits"
S=f"skydex/muse_miradeep/{ID}"; os.makedirs(S,exist_ok=True)
res=pd.read_csv("work/muse_miradeep/results/search_all.csv"); scr=pd.read_csv("work/muse_miradeep/results/scrambles.csv")
inj=pd.read_csv("work/muse_miradeep/results/injections.csv"); vet=pd.read_csv("work/muse_miradeep/results/vet_passers.csv")
freq=np.load("work/muse_miradeep/results/freq_grid.npy")
red=res[res.red_primary]
def fg(x): return f"{x:.3f}"
# tables.txt bundle
lines=[]
lines.append("### summary.txt\n"+open("work/muse_miradeep/results/summary.txt").read())
lines.append("### injections_by_config.csv\n"+inj.groupby(["kind","P_inj","A_inj"]).agg(pass_rate=("screen_pass","mean"),n=("screen_pass","size"),period_precise20=("period_precise20","mean")).round(3).to_string())
lines.append("### vet_passers.csv (8 top red diagnostics; all screen_pass=0)\n"+vet[["rid","P_best","power","amp","dchi2_lin","dchi2_quad","slope_span","p_scramble_power","p_scramble_dchi2","flag_P","unc_P","dropcell","aper_ratio_diff"]].round(4).to_string(index=False))
lines.append("### catalogue_checks.log\n"+open("work/muse_miradeep/results/catalogue_checks.log").read())
lines.append(f"### counts\nsearched_all={len(res)} red_primary={int(res.red_primary.sum())} red_very={int(res.red_very.sum())} red_broad={int(res.red_broad.sum())} nfreq={len(freq)}\nscrambles={len(scr)} passes={int(scr.screen_pass.sum())}")
open(f"{S}/tables.txt","w").write("\n".join(lines)+"\n")

entry=f"""---
id: {ID}
name: 'Roman commissioning images: long-period red-variable (Mira) search in the PFAC deep field (program 1084), and its limits'
short_description: 'No >30 d red variable >=20% among 85 red PFAC stars (2,649 searched); limits stated'
claim: 'A frozen long-period search (periods 30 to 150 d, plus linear and quadratic trend tests against a constant) was applied to the wave-3 deepvar per-exposure Level-4 light curves of all 2,649 searchable bright point sources in the PFAC deep field (program 1084; 250 exposures, 12 nights, 2026-10-01 to 2026-12-07, 66.7 d span, five filters), reusing the deepvar ensemble-offset corrections and per-filter jitter verbatim. The claim sample is the red primary subset defined before the search by master-catalogue colours F087-F158 >= 0.80 mag and F129-F158 >= 0.10 mag (85 searched stars). No star passes the frozen screen on any route (Lomb-Scargle power >= 0.30 with Baluev FAP <= 1e-4, sampled semi-amplitude >= 0.15 and amplitude significance >= 6; or a linear trend of at least 30 per cent over the span with delta-chi2 >= 35; or a quadratic range >= 0.30 with delta-chi2 >= 45), in the red primary sample or in the full 2,649. The largest long-period semi-amplitude among the 85 red stars is 0.028 (2.8 per cent) and the largest absolute linear change over the span is 5.0 per cent, more than a factor of five below the screen amplitude cut. Within-filter time scrambles through the identical screen give 0 passes in 9,392 trials (1,700 red-primary scrambles). Injected sinusoids of semi-amplitude 0.20 are recovered by the identical screen in 77 to 99 per cent of trials (period dependent; 100 per cent at semi-amplitude 0.40), linear trends of 40 per cent or more in 100 per cent of trials, and a 0.40-range quadratic arc in 98.7 per cent. With zero events, the 95 per cent upper limit on the fraction of red-primary stars with a >30 d sinusoid of semi-amplitude at least 0.20 is 4.6 per cent (conservative minimum injection efficiency 0.773 at P=120 d), and on the fraction with a linear trend of at least 40 per cent over the span is 3.5 per cent. Periods longer than the 66.7 d baseline are trend segments, not established cycles. No candidate is claimed.'
claim_type: null-result
status: candidate
kind: long-period-red-variable-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/screen_plane.png
    label: 'Frozen long-period screen plane: sampled semi-amplitude versus 30-150 d Lomb-Scargle power for all 2,649 searched stars (blue), the 85 red-primary stars (orange) and 9,392 within-filter scrambles (green). Red dashed lines are the frozen cuts; nothing passes. The largest red amplitude is 0.028.'
  - src: findings/assets/{ID}/diagnostic_trends.png
    label: 'Light-curve trend panels for the eight top red-primary diagnostics (highest Lomb-Scargle power and largest linear delta-chi2). All are flat within a few per cent, with at most isolated outlier points; amplitudes are 0.011 to 0.028, a factor of five or more below the frozen screen cut. None is a Mira candidate.'
  - src: findings/assets/{ID}/injection_recovery.png
    label: 'Injection recovery through the identical frozen screen (150 constant-ensemble curves per sinusoid configuration). Left: sinusoids pass in 0 per cent at semi-amplitude 0.10 (by construction of the 0.15 cut), 77 to 99 per cent at 0.20 depending on period, and 100 per cent at 0.40. Right: linear trends pass in 0 per cent at 20 per cent total change (by construction) and 100 per cent at 40 and 80 per cent; a 0.40-range quadratic arc passes in 98.7 per cent.'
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
- Roman WFI program 1084 (PFAC deep field)
summary_rows:
- label: Stars searched
  value: '2,649 deepvar searchable stars; red primary sample 85 (very red 89, broad red 320)'
  dim: 'AB 17-22 in F158, point-like, isolated (deepvar frozen sample); red cut F087-F158 >=0.80 and F129-F158 >=0.10 mag, frozen before the search'
- label: Epochs and baseline
  value: '250 exposures, 12 nights 2026-10-01 to 2026-12-07, 66.7 d; F087/F106/F129/F158/F184'
  dim: 'periods above ~67 d are measured only as a trend segment within one baseline'
- label: Screen passers (frozen cuts)
  value: '0 real (red primary and full sample, all routes); 0 of 9,392 scrambles'
  dim: 'LS grid 30-150 d ({len(freq)} frequencies, step 1/(20T)); plus linear/quadratic trend tests vs constant with deepvar jitter'
- label: Largest red-primary signals
  value: 'semi-amplitude 0.028; |linear change| 0.050; quadratic range 0.059'
  dim: 'rid 890027 (power 0.659 at the 150 d grid edge, amplitude 0.028, slope -0.050 over the span) is a few-per-cent systematic, not a Mira amplitude'
- label: Injection recovery
  value: 'sine A=0.20: 93-99% (P=35-80 d), 77% (P=120 d); A=0.40: 100%; linear >=0.40: 100%; quad arc 0.4: 98.7%'
  dim: '150 constant-ensemble curves per sinusoid configuration; A=0.10 and trend 0.20 pass in 0% only because of the frozen amplitude cuts'
- label: 95% limits (red primary, searched sample only)
  value: 'sine A>=0.20 fraction <4.6%; linear trend >=40% fraction <3.5%'
  dim: '0 events, Poisson 3.0/(85 x efficiency); the small red sample makes these limits weak by necessity, and they are scoped to the searched stars only'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 (PFAC deep field); data processed and served by the Roman Science Operations Center at STScI (MAST). Per-exposure Level-4 light curves reused read-only from the wave-3 deepvar aggregation in this repository.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No >30 d red variable A>=20% in 85 red PFAC stars; 2,649 searched, 0 passers
  plot:
    mode: line
    x_label: Injected fractional semi-amplitude (sinusoid)
    y_label: Fraction passing the frozen screen (150 curves per period)
    y_ref: 0.5
    series:
    - label: "Sinusoid P=50 d"
      color: "#257de0"
      points:
      - [0.10, 0.0, 0.0]
      - [0.20, 0.933, 0.0]
      - [0.40, 1.0, 0.0]
    - label: "Sinusoid P=120 d"
      color: "#e07b39"
      points:
      - [0.10, 0.0, 0.0]
      - [0.20, 0.773, 0.0]
      - [0.40, 1.0, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the red sample, long-period search, scrambles, injections, vetting, figures and this entry from the read-only deepvar light curves named there.'
  data_inputs: 'Read-only wave-3 deepvar per-exposure Level-4 light curves, sample, ensemble offsets and jitter (program 1084 p00 aggregation) in this repository; Skydex index in this repository'
---

## Evidence

Rules were frozen in a dated file before any long-period or trend statistic was computed (attached), including the red colour cuts, the 30-150 d grid, the trend tests, the screen, the vetting replication/scramble/flag/ensemble/wild-cell rules, the pixel and latent triggers, and the control/injection plan. The light curves, ensemble offsets and jitter are reused read-only from the wave-3 deepvar search of the same field (which searched periods 0.15-30 d and found no passers; published locally as a limits entry): per-(date,filter) ensemble corrections applied only to the five cells with |offset| >= 2 per cent (maximum -5.7 per cent, none excluded), and per-filter jitter of 1.26-1.66 per cent added in quadrature to the catalogue errors. The red primary sample is defined from the deepvar master median fluxes by F087-F158 >= 0.80 mag and F129-F158 >= 0.10 mag with all fluxes finite, on top of the deepvar frozen sample cuts (F158 AB 17-22, point-like, isolated by >=1.5 arcsec, edge and coverage cuts). That gives 85 of the 2,649 searchable stars (89 very red at F087-F158 >= 1.0; 320 broad red at F087-F158 >= 0.80, both reported as sensitivity tiers only). The long-period search itself was run on all 2,649 stars, so the full-sample pass rate is also the constant-ensemble control rate.

## Measured

- **Search.** Weighted Lomb-Scargle (astropy, fit_mean) on the pooled filter-normalised series over a 30-150 d grid ({len(freq)} frequencies, step 1/(20 x 66.7 d)), with the semi-amplitude evaluated at each star's sampled times, plus weighted linear and quadratic trend fits against a constant using the jitter-inflated errors. Frozen screen (either route): LS power >= 0.30, Baluev FAP <= 1e-4, semi-amplitude >= 0.15, amplitude significance >= 6; or linear delta-chi2 >= 35 with at least 30 per cent change over the span at >=6 sigma; or quadratic delta-chi2 >= 45 with range >= 0.30. Result: **0 of 2,649 pass on any route, and 0 of 85 red-primary stars pass**. The largest red-primary semi-amplitude is 0.028 (rid 890027, power 0.659 at the 150 d grid edge, linear change -0.050 over the span, delta-chi2 159): a statistically significant but astrophysically tiny few-per-cent drift, more than a factor of five below the amplitude cut. The largest absolute red linear change is 0.050 and the largest red quadratic range is 0.059. In the full sample the largest semi-amplitude is 0.242 (rid 72628, a non-red deepvar diagnostic with power 0.287 at the 30.4 d grid edge; it fails the screen, as in deepvar, where its folded curve is isolated low points rather than a waveform). Trend panels for the eight top red diagnostics (figure 2, viewed) show flat light curves within a few per cent apart from isolated outlier points (e.g. rid 142595 and rid 72459 have single early points at -40 to -60 per cent); none shows a Mira-like rise and fall.
- **Vetting of diagnostics.** Because no red star passes the screen, the claim-ready vetting pool is empty. As an audit, the eight top red diagnostics (top five by power, top five by linear delta-chi2) were run through the frozen vetting machinery anyway: 200 within-filter scrambles each, bit-30/bit-0-excluded rerun, uncorrected-flux rerun, most-deviant-cell drop, subgroup (blue/red-filter and odd/even-date) slopes, and bright/faint aperture ratios. Several have scramble p = 0.005 for power or delta-chi2 (shuffling destroys the real few-per-cent systematics) but all have amplitudes 0.011-0.028 and slopes at most 0.050 over the span, so they fail the frozen amplitude gate by a large factor; aperture ratios agree between bright and faint halves to within 3 per cent for all eight. The pixel spot-check and latent-predecessor triggers therefore do not fire: no claim in this entry rests on a single visit or date, so the adapted latent test (code/transients2/21_latent_check.py form) is not required here, and the sample is AB >= 17 by construction, making self-latents numerically negligible (about 1e-4 of a median flux).
- **Controls.** (a) Scrambles through the identical screen: red-primary stars x20 plus all other searchable stars x3 within-filter time scrambles = 9,392 trials, **0 passes** (maximum scramble semi-amplitude 0.116, maximum power 0.589; no scramble reaches the joint amplitude-plus-power/trend screen). The real pass count (0) therefore equals the control pass count (0) at every frozen cut. (b) Constant ensemble: the real full-sample screen rate is 0 of 2,649. (c) Injections into 150 constant-ensemble curves (dy_tot constant chi2/dof < 2; 2,298 of 2,649 stars qualify) with their real times, errors and filters: sinusoids at P = 35/50/80/120 d pass in 0 per cent at semi-amplitude 0.10 (by construction of the 0.15 cut; the correct period within 20 per cent is still recovered in 92-100 per cent of trials at P <= 80 d and 65 per cent at 120 d), in 94.7/93.3/99.3/77.3 per cent at semi-amplitude 0.20, and in 100 per cent at 0.40; linear trends pass in 0 per cent at 20 per cent total change (by construction) and 100 per cent at 40 and 80 per cent; a 0.40-range quadratic arc passes in 98.7 per cent.
- **Catalogue checks.** Skydex index via match.py for the eight vet diagnostics: **0 matches within 10 arcsec**; within 60 arcsec there are 45 table rows in 10 findings, all unrelated neighbouring-source rows (T-dwarf, transient, TDE and grism tables at 18-60 arcsec separations), none at the diagnostic positions. SIMBAD: **not checked** — the Harvard TAP mirror control cone (1 degree at the field centre, which must return rows) failed with HTTP 400, so no SIMBAD cone was trusted. VSX: **not checked** — the on-disk VSX bycatch tables (bulge and LMC fields) contain zero rows in the PFAC box (RA 260-268, Dec 71-75), and a VizieR TAP control query for a known VSX star failed with HTTP 404. Nothing has been submitted to SIMBAD, VSX or any other index.

## Inferred

Within the searched red-primary sample, the fraction of stars with a >30 d sinusoidal variable of fractional semi-amplitude at least 0.20 is below 4.6 per cent at 95 per cent confidence (0 events in 85 stars; Poisson upper limit 3.0 expected events divided by the conservative minimum injection efficiency 0.773, at P = 120 d). For a linear trend of at least 40 per cent over the 66.7 d span the corresponding limit is below 3.5 per cent (efficiency 1.00 in injections). These are necessarily weak limits, driven by the small red sample (85 stars): the same search on all 2,649 stars gives a contextual limit below 0.15 per cent for the same sinusoid definition, but most of those stars are not red and are not Mira candidates a priori. The result rules out large-amplitude (>~20 per cent semi-amplitude in the pooled Roman bands) long-period variability in the searched red stars over this baseline; it does not rule out smaller-amplitude long-period variables (semi-amplitude 0.10 injections give 0 per cent screen recovery by construction of the frozen cut, even though the period is usually still the best peak at P <= 80 d), variables whose period is much longer than the baseline and which appear only as a small trend segment within 5 per cent over 66.7 d, or red variables outside the deepvar frozen sample (fainter than AB 22, brighter than AB 17, extended, crowded, or with insufficient coverage). Periods above about 67 d cannot be established as cycles from a 66.7 d baseline; the 120 d injections already show the efficiency falling to 77 per cent at semi-amplitude 0.20.

## Confidence

High confidence in the negative result at the stated amplitude: the screen is demonstrably complete for semi-amplitudes >= 0.40 at all tested periods and for >= 0.20 at least 77 per cent of the time, the scrambles return zero passers in 9,392 trials, and the largest red signal in the real data is a factor of five below the amplitude cut, so the null does not hinge on a near-threshold call. Confidence is deliberately not claimed for semi-amplitudes near 0.10, where the frozen cut makes recovery zero by construction, nor for periods well above the baseline. Analytic Baluev FAPs are not trusted at these low frequencies (several real red stars have FAP << 1e-4 at amplitudes of 2-3 per cent); all conclusions rest on the amplitude/trend cuts plus scrambles and injections through the identical code.

## Left out

- The 195 imaging exposures of the full 445-exposure program-1084 index that are not in the deepvar cached 250-exposure set (mostly F158/F184 interleaved in the same visits): they are outside the reused light-curve product and would lengthen per-star coverage, though not the date span materially.
- Stars outside the red primary sample and outside the deepvar frozen sample (see Inferred). Red but extended or crowded sources, and stars whose F087 flux is missing (5 frozen-sample stars lack a finite F087 colour and cannot be classified red here), are not claimed or excluded by this entry beyond the stated tiers.
- Per-filter amplitude differences: the primary statistic pools filter-normalised fluxes (as deepvar did). A variable whose amplitude is large in F087 but small in F158/F184 would be diluted in the pooled series; the worst case is bounded by the subgroup slopes in the vetting audit, but a dedicated per-filter-amplitude search was outside the frozen rules.
- Catalogue-level truncation: the reused light curves keep points with S/N >= 3 and flux within 1 arcsec of the master position. A deep Mira minimum that drops a star below detection in the bluer filters would be truncated in the pooled series; the red filters (where a Mira is brightest) are far less affected.
- SIMBAD and VSX were not checked successfully (see Measured); a diagnostic star that is in fact a catalogue variable would be flagged known only after a working cone service is available. Pixel verification was not run because no star passed the frozen screen to trigger it; no claim here rests on pixels or on a single visit.

## Open questions

- How many genuine cool giants does the PFAC line of sight contain at AB 17-22? The red primary sample (85 stars, top ~3 per cent of the colour distribution on two colours jointly) is dominated by reddened compact galaxies candidates and foreground dwarfs rather than confirmed giants; spectroscopic or parallax confirmation of the red sample would sharpen any future Mira census.
- What produces the few-per-cent time-correlated drifts that give several red stars Lomb-Scargle power above 0.30 at 100-150 d (e.g. rid 890027, power 0.659, slope -5.0 per cent over the span)? If per-visit flux scales could be reconciled below 1 per cent, a lower-amplitude long-period search (semi-amplitude 0.05-0.10) on the same curves would become meaningful, at the cost of the scramble systematics floor documented here.
- Would adding the 195 missing program-1084 exposures and a per-filter amplitude model recover the 0.10-amplitude injections that the pooled frozen cut rejects, without raising the scramble rate? The injections here predict the period is usually still recoverable at P <= 80 d even when the screen rejects the star.
"""
open(f"{S}/{ID}.md","w").write(entry)
import shutil
for fn in ["screen_plane.png","diagnostic_trends.png","injection_recovery.png"]:
    shutil.copy(f"work/muse_miradeep/figs/{fn}",f"{S}/{fn}")
print(f"wrote {S}/{ID}.md and tables.txt; nfreq={len(freq)}")
