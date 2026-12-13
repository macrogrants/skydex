# muse_rrpfsc RULES — frozen 2026-12-13T14:04Z, BEFORE any RR-template fit to real curves

Search: RR Lyrae template search in PFAC (program 1084) deepvar light curves
(periods 0.2-1.0 d, sawtooth template, amplitude/colour cuts) — RRab/RRc
candidates potentially missed by the generic sine (Lomb-Scargle) screen of
muse_deepvar (PR 754). This is a follow-up method search on the identical
curves, not a re-run of the sine screen.

Disclosure of what was seen before freezing: the deepvar HANDOFF/RULES/
summary/ls_all.csv aggregate results and the pfaceclipse/microlens HANDOFFs
(no RR-template fit to any real curve had been run; no template survivor had
been seen), the frozen-sample colour percentiles (inventory only, section 3),
and the deepvar diagnostic rid list (section 6). Amplitude/period/colour cuts
below are stated from RR Lyrae properties and from the deepvar noise scale,
fixed before the template search.

Machine rules (task brief, wave 9): **max 1 computing worker**, start it only
while 1-minute load < 35 (re-checked before launch), keep 1 core on kurn free,
`nice -n 19 ionice -c3`, OMP/OPENBLAS/MKL/NUMEXPR threads = 1 set before
numpy/scipy import, no process above ~20 GB. Folders ONLY: code/muse_rrpfsc/,
work/muse_rrpfsc/, skydex/muse_rrpfsc/. Read-only reuse of deepvar /
pfaceclipse / microlens outputs; never edit them. No git/PRs/submissions;
nothing sent to VSX/SIMBAD/TNS/AAVSO/GCN.

## 1. Exact curve set reused (provenance, verified 2026-12-13)

Read-only inputs from work/muse_deepvar/results/ (sha256 recomputed before
freezing, identical to the hashes recorded in muse_pfaceclipse RULES):
- lightcurves.parquet 1eca35e29a93fa9b3483677be80c89cd42aad946d9919b74cb0a7d71de610a8d
  (328,365 points; 2,656 rids; columns rid,ra,dec,ie,exp,date,mjd,filt,epoch,
  det,x_psf,y_psf,flux,err,sn,aper02,aper02_err,image_flags,psf_flags,sep)
- sample.csv 7e5f1ebd33a44e3c4929ca8a9f739a560ecd3e41ce2eab7346433205736200f5
  (2,656 stars; median fluxes f_f087..f_f184, nrow per filter)
- lc_coverage.csv b93d6734c834aed0dab70c3f5cb98f3fe502d88c8d3fcec149e83fcb449c9d71
  (2,649 searchable == True)
- ensemble_offsets.csv 7456f6c1195192e928f47913499750099e665b92aadd9b429127c9436d6b11ce
- jitter.csv 8cbe20fcb6c8e4534214b6a20a860f4adc4ee5cae296aeb62a56a7b310d7b3c6
  (F087 0.01660, F106 0.01632, F129 0.01466, F158 0.01465, F184 0.01259)
- ls_all.csv 5a288c52a6f232953f5ec45fdd12d05bc8d990f62e75b7b408e8049cf014a207
  (deepvar sine screen on the identical curves; sine-screen comparison set)
Deepvar facts (not re-derived): 250 exposures, 12 nights 2026-10-01..12-07,
filters F087-F184, MJD 61314.33-61381.06 (T=66.73 d), median 123 points/star.
Full sample including the faint tier (AB 22) is searched; no bright subset.

Corrections applied EXACTLY as deepvar 02_search.py / microlens 01 (copied
logic): (date,filter) cells with |offset| >= 0.02 divided by (1+offset)
(5 cells, none >= 0.10); per-(rid,filter) median of corrected flux;
y = fluxc/med - 1; dy = errc/med; dyt = sqrt(dy^2 + jitter_filt^2).
No image_flags cut in the primary search. Searchable set = 2,649 stars.

## 2. Template family (frozen; synthetic stated templates, no downloads)

No external template catalogue is downloaded. Two stated synthetic shapes,
each normalised over uniform phase to mean 0 and range [-1,+1] (coefficient
`a` is therefore the fractional flux semi-amplitude, peak-to-peak = 2a):

- RRab (sawtooth): u = phase in [0,1), minimum at u=0. Raw h rises linearly
  -1 -> +1 for 0 <= u < 0.18 (fast rise, 18% of cycle), then declines linearly
  +1 -> -1 for 0.18 <= u < 1 (slow decline). Uniform-phase mean is exactly 0,
  range exactly 2. This is the classic RRab asymmetry (rapid rise, slow
  decline to minimum) in its simplest stated form.
- RRc (near-sinusoid, slightly asymmetric): raw s(u) = sin(2*pi*u) +
  0.20*sin(4*pi*u - 0.7); h = (s - mean(s)) / ((max(s)-min(s))/2) with
  mean/max/min over a 10,000-point uniform phase grid computed in code and
  recorded in the search log. RRc light curves are known to be lower-amplitude
  and much more sinusoidal than RRab, with a small second harmonic.

Model per curve: y = c + a*h_class(((t)*f + phase_shift) mod 1), weighted
least squares over (a, c) at each (frequency, phase_shift); sigma_a from the
weighted normal equations; SNR = a/sigma_a.

Period ranges (from RR Lyrae properties: RRab P ~ 0.4-1.0 d, RRc P ~ 0.2-0.5 d,
widened slightly at the edges): RRab 0.35 <= P <= 1.0 d; RRc 0.20 <= P <= 0.55 d.
Frequency grid: df = 1/(10*T), T = 66.73 d (same step as deepvar), f = 1/P.
Phase-shift grid: 20 shifts (0, 0.05, ..., 0.95 cycles).
Per star and class we record (i) the overall max-SNR template and (ii) the
screen template = max SNR among trials with a >= class amplitude cut
(deepvar/microlens lesson: an unconstrained max-SNR template can sit below
the amplitude cut). The screen templates of both classes are compared;
the star's headline result is the higher-SNR screen template.

## 3. Amplitude and colour cuts (frozen, from RR Lyrae properties)

Amplitudes: RRab V-band peak-to-peak amplitudes are ~0.5-1.5 mag and RRc
~0.2-0.6 mag; near-IR (Roman F087-F184) amplitudes are smaller, roughly half
the V value, so pooled multi-filter fractional peak-to-peak amplitudes of
~0.25 mag (RRab) and ~0.17 mag (RRc) are low-end plausibility floors.
Frozen: RRab a >= 0.12; RRc a >= 0.08. SNR >= 12 for either class (the
jitter-inflated errors make sigma_a ~ 0.002-0.003, so the amplitude cut,
not SNR, is the binding floor for real signals; SNR guards noise).

Colours: RR Lyrae are A/F stars (instability strip, ~6000-7500 K), i.e.
blue-to-neutral in Roman near-IR colours, unlike the redder bulk of field
stars. Using sample median fluxes (AB = 31.4 - 2.5*log10(flux nJy)):
colour_pass iff ALL available of: -0.60 <= F087-F158 <= +0.70 (requires
f_f087 finite and nrow_f087 >= 3, else this colour is untested and the star
cannot colour-pass on it — recorded explicitly), -0.30 <= F129-F158 <= +0.30,
-0.35 <= F158-F184 <= +0.20. Bounds are deliberately broad (reddening and
metallicity/period-colour spread) but exclude very red stars. The frozen
sample percentiles (inventory, seen pre-freeze): F087-F158 median +0.58
[5%,95% = -0.12,+0.93], F129-F158 median +0.07, F158-F184 median -0.08 —
so the box keeps the blue/neutral population and rejects the red tail.

## 4. Frozen screen (all required; applied identically to real/controls/injections)

1. class period range (sec.2) and a >= class cut (sec.3).
2. SNR = a/sigma_a >= 12 at the screen template.
3. Support (wild-cell guard; deepvar diagnostics showed whole (date,filter)
   cells shifted by up to ~100%): phase coverage >= 6 of 10 phase bins
   occupied at the best period; >= 5 points with h > +0.5 and >= 5 with
   h < -0.5; >= 3 distinct dates among h > +0.4 points AND >= 3 distinct
   dates among h < -0.4 points; no single date contributes > 50% of the
   h > +0.4 points or > 50% of the h < -0.4 points.
4. colour_pass (sec.3).
`pass_nocolour` (cuts 1-3 only) is also recorded for every star so the cost
of the colour cut is visible. A star passing cuts 1-3 but failing colour is
a diagnostic, never a candidate.

## 5. Claim-ready vetting (additional; ALL required to draft a candidate)

1. Screen pass (sec.4) including colour.
2. Folded curve viewed (figure per passer): 10-bin means (bins with >= 3
   points) correlate with the template bin means at Pearson r >= 0.70, and
   both a maximum-phase and a minimum-phase bin are present. For RRab the
   binned maximum must not be the bin centred more than 0.35 cycles after
   the template minimum bin in the slow-decline direction (recorded shape
   check against a pure sine/box mimicry); reported per object.
3. Per-filter replication: at the fixed common period/phase-shift, refit
   (a_f, c_f) per filter (filters with >= 12 points); >= 2 filters with
   0.3 <= a_f/a <= 3.0 and a_f > 0 (loose factor bounds allow the known
   blue-to-red amplitude decline across F087-F184).
4. Split-half by date parity: refits at the fixed ephemeris on odd-date and
   even-date halves each give a >= 0.5*a with the same sign.
5. Leave-one-date-out: dropping any single date (refit a at fixed ephemeris)
   leaves a >= 0.7*a; and dropping the single most deviant (date,filter)
   cell leaves a >= 0.6*a and >= 80% of the class amplitude cut.
6. Own-star scramble test: 100 within-filter permutations of that star's y
   (seed 20261212), full template search; require 0/100 reaching the real
   SNR at a >= class cut (p < 0.01).
7. Aperture consistency (catalogue level, as deepvar sec.5.6): median
   aper02_flux/psf_flux per filter within 25% between bright-phase
   (h > +0.5) and faint-phase (h < -0.5) points (pooled ratio of medians
   reported if a filter has too few points).
8. Sine-screen comparison on the same curves (deepvar ls_all.csv): the
   deepvar screen result for the same rid is recorded; "missed by the sine
   screen" is claimed only if deepvar screen_pass == 0 (true for all 2,649)
   — the LS power/amplitude at the template period is reported per object.
   This comparison is descriptive, not a pass/fail cut.
9. Pixel spot-check (only if a screen+vet passer exists; needed only then):
   up to 6 L2 cal exposures (2 near template maximum h > +0.7, 2 near
   minimum h < -0.7 same filter preferred, 1-2 second filter near maximum),
   ranged reads via copied calio pattern, nothing retained. Pass iff
   aperture (r=4 px, border-median background) fractional change has the
   catalogue sign and is within 50% of the catalogue fractional change, the
   source is a single point source at the catalogue position, and the
   bright-vs-faint centroid offset < 0.3 arcsec.
10. Latent statement: candidates rest on >= 3 dates in each phase extreme
    (sec.4.3) and the sample is AB >= 17 by construction, so a latent image
    (predecessor-saturated-star persistence, ~1.2e-4 of predecessor flux)
    cannot manufacture a multi-date, multi-filter sawtooth; if a candidate
    exists, a numeric predecessor check on its most deviant points is run
    (pfaceclipse method) and reported; if none exists, the statement is
    recorded with no pixel download.
11. Catalogue checks (sec.7) do not identify the object as known.

## 6. Dedupe against earlier diagnostics (frozen exclusion)

Any rid appearing in earlier diagnostic/artefact lists on these same curves
is NEVER claimed, whatever the template fit: deepvar vet_diagnostics.csv
(11 rids: 18560, 29749, 61772, 67268, 72628, 84162, 99675, 126949, 134116,
819559, 924680); pfaceclipse passers (61772, 78397, 819559); microlens
passers (61772, 202038). Such a rid is reported as a diagnostic overlap with
its earlier disposition (61772 and 819559 are documented wild-cell/toggle
artefacts with pixel FAILs). Skydex index check via code/skydex/match.py
for every screen passer (10 arcsec) before any novelty statement.

## 7. Catalogue checks (frozen)

Skydex via match.py for every screen passer. VSX/SIMBAD: on-disk bycatch
tables first (work/bulge/ext/vsx_*.tsv, work/lmcvar/ext/vsx.tsv — deepvar and
pfaceclipse already counted ~369k rows with 0 in the PFAC box; re-verified
here by box count with provenance, not re-queried); a live TAP query is made
ONLY for a claim-ready passer, ONLY with a control position that must return
rows (failure = "not checked"), generic client name, no personal details.
Otherwise VSX/SIMBAD are recorded as not checked for the PFAC field.
Nothing is submitted anywhere. No distance or metallicity is claimed for
any object (period/amplitude/colour only; classification tentative).

## 8. Controls (frozen)

- Scrambled: every searchable star once, y permuted within filter over its
  own times (seed 20261212), identical grid + screen. Report passers and
  a/SNR maxima vs real.
- Inverted: every searchable star once, y -> -y, identical grid + screen.
- Sine-screen comparison: deepvar ls_all.csv counts restricted to
  0.2 <= P <= 1.0 d at the deepvar frozen screen cuts, plus per-passer
  deepvar P/power/amp (sec.5.8).
- Constant-ensemble context: the real sample itself.

## 9. Injections (frozen)

Constant pool: searchable stars with jitter-chi2/dof < 2 (same definition as
microlens 01); seeded RNG 20261212 selects 400, then 150 from them (the same
selection code as microlens, so the subset should reproduce the deepvar/
pfaceclipse 150-star set; the match is checked and recorded). Into each
star's real times/errors add a * h_true(t) with random phase:
- RRab search-template injections: P = 0.45, 0.65, 0.85 d x a = 0.08, 0.12,
  0.20, 0.35 (12 configs).
- RRc search-template injections: P = 0.25, 0.35, 0.50 d x a = 0.05, 0.08,
  0.12, 0.20 (12 configs).
- Variant-shape diagnostics (same a grid subset, reported separately, not
  headline): RRab triangle with rise fraction 0.12 and 0.25 at P=0.65,
  a=0.12/0.20; pure-sine RRc-shape at P=0.35, a=0.08/0.12.
Recovery per config = fraction passing the frozen screen (template-only
cuts 1-3 of sec.4, and including colour, both reported), and fraction
passing with the recovered period within 2% of injected and phase within
0.10 cycles (mod 1, sign of a positive). Headline sensitivity uses the
search-template injections; the exact-template optimism is disclosed and
bracketed by the variant-shape rows. 95% limits if 0 claim-ready:
fraction < (1 - 0.05**(1/(N_colourpass * eff))) per config class, with
N_colourpass = searchable stars passing the colour box.

## 10. Outputs and draft rule (frozen)

Tables in work/muse_rrpfsc/results/ (screen_real/scramble/inverted,
injections, injection_recovery, vet, catalogue checks, summary); figures in
work/muse_rrpfsc/figs/ (screen plane, folded curves for every screen passer
or top diagnostics if none, injection recovery). HANDOFF.md kept current.
Draft in skydex/muse_rrpfsc/ only if >= 1 claim-ready candidate (candidate
entry) else a scoped limits entry (coordinator decides). Draft: Muse Ember
1.1 credit wording (found_by/measured_by Muse Ember 1.1 only, three-name
discoverer per wave instruction), staging script with grep-before-sed
leftover-path test proven by a planted bad file in a scratch dry-run,
offline validator, <= 95 files, < 4 MB total, <= 500 KB/file, <= 150 KB/image,
short_description <= 120 chars; staging script fails if limits exceeded.
No git/PRs by this search. No distance/metallicity claimed anywhere.

## Amendments
None at freezing (2026-12-13T14:04Z). Any later change is a dated amendment
here stating what had already been seen.
