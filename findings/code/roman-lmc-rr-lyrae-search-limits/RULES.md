# muse_lmcrrlyr RULES — FROZEN 2026-12-12T20:45Z (before any period search of this agent)

Task: RR Lyrae search in Roman program 1018 (LMC, F146), date B 2026-11-29/30
(648 exp, 21.2 h) primary, date A 2026-11-17 (216 exp, 6.9 h) check.
Own folders ONLY: code/muse_lmcrrlyr/, work/muse_lmcrrlyr/, skydex/muse_lmcrrlyr/.
code/lmc/ and code/lmcvar/ are read-only; builders copied (vlib_copy.py from
code/lmcvar/vlib.py, common.py + calcut_copy.py from code/lmc/).
Cap 1 worker, nice -n 19 ionice -c3, threads=1 set in shell and os.environ
before numpy. Load gate: start a worker only while 1-min load <27, nothing >=32.

## 0. Novelty check (done before freezing; this is the reason for the search scope)
- README lmc section: original code/lmc search flagged 97% of OGLE RR Lyrae on
  searched stars as generic variables (06_variables.py flag_var: matched-filter
  or von Neumann eta<1.2), and measured LS period recovery only for P<0.6 d on
  date B (533/556 period matches). No RR-Lyrae-classified census, no colour/
  amplitude HB selection.
- code/lmcvar (PR540, roman-lmc-short-period-variable-candidates): GLS band
  4 min <= P <= 8.5 h only. Its RRL class = 178 stars, P 5.2-8.7 h (median 7.6 h),
  173 catalogued / 5 not. Entry states explicitly: "periods longer than 8.5 hours
  ... not searched" (4,788 slow_variables unvetted). OGLE-IV RR Lyrae on searched
  stars in its scope: 187 of 742, recovered 173 in scope.
- Therefore a full-range RRab/RRc search (P up to ~0.9 d = 21.6 h) is NOT done.
  Overlap with lmcvar catalogue_periodic is computed and reported; any star
  already in lmcvar catalogue as RRL is known, not new. If overlap showed a
  complete full-range census, stop rule would apply; it does not.

## 1. Calibration seen before freezing (known objects only, 00_calibrate.py)
work/lmc/results/ogle_match.csv date B, cls=rrlyr on searched stars (742 c1):
RRab n=529 P 0.296-0.862 d (median 0.573), F146 median 19.50 (2-98%: 18.28-19.98);
RRc n=214 P 0.236-0.454 d (median 0.325), F146 median 19.72 (18.63-20.14).
Colour F062-F158 (program-1006 colours, work/lmcvar/colors.parquet):
all RRL median -0.20, 5-95%: -0.68..+0.40 (sparse epochs of a variable, so broad).
LMC distance modulus adopted: 18.48 (as lmcvar). Median OGLE RRL then has
M_F146 = 19.55-18.48 = 1.07.

## 2. Frozen sample (HB box)
Date-B searched stars exactly as lmcvar s1 (mag 16-24, >=80% valid,
satfrac<=0.1, >20 px from edge) AND:
- F146 (median PSF mag, s1 stars) in [19.0, 20.6]  (M_F146 in [0.52, 2.12])
- F062-F158 colour in [-0.90, +0.30] (from colors.parquet; no colour = excluded
  from primary pool, counted and stated)
Calibration count (00_calibrate.log): 46,666 stars in this box.
No other magnitude/colour widening after seeing survivors.

## 3. Frozen period search (date B, detrended series read-only from work/lmcvar/s1/*_r.npy)
Detrending is inherited read-only (lmcvar: common-mode + pointing-nuisance
projection for date B). Trial sinusoid basis is projected with the same
nuisance Q rebuilt per detector (vlib_copy.Nuisance from work/lmc/lc exposures).
- Frequency grid: f in [1/1.00, 1/0.18] c/d = [1.0, 5.556], step 1/(8*T_B).
- Statistic per star: GLS power p at best in-grid f, Z=(N-npar)/2 * p/(1-p),
  semi-amplitude A1 at best f (projected sinfit).
- Threshold Z0 is derived by a frozen rule from the scrambled-time control
  ONLY (step 01; real series not yet searched by this agent when Z0 is written):
  smallest Z in the scrambled max-Z distribution such that <=5 scrambled stars
  (over the whole HB pool) have Z>=Z0. Z0 is written to thresholds.json before
  the real search script runs.
- Scrambled control: per-star random permutation of good exposures
  (seed 9000+detector number), then nuisance projection, same grid/statistic.

## 4. Frozen catalogue cuts (all required for a catalogue passer)
C1 in HB box (sec.2) and searched.
C2 Z >= Z0 (sec.3).
C3 claim period P=1/f_ref in [0.20, 0.90] d (search grid wider; outside = diagnostic only).
C4 amplitude: A1 >= 0.035 (fractional semi-amplitude) AND 2-harmonic model
   peak-to-peak p2p >= 0.08 AND p2p <= 1.20.
C5 phase coverage at f_ref: >=8 of 10 phase deciles contain >=1 good point.
C6 shape not eclipse-like: reject if (second-harmonic S/N>=4 AND
   |phi21-pi|<=0.6 AND w50<0.35) [EW/EA mimic]; and reject the claim (record as
   EB-suspect) if 2P odd-term F-test Fodd>=30 with alternate-minima depth ratio
   <0.9 (as lmcvar alt2P rule).
C7 split-half (only if P <= T_B/2): first/second half sinusoid amplitude ratio
   in [0.5,2] and phase difference <0.20 cycle. If P>T_B/2 recorded n/a, not a fail.
C8 copy rule: among pool stars within 2 arcsec on the same detector with the
   same frequency (|df|<1/T_B or factor 2), keep only the largest absolute flux
   amplitude (A1 x median flux); others are COPY, removed.
Frequency refinement and features: 3-harmonic projected fit refined within
+-0.6/T_B (49 steps), then 4-harmonic features, exactly as lmcvar 08_features
pattern (copied logic). Passers are defined on refined f.

## 5. Date-A check (not a discovery search)
Match date-A searched star within 0.3 arcsec after median offset removal
(lmcvar 04_select pattern). Statistic: max Z_A within f_B +-1/T_A (17 steps of
1/(8*T_A)), amplitude ratio A_amp/A_B in [0.5,2]. Threshold ZA0 = 99th percentile
of mismatched-frequency control (random other-candidate frequencies >=5/T_A away,
seed 4242) among stars passing the amplitude-ratio cut. A_conf = measured and
Z_A>=ZA0 and ratio in range. All RR periods exceed 1.5 cycles on date A never;
this is an amplitude-presence check, stated as such.
Tier A (claim-ready pool): catalogue pass + pixel pass (sec.7) + A_conf
  (or A not measurable, recorded separately).
Tier B: catalogue pass + pixel pass, A measured but not confirmed. Reported, not headlined.

## 6. Controls and injections (frozen design)
- Scrambled-time: sec.3, carried through identical cuts; real vs scrambled counts at each cut.
- Injections: add templates INTO detrended date-B r of random HB-pool stars
  (seed 777+detector, 120/detector), BEFORE the sec.3-4 search (post-detrend
  injections; stated limitation vs through-detrend). Templates:
  RRc = sinusoid; RRab = zero-mean sawtooth, fast rise fraction 0.15 of cycle,
  scaled to peak-to-peak A_pp drawn log-uniform [0.08,0.60]; P log-uniform in
  [0.20,0.90] d; type 50/50. Recovered = passes C1-C8 (date-A/pixel/known excluded)
  and |f_rec-f_inj| <= 0.6/T_B. Reported vs P bins [0.20-0.35,0.35-0.50,0.50-0.70,0.70-0.90]d
  x A_pp bins, and vs crowding (nearest-neighbour distance from s1 stars nn:
  dense <1.5 arcsec vs sparse >=1.5 arcsec; exact nn units/percentiles printed by script).
- Known-object recovery (positive control, blind pipeline): OGLE-IV RR Lyrae
  (work/lmc/results/ogle_match.csv date B, provenance: OGLE-IV OCVS via code/lmc
  02_ogle_catalog.py; cross-checked vs work/lmcvar/ext/ogle4 ident files in step 08)
  on searched stars: (a) fraction in HB box, (b) fraction passing C1-C8,
  (c) fraction with |f_rec-f_OGLE|<=0.6/T_B, by subtype RRab/RRc/RRd and by crowding bin.
  The pipeline does not use OGLE positions/periods in selection; matching is post-hoc.

## 7. Pixel verification (frozen; top unknown passers, cap 12 by Z, plus 2 known-RRL controls)
Forced aperture photometry on L2 cal cutouts (range requests, calcut_copy),
predicted pixel position per exposure (work/lmc/lc exposures affine, vlib pix_pos logic).
Sample 36 good exposures spread over phase at f_ref (12 near model max decile,
12 near min, 12 mid). Apertures r=2.5 px and r=6 px.
Pass requires ALL:
 P1 pixel r=2.5px series: sinusoid fit at fixed f_ref (plus constant) amplitude
    A_pix/A1_catalogue in [0.4, 2.5] and A_pix > 3 x its formal error;
 P2 bright-minus-faint difference image: peak pixel within 1.0 px of predicted
    centre (after stacking in detector coordinates, recentred per exposure);
 P3 difference-image centroid offset <=1.0 px and single-pixel share <=0.60;
 P4 latent test: no saturated/bright (DQ sat bit or pixel >10x star median flux)
    source at same detector pixel in preceding exposure for the sampled exposures
    (checked on the fetched preceding-exposure cutout for the first sampled exposure;
    recorded; a fail demotes to Tier B/not claim-ready).
Otherwise FAIL/indeterminate is recorded as such. Crowding: nearest reference
star distance and its flux ratio printed for every vetted star; denser than
1.5 arcsec neighbours can only demote, never promote.

## 8. Known-object / novelty checks for unknown passers (post-hoc, logged)
Within 1.0 arcsec (OGLE with 0.5 arcsec median offset removed, as lmcvar):
OGLE-IV RR Lyrae ident (ext/ogle4), OGLE-III rrlyr ident, VMC RRL (Cusano 2021 table
in work/lmcvar/ext), lmcvar catalogue_periodic (any class), VSX/Gaia via
work/lmcvar/sel/xm_*.parquet where available. Skydex index: build_index + match.py
on candidate CSV (control cone 263.03981 73.05540 / AT 2026amvp via tns_mirror).
TNS mirror cone for each candidate. Failures recorded "not checked", never "no match".

## 9. Deliverable and staging
Either (a) Tier-A new candidates with pixel+period+colour+not-known evidence, or
(b) scoped limits: HB pool size, Z0/scrambled counts, OGLE recovery (in-box and
overall), injection recovery vs period/amp/crowding, pixel outcomes.
Draft Skydex entry under skydex/muse_lmcrrlyr/ with house credit ONLY:
discoverer: "@pmcao, Anna Cao, Alex Cao"; found_by/measured_by Muse Ember 1.1 wording
per AGENTS_COMMON. HEADLINE must credit: search carried out by Muse Ember 1.1 (see entry).
Staging script must fail if >95 files or >4 MB total or >150 KB per cutout image.
No git/PR/publishing. HANDOFF.md in work/muse_lmcrrlyr/ kept current.

Amendments after this freeze: appended below with date and reason; no threshold
changes after survivor inspection except via a dated amendment that keeps the
frozen-cut results as the headline.
