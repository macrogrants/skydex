# LMC short-period variables (program 1018, F146): selection rules

Written 2026-12-11T19:30Z, BEFORE any of my own periodograms were run and before any by-catch star
was looked at individually.  What I had seen at this point: the earlier agent's scripts, column
lists and the first three rows of its by-catch tables, its star-count and OGLE-recovery tables, and
the cadence / dither pattern of the exposures (12-step dither, period 12 exposures).
Amendments are appended at the bottom with date and reason.  Numerical thresholds marked
"from control" are fixed by a stated rule applied to control samples only.

## Data
Light-curve matrices of the earlier agent (work/lmc/lc: per-exposure L4 catalogue PSF fluxes matched
to a reference list; 18 detectors x 2 dates).  Date B = 648 exposures / 21.2 h, date A = 216 / 6.9 h.
Everything downstream (validity masks, detrending, periodogram, selection) is my own code.

## S: searched stars (per date)
S1 median PSF flux gives F146 AB in [16, 24]; S2 >= 80% of non-rejected exposures valid (finite,
positive, PSF-fit flags bits 1 and 12 clear, DO_NOT_USE clear); S3 saturated-flag fraction <= 0.1;
S4 reference position > 20 px from the detector edge.  Exposures whose ensemble scatter is > 2x the
median are rejected for all stars.

## Detrending (own code)
flux/median - 1; per-exposure common mode from quiet stars in magnitude bins x spatial cells;
per-star linear regression on an intra-pixel-phase Fourier basis (first two harmonics in x and y of
the predicted pixel position).  No high-pass filter.

## P: periodic sample (date B)
P1 generalised Lomb-Scargle with floating mean, frequencies 0.5/T .. Nyquist, oversampling 8.
   Candidate period = highest peak with 4.0 min <= P <= 8.5 h (>= 2.5 cycles).
P2 significance Z = (N-3)/2 * p/(1-p).  Z >= Z0, Z0 from control: the smallest value at which BOTH
   the time-shuffled control and the dither-block-shuffled control (blocks of 12 exposures permuted,
   order inside a block kept) give <= 10 stars over all searched stars.
P3 local contrast: peak power >= 4x the median power within +-20/T of the peak (excluding +-2/T).
P4 not a dither/cadence harmonic: |f - k*f_d| > 1.5/T for all k (f_d = 1/(12 exposures), folded at
   Nyquist), and not in a frequency bin flagged as a spike in the histogram of best frequencies of
   ALL searched stars (bin width 0.5/T; spike = count > local median + 5 sqrt(local median) + 5,
   local = +-20 bins).  The spike list is made from all stars, not from candidates.
P5 coherent: sinusoid fits at the fixed best frequency to the first and second half of date B agree:
   amplitude ratio in [0.5, 2] and phase difference < 0.15 cycle.
P6 source, not copy: among stars within 2 arcsec showing the same frequency (|df| < 1/T, or 2:1),
   the star with the largest absolute flux amplitude (fractional amplitude x median flux) is kept;
   the others are flagged COPY and removed from the catalogue.  A star whose aperture-0.2" amplitude
   ratio to the PSF amplitude is outside [0.5, 1.6] is flagged BLEND? (kept, flagged).
P7 detector-position effects: candidate surface density per detector region compared with the star
   density; regions/columns with an excess > 5 sigma are flagged and their candidates removed.
Agreement with the earlier agent (required for by-catch stars to be called "confirmed by-catch"):
   |f_mine - f_earlier| <= 1/T_B, or the same with a factor 2 either way (recorded as harmonic).
   Stars found only by my search are kept in the catalogue and flagged as such.

## A: date-A confirmation
Applicable if a date-A reference star lies within 0.3 arcsec and passes S on date A.
Statistic: maximum Z_A of the date-A periodogram inside f_B +- 1/T_A, with fitted amplitude within a
factor 2 of date B.  Threshold Z_A0 from control: the value passed by <= 1% of mismatched pairs
(date-A light curves tested at frequencies drawn from other candidates, >= 5/T_A away from their own).
For P > 4.6 h date A holds < 1.5 cycles; the same test is applied and the weaker meaning is stated.
Reported: number A-measured, number confirmed, control pass rate.

## E: eclipse-like dips (supplementary table)
Box matched filter on the detrended series, widths 3..100 exposures, S_dip >= threshold from the
time-shuffled control (<= 10 over all searched stars), >= 3 consecutive points below -2 sigma, same
dip in the 0.2" aperture series, COPY rule as P6.  Flux-inverted counts reported as comparison.
A period is quoted only if >= 2 eclipses are seen (box least squares on date B, checked on date A).

## Injections (efficiency / completeness)
Signals multiplied into raw fluxes of random searched stars BEFORE detrending, then the whole
chain including all cuts: sinusoids (P log-uniform 4 min - 8.5 h, semi-amplitude log-uniform
0.2% - 30%) and periodic eclipses (P 2 - 20 h, depth 2% - 60%, duration 5-15% of P).
Recovered = passes all cuts and |f - f_inj| <= 1/T (sinusoid) or f at a harmonic k/P, k<=4 (eclipse).

## Catalogue cross-match
Radius 1.0 arcsec after removing the median astrometric offset (0.5 arcsec for OGLE), each path
tested on a known variable; a failed query is "not checked", never "no match".

## Classification (not a selection; rules fixed after colours are calibrated, recorded below)
Inputs: period, amplitude, Fourier R21/phi21, odd-even minima difference at 2P, colour and absolute
magnitude (LMC modulus 18.48) from program-1006 photometry.

## Pixel-level purity
Random sample drawn with a fixed seed from the final catalogue BEFORE any pixel data are fetched,
stratified by class and magnitude, >= 60 stars.  Own forced photometry on L2 cal pixels.
Confirmed = same frequency (|df| <= 1/T of the span used) significant in the pixel light curve AND
the variability is centred on the catalogued star (not a neighbour).  Purity = confirmed / drawn.

## Amendments
### A1, 2026-12-11T20:00Z (before any candidate was listed or plotted)
Reason: first run on one detector (wfi01, date B), aggregate statistics only: 24,567 of 80,097 searched
stars had Z > 20, with best periods piled at 23.6, 11.8 and 7.9 min; the block-shuffled control kept
19,758 (time-shuffled: 0).  The pointing sequence of date B is a 12-step dither times a 3-step
sub-dither (36-exposure cycle, 70.8 min), with a different offset in the middle third of the night;
the intra-pixel Fourier regression does not remove the position-dependent photometric response.
Changes:
* Detrending, date B: instead of the intra-pixel Fourier regression, a pointing-position nuisance model
  common to all stars of a detector is fitted jointly with every trial sinusoid: one offset per cluster
  of repeated pointing positions (complete linkage, diameter 0.3 px) plus linear terms in the residual
  offset inside the cluster.  Periodogram, amplitudes and the half-split test use basis functions
  projected orthogonal to that model.  Date A (steady 8-px drift, no repeated positions) keeps the
  intra-pixel Fourier regression.
* P1 band: frequencies where the nuisance model absorbs more than half of a sinusoid's variance are not
  searched (reported as blind zones).
* P2: the block-shuffle control uses blocks of 36 exposures and is evaluated on stars that are NOT
  detected in the real series (real Z < Z0), because block-shuffling a strong real variable still
  leaves a detectable (broadened) peak; it measures how often leftover pointing-cycle structure is
  promoted to a detection.  Rule otherwise unchanged (<= 10 over all searched stars in each control).
* P4: the fixed exclusion |f - k f_d| <= 1.5/T applies to the 12-exposure dither (f_d = 61.0 c/d from the
  mean cadence).  Harmonics of the 36-exposure cycle are handled by the blind-zone rule and by the
  empirical spike list from the all-star histogram.

### A2, 2026-12-11T20:10Z (aggregate statistics only; still no candidate listed or plotted)
Reason: with A1 (24 position clusters, one global gradient) the second run on wfi01 still gave 4,416 stars
with Z > 20, 1,923 of them at 4.0-5.5 min and 532 near 26.6 min, and best-frequency spikes of ALL stars at
sidebands of the 12-step dither (+-6.8 c/d = a 108-exposure sub-dither cycle).  Eight nuisance models were
compared on 8,000 random stars of wfi01 by the number and frequency distribution of Z > 20 peaks only.
Change: the nuisance model has, per position cluster, one offset and one gradient in x and y (72 parameters;
median retained signal variance 0.92).  This left 172 of 8,000 stars with Z > 20, 168 of them at
P > 36 min; finer clusters or quadratic terms did not reduce the number further.
* P1 addition: the in-band peak must be a local maximum of the periodogram (a peak at the low-frequency
  edge of the band, i.e. the flank of slower variability, is not a detection).

### A3, 2026-12-11T20:25Z (aggregate statistics of the first six finished detectors; no individual star examined)
Observed: real Z >= 20: 10,193 of 482,958 searched stars (time-shuffled: 1); block-shuffled series of stars
that are NOT detected in the real data give 2,797 with Z >= 20, all at P > 2 h.  Shuffling 70-min blocks
turns any slow, non-periodic variance into 18 random levels, and Z (which assumes 646 independent points)
is then grossly inflated: the block-shuffle control cannot reach "<= 10" at any useful threshold, and it
shows that Z alone is NOT a calibrated significance for signals slower than about 2 h.
A principal-component check of non-detected stars shows no shared slow trend above 0.6% of the variance.
The detected fraction depends strongly on stellar colour (up to 23% of stars with F062-F158 between -0.6
and -0.2 at F146 19-21, against 0.2% of red giants of the same magnitude), which instrumental noise would not.
Changes:
* P2: Z0 is set by the time-shuffled control alone (<= 10 over all searched stars).  The block-shuffled
  control is carried through the cut-flow and reported as a diagnostic, not as a false-alarm estimate.
* Purity is therefore NOT claimed from Z.  It is estimated from (i) date-A confirmation against the
  mismatched-frequency control, (ii) pixel-level verification, (iii) the detection rate among red giants
  (stars that should not pulsate at these periods) as an upper limit on the instrumental false-alarm rate
  per star.  The catalogue carries the date-A flag so that a confirmed-only subset can be selected.
* P4 spike list: built from the best frequencies of NON-detected stars (Z < Z0) instead of all stars, so
  that a real concentration of variables at low frequency is not flagged as an artefact.
* Pixel-level sample: whole detector strips (one 256-row block of one detector, all 648 exposures) are
  drawn with a fixed seed and EVERY catalogue star in them is verified (cluster sample), because one strip
  download serves all its stars; the sample is reported by class and magnitude instead of being stratified.

### A4, 2026-12-11T20:50Z (after the first full cut-flow; aggregate counts only, no light curve inspected)
Observed: (1) the artefact-bin rule applied to non-detections flags 159 of 632 frequency bins (a comb at
multiples of 1.70 c/d, strongest at multiples of the 108-exposure sub-dither frequency 6.78 c/d), i.e. a
quarter of the band; it removed 21% of the earlier by-catch (99.2% of whose periods I reproduce) and 23% of
injections.  Survivors per bin: below 59 c/d, flagged and unflagged bins hold the same density of survivors
(f < 25 c/d: 214-936 vs 329-978 per bin following the smooth decline with frequency; 25-59 c/d: 2.8 vs 6.1);
above 59 c/d, flagged bins hold 1.1-1.6 survivors per bin and unflagged bins 0.0.  The comb is a
sub-threshold effect at low frequency and the dominant source of "detections" above the dither frequency.
(2) In the three lowest bins (P > 4.7 h) only 53-59% of Z-detections pass the half-split test, against
> 90% elsewhere; stars with a stronger periodogram peak at P > 8.5 h (outside the band) account for it
(split pass 15-40% for them, 78-96% for the rest).
Changes:
* P4: the artefact-bin exclusion is applied for f > f_d - 1.5/T (P < 24.3 min) only.  Below, stars in
  flagged bins are kept and carry the column `spikebin`.
* New rule: the in-band peak must be the global maximum of the periodogram down to 0.5/T; stars with a
  stronger peak at P > 8.5 h are slower variables, written to a separate list and not catalogued here.

### A5, 2026-12-11T21:20Z (dip sample E; from the known-object control, no new candidate inspected)
Reason: the first E selection kept 843 date-B dips but only 6 of the 949 OGLE eclipsing binaries on searched
stars, although 532 of them have a dip above S0 passing the run/aperture/copy rules.  Two rules did it:
(a) the flat-baseline rule (von Neumann ratio of the out-of-dip points) rejects bright stars, whose eclipses
are longer than the widest box and whose out-of-eclipse variation is significant; (b) "simultaneous" counted
neighbours in time among ALL ~300 candidates per detector, where two chance neighbours are expected.
Changes:
* flat-baseline rule replaced by: dip-dominated flux distribution (>= 3% of the points lie more than 3 sigma
  below the median, sigma from the upper half of the distribution) AND a time-symmetric event (levels in the
  box-width windows before and after the dip differ by <= half the depth; events at the ends of the run,
  where this cannot be measured, fail).  The second condition is aimed at minima of RR Lyrae-like pulsators.
* systematic epochs: per detector, 3-exposure time bins that hold improbably many (Poisson P < 1e-4) of the
  candidates passing the other rules; candidates in them are removed.
Controls reported with the result: flux-inverted series through the same rules, OGLE eclipsing binaries
(positive), OGLE RR Lyrae (negative).

### A6, 2026-12-11T21:50Z (written AFTER the pixel-verification sample had been examined; see the note at the end)
Observed in aggregate after A4: (1) survivors per frequency bin between 25 and 61 c/d: flagged bins 88-91
(52.6-54.9 c/d, the dither frequency minus the sub-dither frequency) hold 21 survivors where ~1 per bin is
expected, and 16 of the 21 have an aperture/PSF amplitude ratio < 0.5; over 25-61 c/d half of the survivors
in flagged bins have ratio < 0.5 against 1.4% in unflagged bins.  (2) At 2.8-9.6 c/d 4.5% of survivors in
flagged bins have ratio < 0.5 against 0.6% in unflagged bins.  A periodic signal present in the PSF-fit
fluxes but absent from the aperture fluxes of the same exposures is a PSF-fitting artefact (or a blend).
Changes:
* P4: the artefact-bin exclusion applies for f > 38 c/d (P < 37.9 min) instead of f > f_d - 1.5/T.
* P6: stars with aperture/PSF amplitude ratio outside [0.5, 1.6] (the pre-registered `blend_flag` limits,
  unchanged) are removed from the catalogue and written to the rejected list instead of being flagged.
Note on order: the first pixel-verification table (variability reproduced / localisation) had been printed
before this amendment.  The limits used here were fixed before that (CUTS.md, P6), and the pixel purity is
reported for the sample both before and after A6.

### A7, 2026-12-11T22:05Z (pixel-level definition and dip catalogue; after the first four strips had been analysed)
* Pixel localisation.  Pre-registered: amplitude-map peak with S/N >= 5 within 0.8 px of the star.  The
  quiet-star control showed that threshold is exceeded by 5.7% of quiet stars (the peak is the maximum over 121
  positions), and most 1%-amplitude stars have a map S/N below 5.  Changed to: the map decides when its peak has
  S/N >= 8; otherwise a ring test decides (in-phase flux amplitude in the 1.5-2.5 px ring relative to the
  r = 1.5 px core, compared with the ring-to-core ratio of isolated stars; on-target if the excess is <= 0.5).
  Validation on stars with conclusive maps: map-on-target 51/51 pass the ring test; of 5 displaced by more than
  1.6 px, 4 fail it; of 9 displaced by 0.8-1.6 px, 2 fail it.  The ring test therefore does not resolve
  displacements below about 1.5 px (0.17 arcsec).  Under the original definition the first four strips gave
  63 confirmed, 26 off-target and 128 inconclusive of 217 catalogue stars; those numbers are reported too.
* Variability test unchanged (p <= 0.01 against 300 quiet stars, amplitude ratio 0.3-2).
* The pixel photometry uses the same photons as the catalogue photometry; it does not test photon-noise false
  alarms (bounded by the time-shuffle control: 5 pass all rules).
* Dip catalogue restricted to date B.  A date-A dip that passed all rules (two events, 15% deep, 10 min) is
  absent from the 21 h of date B for the same star, and only 7 of 178 OGLE eclipsing binaries with a date-A
  dip pass the rules.  Date-A-only dips are written to an unvetted list; a date-A dip of a date-B dip star is a
  confirmation flag.
* Classification (descriptive, 10_classify.py): 'ecl' shape in the instability strip requires peak-to-peak
  >= 5% or unequal alternate minima; boundaries were set from the OGLE-classified stars of the sample.
* Catalogue matches: a counterpart must be the brightest Roman star within the radius with a compatible
  magnitude, or have an agreeing period; other coincidences are listed as 'near'.

### A8, 2026-12-11T22:25Z (pixel localisation near the sub-dither frequency; after all eleven strips)
Observed: of the 182 reproduced catalogue stars with a conclusive amplitude map, 21 have the map peak more than
0.8 px from the star; 20 of them lie among the 74 stars with frequency 6.2-9 c/d (the 108-exposure sub-dither
cycle is 6.78 c/d) and 1 among the 108 at other frequencies.  The displacements are about 1 px along detector
x (the sub-dither offset axis), and for most of them the ring-to-core amplitude ratio equals that of an
isolated star (rho - rho0 within 0.05), which a source displaced by 1 px would not give; 12 are confirmed at
the same period on date A, where there is no sub-dither cycle.  The amplitude-map centroid is therefore biased
for signals near the sub-dither frequency.
Change: for 6.0 <= f <= 9.5 c/d the ring test alone decides the localisation; elsewhere A7 stands.  The purity
is reported under A7 and under A8.

## Follow-up of RLMCV 09-011245 (short-period blue star with a Gaia parallax), rules Z1-Z3

### Z1, 2026-12-11T22:56Z (written before the program-1006 series of this star was analysed)
Already seen when this was written: the date-B fits in both halves and in pixel photometry (22_zz_pulsation.py),
the Gaia record and the Roman-minus-Gaia position test (20, 21), the star's colours against field stars, the
OGLE-III map entry.  NOT yet seen: any time-series analysis of the program-1006 exposures (23 only harvested the
catalogue fluxes and printed coverage counts).
Independent-epoch test (25_zz_multiband_test.py): program 1006, 2026-11-09/10, 480 exposures of 66 s in eight
filters.  Per filter: flux / median - 1, minus the per-exposure median of reference stars within 60 arcsec
(F146 < 21.5, complete, quiet), 5-sigma single-point clip.  Statistic: largest Z of one sinusoid (common
fractional amplitude, weights 1/sd^2 per filter) at trial frequencies within f +- 1/T of each date-B frequency
(f1 = 205.7277, f2 = 261.5806 c/d).  Comparison sample: every reference star within 60 arcsec, F146 within
1.0 mag of the target, >= 80 percent of exposures.  A period is RECOVERED if at most 1 percent of comparison
stars reach the target's Z.  Sensitivity: the date-B fractional amplitude (0.42 percent at f1, 0.35 percent at
f2, the same in all filters) injected at random phase into every comparison star; the fraction exceeding the
99th percentile of the un-injected comparison stars is the detection probability.
### Z2 (same time): what decides whether a single-object draft is written
Drafted as a pulsating-white-dwarf candidate only if all hold: (a) both periods present in each half of date B
in catalogue and pixel photometry [already seen: yes]; (b) no star within 60 arcsec or of similar brightness on
the detector with Z >= 19 at either frequency [already seen: none]; (c) neither frequency within one resolution
element (1/T) of a harmonic of the dither or 108-exposure cycle [already seen: nearest 2.2 elements];
(d) Gaia parallax/error >= 5 and a proper motion differing from the local LMC motion by >= 5 sigma, not
contradicted by the Roman-epoch position [already seen: 13.1; 10.7 sigma; Roman agrees within 8 mas];
(e) the independent-epoch test Z1 does not contradict the signal: if the detection probability at f1 is
>= 80 percent and f1 is not recovered, no draft is written; if the detection probability is below 80 percent
the test is reported as inconclusive and does not decide.
### Z3 (same time): tests added after the fact, reported as such
The PSF-template matched filter on the stamps and the close-pair position-bias calibration (Gaia sources with a
neighbour at 0.9-1.6 arcsec) were devised after seeing the amplitude map and the Gaia neighbour; they are
descriptive and have no pass/fail rule.

### Outcome of Z2, recorded 2026-12-11T23:26Z (after steps 20-27)
(a) both periods are found blind in each half of date B and have equal amplitudes in catalogue and pixel photometry: met.
(b) no star within 60 arcsec, and none of 4,699 stars of similar brightness on the detector, reaches Z = 19 at either frequency
    (maxima 10.1/12.0 and 9.3/12.1): met.
(c) nearest harmonic of the 108-exposure pointing cycle is 2.1 (f1) and 2.4 (f2) resolution elements away; of the dither cycle
    more than 15: met.  Correction: step 22 first computed the pattern frequencies as n x median cadence (6.849 c/d for the
    108-exposure cycle), which put f1 at 0.2 resolution elements from its 30th harmonic.  The cadence has irregular gaps; the
    measured time between exposure i and i+108 gives 6.778 c/d (the artefact peaks of the search give 6.775).  The script and
    pulsation.json were corrected.  Independently of any frequency assignment, removing an arbitrary function of exposure
    index modulo 108 and modulo 12 leaves both amplitudes unchanged (step 27).
(d) Gaia parallax/error 13.1, proper motion 10.7 sigma from the local LMC motion, Roman-epoch position agrees: met, with the
    caveats that the Gaia solution has a neighbour at 1.16 arcsec, excess noise 1.3 mas and no BP/RP photometry.
(e) Z1 on program 1006: f1 recovered (0 of 739 comparison stars reach its Z; p = 0.0014), f2 marginal (5 of 739).  Detection
    probability by injection 73% (f1) and 40% (f2), both below the 80% at which a non-recovery would have counted against.
Decision: the single-object draft is written.  Weakening results recorded in the draft: the Roman colours do not separate the
star from LMC main-sequence stars; the amplitude map cannot localise the signal; f1 differs between the halves of the night
by 5 formal sigma; the white dwarf model fitted to Roman bands alone (10,550 K) is cooler than published pulsators of this period.
Added after Z3 (post hoc, descriptive): steps 26 (model fit, published sample) and 27 (pointing-cycle fold, neighbours at equal
brightness, off-harmonic census, companion search).
