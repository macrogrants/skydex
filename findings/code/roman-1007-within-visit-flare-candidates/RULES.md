# muse_1007flare RULES — frozen 2026-12-13 (kurn), BEFORE any brightening statistic

Task: within-visit flares in program 1007 pointings. Per-filter brightenings
in the 4-repeat visit series: one repeat brightens vs the other three
(same visit, same filter, same detector). Frozen gates below; pixel vetting
(cosmic ray vs PSF growth, latent check) for finalists; inverted +
column-shuffled controls; injections; Gaia/SIMBAD/Skydex dispositions.
Headline = UNKNOWN table (sec.7); NO claim without pixel PASS (sec.6).

Machine/folders: ONLY /usr/bin/ssh kurn, the project root, own folders
code/muse_1007flare/, work/muse_1007flare/, skydex/muse_1007flare/.
Gates (task brief, replaces older AGENTS_COMMON load figures): 1 computing
worker; start only while 1-min load <40, NEVER at >=48 (recheck per launch);
nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads=1 in shell and
os.environ before numpy. No git/PRs/submissions. Generic UA
sky-1007flare/1.0; <=1 concurrent external request (calio nchunk=1).
Read-only reuse: muse_1007varnative fetched L4 points
(work/muse_1007varnative/points_parts/, sha256 logged in 01 build log;
its fetch log: 9792 cats, 55,381,385 good points) and
work/diff1007/exposure_names_1007.csv. No edits outside own folders.

House credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao"
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"

## 0. Cadence audit (00_audit.py + 00b, done before freeze; denominators only)
- 544 exposures = 136 visits x 4 repeats (expnum 1-4), 8 filters x 68
  exposures (17 visits/filter), 18 detectors/exposure. Span 0.5678 d
  (MJD 61358.513..61359.080, muse_1007pmroman + varnative audits agree).
  Filter blocks in time order F213,F062,F106,F129,F158,F184,F146,F087,
  each ~0.067 d (~97 min) with 17 visits.
- Within-visit repeat spacing: stored t in points_parts is float32 MJD
  (quantised to 5.6 min) — unusable for repeat timing. Sequence within a
  visit uses expnum order (1-4) only; no absolute within-visit times claimed.
- Sky matching across repeats (visit 1, dets 1/2/5 sample): 79-81% of
  points have a counterpart <0.5 arcsec in another repeat (median sep
  0.016 arcsec); median pixel jitter between repeats <1 px. Repeats are
  essentially co-pointed: a usable repeat series EXISTS -> proceed.
  Scoped-stop threshold (frozen): if searched series (sec.2) < 10,000,
  stop, state "no usable repeat series at usable depth", draft that only.
- Dedup: muse_flare = PFAC 1084 deepvar curves (different program/cadence,
  multi-day); muse_1007varnative = multi-filter Lomb-Scargle periodic
  search in 1007 whose LOVO gate by design rejects single-visit events —
  exactly the within-visit single-repeat brightenings searched here;
  diff1007 = 1043 epoch pairs, 1007 NOT SEARCHED there. Not duplicates.

## 1. Points (frozen; inherited fetch cuts, stated)
Good points from varnative fetch: psf_flux>0, snr>=5, sharpness [0.3,1.3],
mag in [10,27] (mag=31.4-2.5log10(psf_flux) nJy). image_flags NOT gated
(OTHER_BAD_PIXEL lesson). Stored t not used (float32, sec.0).

## 2. Series build (frozen; mechanics in 01_build.py, no event selection)
Unit = (visit, det, sky cluster across the visit's 4 repeats).
Streaming per visit (exp_list order = visit, expnum); projected coords
X=(ra-ra0)*cos(46.39deg)*3600, Y=(dec-dec0)*3600 arcsec; 0.5-arcsec grid
cells merged by union-find of cell centroids <0.5 arcsec (varnative
method, per visit-det). >1 point of same series in one repeat: keep
highest snr, flag dup=True.
Ensemble offset: per (visit,det,repeat) median over series with >=3
detections of (mag - series median mag); magc = mag - offset (1 iteration).
Series row: visit, filt, det, exp_mask, ra/dec median, magc[4], snr[4],
sharp[4], x[4], y[4], ext flag[4], iflag[4], ndup, nn_dist_arcsec
(nearest other series centroid in same visit-det, from series medians).
Searched series: ndets==4 (all repeats detected), dup==False.
Series with <4 detections counted in denominator, not searched
(stated limit: flares that create a detection absent at baseline are
NOT searched here). Sigma per point: sqrt((1.0857/snr)^2+0.05^2) mag.

## 3. Frozen flare screen (per searched series, k = peak repeat 0..3)
amp_k = median(magc of other 3) - magc_k  (mag; >0 = brighter)
sigma_diff = sqrt(sigma_k^2 + median(sigma_others)^2/3)  (stated approx)
z_k = amp_k / sigma_diff
Event = brightest k passing ALL:
  amp >= 0.30 mag;  z >= 8;  snr_k >= 10;
  baseline_mag = median(other magc) in [17.0, 25.5] for HEADLINE tier
    (baseline <17 -> SATURATED tier, searched identically, listed
     separately, never headline; baseline >25.5 excluded, counted);
  isolation: every other repeat magc >= baseline_mag - 0.15
    (no other repeat brightened) AND max(other)-min(other) <= 0.30;
  sharp_k in [0.3,1.3] (fetch cut; recorded); ext_k == False;
  nn_dist >= 1.0 arcsec (headline; <1.0 counted as blend-tier fail).
triage classes recorded, not gated (except sec.6 latent):
peak_index k (0=FIRST exposure of visit, 3=LAST).

## 4. Controls (frozen; same code path)
(a) INVERTED (dips): amp_inv = magc_k - median(others) >=0.30, z>=8,
    same remaining gates. Primary symmetric-noise control.
(b) COLUMN SHUFFLE: within each (visit,det) pool of searched series,
    shuffle (magc,snr,sharp,ext,x,y) tuples independently per repeat
    column among series (seed 20261213); 1 replicate; same screen.
    Preserves per-repeat marginals, breaks within-series identity.
(c) Within-series permutation is NOT used: for a max-of-4 statistic it
    regenerates the identical event count by symmetry (stated reason).
Injections (frozen): quiet searched series (max-min magc<0.15,
baseline [19,24], every 37th series, cap 30000); brighten repeat k
(seed 20261213) by A in {0.3,0.5,1.0} mag (magc_k -= A; snr scaled by
10^(0.4A) approx — stated); recovery = screen pass at injected k.
Report by A (and baseline bin). No pixel-stage injection (stated).

## 5. Caps / ranking (frozen, before seeing passers)
Pixel-vet cap: top 12 HEADLINE-tier screen passers by z (ties: larger
amp, then series id), plus top 4 INVERTED passers by z as pixel controls
(same pixel criteria mirrored). If HEADLINE passers <12, vet all of them
and fill remaining slots with next headline-tier rows failing only
nn_dist (labelled blend-tier diagnostic, cannot headline).
Saturated tier: not pixel-vetted unless slots remain after the above
(labelled diagnostic).

## 6. Pixel vetting + latent (frozen; PASS required for any claim)
L2 cal range-read (calio.py copied from muse_flare, nchunk=1), peak
exposure + baseline exposure (other repeat with magc closest to
baseline_mag) on same visit-det; catalogue x,y per exposure.
Apertures r=2,3,5 px, annulus r=9-13 px median subtracted, nJy.
Template: 20 nearest-baseline-mag isolated (nn>=2 arcsec) series in the
same exposure-det (from series table), same apertures.
Pixel PASS iff ALL:
  pixel_amp(r=3, mag) >= 0.15 AND 0.3 <= pixel_amp/cat_amp <= 3;
  baseline aperture (r=3) SNR >= 5 (aperture noise from annulus MAD);
  centroid (flux-weighted, r=5, peak stamp) within 1.5 px of catalogue;
  concentration c=ap_r2/ap_r5 at peak: |c - median(c_template)| <= 0.20
    AND c < 0.92 (cosmic-ray/single-pixel rejection);
  baseline stamp has a source at catalogue position (ap_r3 > 5 sigma_annulus).
Latent (preceding exposures on SAME detector, any visit/filter, from
points_parts read-only): same-detector point within 2 px of peak (x,y)
in the immediately preceding exposure with mag <17 -> LATENT-FAIL;
in preceding-2 exposure with mag <15 -> LATENT-FAIL; mag 17-19 within
2 px in preceding -> LATENT-WATCH (printed, not auto-fail).
Peak at expnum 1 (k=0, first after filter/pointing change): additionally
requires no mag<19 point within 2 px in preceding exposure, else
LATENT-FIRST-FAIL. Latent outcome printed for every vetted row.
Stamp montages (peak, baseline, template growth) rendered and VIEWED
before entry finalised; view outcome recorded in HANDOFF.

## 7. Dispositions + UNKNOWN headline (frozen)
For pixel-vetted rows (and screen passers if pixel cap truncates, counts
stated): Gaia DR4 (ESA TAP gaiadr4.gaia_source, cone 5 arcsec, generic
UA, sequential, 3 tries; Sirius canary first — canary fail => Gaia
NOT_CHECKED with reason, never empty=absent); SIMBAD (Harvard TAP,
same protocol, canary-gated); Skydex match.py 5 arcsec (index as on
disk, date/commit recorded in log). Query date 2026-12-13.
UNKNOWN headline row = screen PASS (headline tier) AND pixel PASS AND
latent != FAIL/FIRST-FAIL. Classes printed per row:
  HOST_UNKNOWN (no Gaia DR4 source <2 arcsec, SIMBAD empty/canary-ok),
  HOST_KNOWN_NO_PRIOR_FLARE (Gaia/SIMBAD host, no Skydex flare entry),
  KNOWN_VARIABLE_HOST (SIMBAD otype/variability indicates known variable
    — excluded from headline count, tabled separately).
Wording: "candidate" only. If UNKNOWN table empty, headline is the
null/limits statement with the empty table shown.

## 8. Outputs, draft, staging (frozen)
Tables: audit, denominator counts (series by ndets/tier), screen passers
(all tiers), controls (inverted, column-shuffle), injections, pixel+
latent verdicts, dispositions, UNKNOWN table. Figures (viewed):
within-visit example series/counts diagram, injection recovery,
pixel stamp montages for vetted rows.
Draft: skydex/muse_1007flare/<entry-id>/ with claim:/reproduce: (every
staged file named)/images.figure complete; short_description <=120
chars; credit exactly as above. Stage script: <=95 files, <4MB total,
<=500KB/file, <=150KB/image enforced in-script (exit 1 otherwise);
leftover-path test written as if-grep-then-exit and proven by planted
bad file in scratch dry run; offline validator exit 0 recorded.
No git/PRs. HANDOFF.md kept current in work/muse_1007flare/.

## Amendments
(none at freeze; dated amendments only for mechanics, never threshold
changes after seeing outliers, with reason + what had been seen)

## Amendment A1 - 2026-12-13 (control mechanics; after 02_screen, before pixel)
Seen: column-shuffle control (sec.4b as implemented) gave 99,554 all-tier /
92,822 headline-tier passers, >> real (1,251 / 1,097). Diagnosis: shuffling
absolute magc tuples per column mixes baselines of different-brightness
sources (population mag distribution is dense near 22-24), so the shuffled
"series" are not drawn from the real series population; the control as
implemented is invalid, not evidence about flares. Fix (mechanics only,
all screen gates unchanged): RESIDUAL shuffle — per repeat column within
(visit,det), new magc = own series median + donor residual
(donor magc - donor median); snr/sharp/ext tuples follow the donor column.
1 replicate, seed 20261213 (02b_reshuffle.py). The invalid absolute-shuffle
count is retained in screen_counts.json and reported as a discarded control.
Also seen at 02: injections A=0.30 mag recovered 0/30000 — with the frozen
0.05-mag sigma floor, z>=8 at amp 0.30 mag is essentially unreachable
(sigma_diff>=0.058 even at infinite snr); A=0.5: 52.0%, A=1.0: 88.0%.
Sensitivity statement uses A=0.5/1.0; no gate change.
