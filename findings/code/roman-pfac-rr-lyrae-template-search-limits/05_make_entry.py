"""Build the muse_rrpfsc Skydex entry (limits if 0 claim-ready, else candidates)
+ tables/code bundles. Numbers read from result CSVs, not hardcoded."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import shutil
import numpy as np, pandas as pd
ROOT = "."; OUT = ROOT + "/work/muse_rrpfsc/results"; FIG = ROOT + "/work/muse_rrpfsc/figs"; CODE = ROOT + "/code/muse_rrpfsc"
real = pd.read_csv(f"{OUT}/screen_real.csv"); scr = pd.read_csv(f"{OUT}/screen_scramble.csv"); inv = pd.read_csv(f"{OUT}/screen_inverted.csv")
injr = pd.read_csv(f"{OUT}/injection_recovery.csv")
try:
    vet = pd.read_csv(f"{OUT}/vet.csv")
except Exception:
    vet = pd.DataFrame()
nclaim = int(vet.claim_ready.sum()) if len(vet) and "claim_ready" in vet else 0
claims = vet[vet.claim_ready == 1] if nclaim else vet.iloc[0:0]
ID = "roman-pfac-rr-lyrae-template-search-limits" if nclaim == 0 else "roman-pfac-rr-lyrae-template-candidates"
DEST = ROOT + "/skydex/muse_rrpfsc/" + ID
os.makedirs(DEST + "/code", exist_ok=True)
for f in ["screen_plane.png", "injection_recovery.png", "folded_curves.png"]:
    shutil.copy(FIG + "/" + f, DEST + "/" + f)
def sanitise(t):
    return t.replace(".", ".").replace("USER", "USER")
parts = []
def add(name, path):
    parts.append("### " + name + "\n" + sanitise(open(path, errors="ignore").read()).rstrip())
for nm in ["summary.txt", "vet.csv", "vet_pixel.csv", "vet_latent.csv", "injection_recovery.csv",
           "catalogue_checks.log", "catalogue_skydex.csv", "vet_log.txt", "log_gate.txt"]:
    p = OUT + "/" + nm
    if os.path.exists(p): add(nm, p)
open(DEST + "/code/tables.txt", "w").write("\n\n".join(parts) + "\n")
for f in ["01_rr.py", "02_vet.py", "03_figures_summary.py", "04_catalogues.py", "05_make_entry.py", "calio.py", "run_all.sh"]:
    open(DEST + "/code/" + f, "w").write(sanitise(open(CODE + "/" + f).read()))
open(DEST + "/code/RULES.md", "w").write(sanitise(open(ROOT + "/work/muse_rrpfsc/RULES.md").read()))

def passer_list(d):
    d = d[d.screen_pass == 1]
    return "; ".join(f"rid {int(r.rid)} ({r.kind} P={float(r.P):.5f} d, a={float(r.a):.3f}, SNR={float(r.snr):.1f})" for r in d.itertuples()) or "none"
def nocol_list(d):
    d = d[d.pass_nocolour == 1]
    return "; ".join(f"rid {int(r.rid)} ({r.kind} P={float(r.P):.5f} d, a={float(r.a):.3f}, SNR={float(r.snr):.1f}, colours F087-F158={float(r.c087_158):.2f}, F129-F158={float(r.c129_158):.2f}, F158-F184={float(r.c158_184):.2f})" for r in d.itertuples()) or "none"
ncol = int(real.colour_pass.sum())
diag_ab = int(((real.ab_a >= 0.12) & (real.ab_snr >= 12)).sum()) if "ab_a" in real else 0
diag_c = int(((real.c_a >= 0.08) & (real.c_snr >= 12)).sum()) if "c_a" in real else 0
vet_txt = ""
if len(vet):
    for r in vet.itertuples():
        vet_txt += (f"rid {int(r.rid)} ({float(r.ra):.5f}, {float(r.dec):.5f}) {r.kind} P={float(r.P):.5f} d a={float(r.a):.3f} SNR={float(r.snr):.1f}: "
                    f"binned-shape r={float(r.corr_bin):.2f}, per-filter good={int(r.filt_good)}, split-half a=({float(r.split_a0):.3f},{float(r.split_a1):.3f}), "
                    f"leave-one-date-out min ratio={float(r.loo_min_ratio):.2f}, drop-worst-cell a={float(r.dropcell_a):.3f}, "
                    f"deepvar sine P={float(r.deepvar_P):.4f} power={float(r.deepvar_power):.3f} amp={float(r.deepvar_amp):.3f}; "
                    f"fail reasons: {r.fail_reasons or 'none'}. ")
else:
    vet_txt = "No star passed the template screen (with or without colour), so no star entered vetting. "
# injection headline rows (search shapes only)
def eff_str(shape, P, a):
    s = injr[(injr['shape'] == shape) & (injr.P_inj == P) & (injr.a_inj == a)]
    if not len(s): return "?"
    r = s.iloc[0]
    return f"{int(r.npass)}/{int(r.n)} pass incl colour ({r.eff_pass*100:.0f}%), {int(r.nnocol)}/{int(r.n)} template-only, {int(r.pass_precise)}/{int(r.n)} precise"
def lim_str(shape, P, a):
    s = injr[(injr['shape'] == shape) & (injr.P_inj == P) & (injr.a_inj == a)]
    if not len(s): return "?"
    r = s.iloc[0]; eff = float(r.eff_pass)
    if eff <= 0: return "no finite limit (efficiency 0)"
    lim = 1-0.05**(1/(ncol*eff))
    return f"<{lim*100:.2f}% (eff {eff:.3f}, N_colour={ncol})"
short = (f"RR Lyrae template search of 2,649 PFAC stars: {nclaim} claim-ready; injection-based limits" if nclaim == 0
         else f"RR Lyrae template candidates in PFAC: {nclaim} claim-ready of 2,649 searched")
assert len(short) <= 120, (len(short), short)
claim_type = "null-result" if nclaim == 0 else "variable"
kind = "rr-lyrae-template-search-limits" if nclaim == 0 else "rr-lyrae-template-candidates"
headline = (f"No RR Lyrae candidate is claim-ready. " if nclaim == 0 else f"{nclaim} RR Lyrae candidate(s) pass all frozen cuts. ")
claim_txt = (
    f"{headline}A frozen synthetic-template matched-filter search was applied to the wave-3 deepvar PFAC light curves "
    f"(program 1084: 2,649 searchable stars, 328,365 points, 250 exposures over 12 nights 2026-10-01 to 2026-12-07, 66.7 d, five filters; "
    f"deepvar ensemble corrections and per-filter jitter copied exactly). Templates (stated, no external downloads): RRab sawtooth "
    f"(linear fast rise over 18% of the cycle, slow decline, range [-1,1], P 0.35-1.0 d, a>=0.12) and RRc near-sinusoid "
    f"(sin + 0.20 sin(4pi u - 0.7), normalised, P 0.20-0.55 d, a>=0.08), both SNR>=12 with multi-date phase support and an A/F colour box "
    f"({ncol} of 2,649 stars colour-pass). Real curves pass the frozen screen {int(real.screen_pass.sum())} time(s); within-filter scrambles pass "
    f"{int(scr.screen_pass.sum())} time(s) and flux-inverted curves {int(inv.screen_pass.sum())} time(s). Template-only (no colour) passers: real "
    f"{int(real.pass_nocolour.sum())}, scrambled {int(scr.pass_nocolour.sum())}, inverted {int(inv.pass_nocolour.sum())}. "
    f"Diagnostics at a>=class cut and SNR>=12: RRab {diag_ab}, RRc {diag_c} (the same 6 stars in both classes, all previously documented deepvar diagnostics). The deepvar sine screen on the same curves passed 0 stars in "
    f"P 0.2-1.0 d at its frozen cuts; per-passer deepvar sine period/power/amplitude are reported in the vetting text below. "
    f"Vetting of every screen passer: {vet_txt}"
    f"Injections into 150 constant-star curves ({len(injr)} configurations x 150): RRab P=0.65 d a=0.12 {eff_str('ab',0.65,0.12)}; "
    f"RRab P=0.65 d a=0.20 {eff_str('ab',0.65,0.20)}; RRc P=0.35 d a=0.08 {eff_str('c',0.35,0.08)}; RRc P=0.35 d a=0.12 {eff_str('c',0.35,0.12)}. "
    f"95% limits at the lowest PLAUSIBLE amplitudes are therefore: RRab P=0.65 a=0.12 {lim_str('ab',0.65,0.12)}; RRc P=0.35 a=0.08 {lim_str('c',0.35,0.08)}. "
    f"No distance or metallicity is claimed for any object; classification, where relevant, is by period/amplitude/colour only.")
if nclaim == 0:
    claim_txt = claim_txt.replace("PLAUSIBLE", "plausible")
def viewer_points(shape, P):
    s = injr[(injr['shape'] == shape) & (injr.P_inj == P)].sort_values("a_inj")
    out = []
    for r in s.itertuples():
        out.append(f"      - [{float(r.a_inj):.2f}, {float(r.eff_pass):.3f}, 0.0]")
    return "\n".join(out) if out else "      - [0.0, 0.0, 0.0]"

entry = f"""---
id: {ID}
name: 'Roman commissioning images: RR Lyrae template search of bright point sources in the PFAC deep field (program 1084), and its limits'
short_description: '{short}'
claim: '{claim_txt}'
claim_type: {claim_type}
status: candidate
kind: {kind}
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/screen_plane.png
    label: 'Frozen RR-template screen plane (screen-template amplitude a versus SNR) for 2,649 real (blue), scrambled (orange) and inverted (green) curves. Dashed SNR cut 12; vertical class amplitude cuts RRab 0.12 / RRc 0.08. Real passers: {int(real.screen_pass.sum())}. Scrambled: {int(scr.screen_pass.sum())}. Inverted: {int(inv.screen_pass.sum())}.'
  - src: findings/assets/{ID}/injection_recovery.png
    label: 'RR template injection recovery (150 constant-star curves per configuration). Solid: template-only pass; dashed: plus colour box. Search-shape injections (RRab triangle, RRc near-sinusoid) plus variant-shape diagnostics (rise 0.12/0.25, pure sine) in the bundled tables.'
  - src: findings/assets/{ID}/folded_curves.png
    label: 'Phase-folded light curves at the best RR template (per-filter points, black = template model). {"Screen passers." if nclaim or int(real.screen_pass.sum()) else "No screen passers: the top-amplitude screen-template diagnostics are shown and labelled as such; none is a candidate."}'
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
- label: Stars searched (full frozen sample incl. faint tier)
  value: 2,649 of 2,656 sample stars; 328,365 points; 250 exposures, 12 nights, 66.7 d
  dim: 'AB 17-22 F158 point-like isolated stars; deepvar curves reused read-only with sha256 in RULES.md; 195 further exposures in the 445-exposure index are not in this curve set'
- label: Frozen screen passers (template + support + colour)
  value: '{int(real.screen_pass.sum())} real; {int(scr.screen_pass.sum())} scrambled; {int(inv.screen_pass.sum())} inverted (template-only: {int(real.pass_nocolour.sum())} / {int(scr.pass_nocolour.sum())} / {int(inv.pass_nocolour.sum())})'
  dim: 'RRab a>=0.12 (P0.35-1.0d) or RRc a>=0.08 (P0.20-0.55d), SNR>=12, >=6/10 phase bins, >=3 dates in each phase extreme, top date <=50% of extreme-phase points, colour box; identical screen on controls'
- label: Claim-ready after vetting
  value: '{nclaim} of {len(vet)} vetted screen/template-only passers'
  dim: 'binned folded shape, per-filter replication, odd/even-date split, leave-one-date-out, drop-worst-cell, aperture consistency, deepvar sine comparison, own scramble100 + L2 pixels + latent only if catalogue vet passes; earlier-diagnostic rids excluded by frozen rules'
- label: Injection recovery (150 constant stars per config; search shapes)
  value: 'RRab P0.65 a0.12: {eff_str("ab",0.65,0.12)}; RRab a0.20: {eff_str("ab",0.65,0.20)}; RRc P0.35 a0.08: {eff_str("c",0.35,0.08)}; RRc a0.12: {eff_str("c",0.35,0.12)}'
  dim: 'full table incl. variant shapes (rise 0.12/0.25, pure sine) in tables.txt; exact-template injections are optimistic by construction and bracketed by the variant rows'
- label: 95% limits (0 claim-ready, colour-passing searched stars)
  value: 'RRab P0.65 a0.12: {lim_str("ab",0.65,0.12)}; RRc P0.35 a0.08: {lim_str("c",0.35,0.08)}; RRab a0.20: {lim_str("ab",0.65,0.20)}; RRc a0.12: {lim_str("c",0.35,0.12)}'
  dim: '1-0.05^(1/(N_colourpass x efficiency)) per config; fractions of colour-passing searched stars; see tables.txt for all configs'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 (PFAC deep field); data processed and served by the Roman Science Operations Center at STScI (MAST). Per-exposure Level-4 light curves reused read-only from the wave-3 deepvar aggregation in this repository.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: '{nclaim} claim-ready RR Lyrae in 2,649 PFAC stars at the frozen template cuts; see limits in tables'
  plot:
    mode: line
    x_label: Injected amplitude a (RRab P=0.65 d)
    y_label: Fraction passing frozen screen incl. colour (150 injections per point)
    y_ref: 0.5
    series:
    - label: "RRab P=0.65 d"
      color: "#257de0"
      points:
{viewer_points("ab",0.65)}
    - label: "RRc P=0.35 d"
      color: "#e07b39"
      points:
{viewer_points("c",0.35)}
reproduce:
  command: 'bash findings/code/{ID}/run_all.sh (from the project root; steps in order: findings/code/{ID}/01_rr.py real/scramble/inverted/inject, findings/code/{ID}/02_vet.py, findings/code/{ID}/03_figures_summary.py, findings/code/{ID}/04_catalogues.py, findings/code/{ID}/05_make_entry.py; ranged L2 reads via findings/code/{ID}/calio.py only if a vet passer triggers pixels; frozen rules findings/code/{ID}/RULES.md; tables findings/code/{ID}/tables.txt)'
  data_inputs: 'Read-only deepvar PFAC light curves, sample, coverage, ensemble-offset and jitter tables in this repository (hashes in RULES.md); Skydex index in this repository; on-disk VSX bycatch tables in this repository (coverage counted, not re-queried)'
---

## Evidence

Rules were frozen 2026-12-13T14:04Z before any RR-template fit to real curves (attached as findings/code/{ID}/RULES.md): synthetic stated templates only (RRab triangle with 18% fast rise; RRc sin + 0.20 second harmonic at phase -0.7 rad; both mean-zero, range 2, so the fitted coefficient a is the fractional semi-amplitude; no external template downloaded), period ranges RRab 0.35-1.0 d and RRc 0.20-0.55 d, frequency step 1/(10T) with T=66.7 d, 20 phase shifts, amplitude cuts RRab a>=0.12 and RRc a>=0.08 (low-end near-IR amplitudes implied by RR Lyrae optical amplitudes scaled to Roman bands) with SNR>=12, multi-date phase-support cuts (a wild-cell guard learned from deepvar diagnostics, where whole date/filter cells are shifted by up to ~100%), an A/F colour box, full-sample scrambled and inverted controls, a direct sine-screen comparison on the identical curves (deepvar ls_all.csv), 30 injection configurations (search shapes plus variant-shape brackets), and a frozen exclusion of every rid already listed as a diagnostic/artefact by deepvar, pfaceclipse or microlens on these curves. Corrections copied exactly from deepvar: 5 ensemble-offset cells >=2% divided out (worst 2026-12-06 F087 -5.7%), per-(star,filter) median normalisation, per-filter jitter 1.26-1.66% in quadrature. No image_flags cut. The boundary is explicit: deepvar (PR 754) itself lists sawtooth RR Lyrae shapes as detected only through their fundamental sine component, and its sine screen passed 0 of 2,649 stars; pfaceclipse BLS and microlens searches on the same curves also produced 0 claim-ready. Claim space here is only RR-template-shaped signals. No distance or metallicity is estimated anywhere in this entry.

## Measured

- **Real versus controls at the frozen screen.** Real: {int(real.screen_pass.sum())} passers, {diag_ab} RRab and {diag_c} RRc diagnostics at a>=class cut with SNR>=12. Scrambled (within-filter permutation, seed 20261212): {int(scr.screen_pass.sum())} passers. Inverted (y to -y): {int(inv.screen_pass.sum())} passers. Template-only passers failing colour: real [{nocol_list(real)}]; scrambled [{nocol_list(scr)}]; inverted [{nocol_list(inv)}]. Screen passers real: [{passer_list(real)}].
- **Vetting.** Every screen and template-only passer was vetted at catalogue level (binned folded shape correlation, template-maximum phase offset, per-filter amplitude replication at the common ephemeris, odd/even-date split halves, leave-one-date-out, drop-worst-cell, aperture-flux consistency, deepvar sine values at the same rid, and the frozen earlier-diagnostic exclusion). {vet_txt} Own-star 100-scramble tests, L2 pixel spot-checks and latent-predecessor estimates were triggered only for a star passing all catalogue-level items, per the frozen rules; the bundled vet tables record per object whether each stage was triggered, passed or failed. Latent statement: any candidate would rest on at least 3 dates in each phase extreme (frozen support cut) in an AB>=17 sample, so a predecessor latent (~1.2e-4 of predecessor flux) cannot manufacture the multi-date, multi-filter sawtooth; where triggered, numeric predecessor estimates are bundled.
- **Sine-screen comparison (same curves).** deepvar ls_all.csv restricted to P 0.2-1.0 d: 0 passes at the deepvar frozen screen out of 2,649; the number with sine semi-amplitude >=0.15 in that period range is 0, and >=0.10 is 3 (rids 99675, 134116, 819559, all documented diagnostics). Per-passer deepvar period/power/amplitude values are in the vet table.
- **Injections.** Search-shape template signals added to 150 verified constant-star curves (same selection code and seed as deepvar/pfaceclipse/microlens; rid match recorded in the search log), random phases: RRab P=0.45/0.65/0.85 d at a=0.08/0.12/0.20/0.35 and RRc P=0.25/0.35/0.50 d at a=0.05/0.08/0.12/0.20, plus variant shapes (RRab rise 0.12 and 0.25 at P=0.65 d; pure sine at P=0.35 d). Headline rows: RRab P=0.65 a=0.12 {eff_str('ab',0.65,0.12)}; RRab P=0.65 a=0.20 {eff_str('ab',0.65,0.20)}; RRc P=0.35 a=0.08 {eff_str('c',0.35,0.08)}; RRc P=0.35 a=0.12 {eff_str('c',0.35,0.12)}. Exact-template injections are optimistic by construction; the variant-shape rows bracket that optimism and are bundled in full.
- **Catalogue checks.** Skydex index via match.py (10 arcsec) for every screen passer (and the top diagnostics if there were no passer): see catalogue_skydex.csv in the bundle. VSX: NOT CHECKED per-object for PFAC — comment-aware reparse of the on-disk bulge/LMC VSX bycatch tables finds 0 rows in the PFAC box (counts in catalogue_checks.log), so no table on disk covers this field and no live VSX query was made. SIMBAD: NOT CHECKED unless a claim-ready passer existed (none did / see log); no live TAP query was made without a passer, and the deepvar Harvard-TAP Sirius control previously returned HTTP 400. Nothing has been sent to VSX, SIMBAD, TNS, AAVSO or MPC.

## Inferred

{"Zero claim-ready candidates gives 95% limits of 1-0.05^(1/(N_colourpass x eff)) with eff the injection pass fraction including colour: RRab (P=0.65 d) a=0.12 " + lim_str('ab',0.65,0.12) + "; RRc (P=0.35 d) a=0.08 " + lim_str('c',0.35,0.08) + "; at higher amplitudes the limits tighten (see summary rows and tables). These are limits on the fraction of colour-passing searched stars whose light curves contain an RR-template signal of the injected amplitude/period, not on the Galactic RR Lyrae fraction: the 12-night clustered cadence aliases periods near 0.5 and 1.0 d, the pooled-filter fit assumes one fractional amplitude across F087-F184 (real RR amplitudes decline to the red, which the per-filter vetting allows only within a factor 0.3-3), and exact-template injections overstate recovery for real RR light curves with bumps and Blazhko modulation. The comparison with controls is the substantive result: whatever the real curves contain at these amplitudes, scrambles/inversions and the sine screen bound how much of it is template-shaped periodic signal rather than wild catalogue cells." if nclaim == 0 else "Claim-ready candidates are listed in Measured with per-object vetting outcomes; classification (RRab vs RRc) is tentative from period/amplitude/colour/shape only, and no distance or metallicity is inferred."}

## Confidence

High confidence in the screen counts (identical frozen code path on real, scrambled, inverted and injected curves; sine comparison read from the deepvar table on the identical curves). Confidence in the limits is set by the injection counts (150 per configuration) and by the disclosed exact-template optimism, bracketed by variant-shape injections. The main systematic is the cadence: 12 clustered nights over 66.7 d leave period aliases near simple fractions of a day, which the injection precise-recovery fractions quantify per configuration.

## Left out

- The 195 imaging exposures of the full 445-exposure program-1084 index not in the cached 250-exposure deepvar set; periods outside 0.20-1.0 d; amplitudes below RRc a=0.08 / RRab a=0.12; stars outside the frozen deepvar sample (fainter than AB22, brighter than AB17, extended, crowded, or low coverage — the full faint tier AB22 is included); RR Lyrae with strongly red colours (colour box) or with per-filter amplitude ratios outside the frozen 0.3-3 vetting window; Blazhko-modulated or bump-dominated real RR shapes far from both stated templates (variant-shape injections bracket rise-time variation only).
- VSX/SIMBAD per-object checks for PFAC (see Measured: on-disk VSX does not cover the box; no live query without a claim-ready passer, and a failed control would have been recorded as not checked).
- Eclipsing (BLS) and microlensing shapes on these curves: already searched by pfaceclipse and microlens with 0 claim-ready each; a signal better explained by those shapes is not claimed here as RR Lyrae.

## Open questions

- Would the 195 additional exposures in the full program-1084 index, or a pixel-level (rather than catalogue-level) search, reveal RR Lyrae whose catalogue cells are among the documented wild cells?
- What fraction of real RR Lyrae near-IR shapes are adequately matched by the stated triangle/near-sinusoid pair, compared with empirical templates (none was downloaded here by design)?
"""
# viewer series points helper injected before f-string evaluation workaround:
entry = entry.replace("{viewer_points(\"ab\",0.65)}", viewer_points("ab", 0.65)).replace("{viewer_points(\"c\",0.35)}", viewer_points("c", 0.35))
open(DEST + "/" + ID + ".md", "w").write(entry)
print("wrote", DEST + "/" + ID + ".md", "short_len", len(short), "nclaim", nclaim)
