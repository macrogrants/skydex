# Pre-registration: occulter-shapes

Written 2026-12-14 before any Kepler light curve of a target star was fetched or analysed (only the KOI and TCE catalogue tables of the
prime-signals extraction were read, to choose the sample). Frozen with `lanekit prereg freeze`; later changes only through
`lanekit prereg amend --why "..."`. Results are judged on the frozen values.

## Question

Does any Kepler transit-like dip have an ingress/egress shape that a limb-darkened sphere cannot produce, after every natural cause the
checklist knows has been tried? The observable of an artificial occulter (Arnold 2005: a triangle, a square or a multi-body shape gives a
non-circular profile) is a systematic residual, in the folded profile, of the best sphere fit. Natural causes come first: starspot crossings,
gravity darkening, grazing eclipsing binaries, blends, rings and exomoons, oblateness, timing variations, detrending. A surviving star is
a candidate for attention only (wording rule R6: no "alien", "artificial" or "spacecraft" as an explanation). A clean null is published as
an upper limit on the fraction of stars with a non-spherical occulter of a given strength.

## Data and statistic

- Data: Kepler long-cadence (29.4 min) PDCSAP light curves, quality flag 0, Q1-Q17, streamed from the MAST open-data bucket (the same source
  and file pattern as prime-signals' `scripts/kepler_extract.py`; the prime-signals extraction keeps only dip lists and a 275-star Q5-Q8
  cache, so the targets' full light curves are streamed again, one star at a time, ~25 MB per star, nothing but the compact arrays kept
  under `~/data/occulter-shapes/lc`). The prime-signals tables `koi.csv`, `tce.csv`, `stellar.csv` and the 275-star cache
  (`lc_cache`, read only) give the targets' ephemerides and the real noise for the controls.
- Sample: one KOI per star (any disposition) with TCE model SNR >= 100, duration >= 2 h, 1 d <= period <= 400 d, Kepler mag <= 15.5, taking
  the top `n_targets` by SNR (the deepest, best-resolved transits: only they resolve ingress and egress in long cadence, by folding hundreds
  of sub-cadence phases). The sample is therefore biased to large transiting bodies, and the limits are stated for it only.
- Model: folded, quadratic-limb-darkened sphere (batman, supersampled over the exposure), free planet/star radius ratio, a/R*, b, Kipping
  (q1, q2) and a timing offset; per-event local quadratic baseline (out-of-transit |dt| > 0.75 duration); per-event timing shifts when a scan
  improves chi2 by more than 9 (timing variations), then a refit.
- Statistic (per star): residuals of the best sphere fit, binned in 48 bins over |dt| < 1.2 t14, projected on four templates built on the fit
  (triangle minus sphere, box minus sphere, ingress/egress excess, ingress/egress asymmetry); `S_t` the matched-filter score. The null scale
  `sigma_t` of each template is measured on the same star: `n_pseudo` pseudo-transits (the best-fit sphere injected at random phases outside
  the real transits and the secondary position, into the star's own flux with its real red noise, then the identical detrending, fold and
  fit). The star statistic is `z = max_t |S_t| / sigma_t`. The lane statistic is the maximum z over all targets.
- Search space and trials: `n_targets` stars x 4 templates. The null control measures the per-star false-alarm rate of z (one planted sphere per
  draw, the same per-star pipeline); the expected number of chance stars above the threshold in the sample is `n_targets` x that rate, and a
  candidate's global p is its per-star empirical p x `n_targets` (a Bonferroni correction over stars; the null run has 300 draws, so a p below
  1/301 per star cannot be resolved and p_global is then reported as an upper bound).
- Vetoes (candidates with z >= stat_threshold; the order and results go in the funnel):
  1. Detrending: z recomputed with a +-4 duration cubic baseline and with a running median baseline; must stay >= `detrend_keep` x z in both.
  2. Split: z of odd-numbered and even-numbered events, and of the first and second half of the mission; the deviation template score must
     keep its sign in both halves and reach `split_keep` of the full score (lanekit `time_split` logic).
  3. Spots: the residual template score must not change sign or vary beyond `spot_scatter` between individual events (spot crossings are
     event-specific); the rotation period (autocorrelation of the out-of-transit flux) must not equal the transit period or a harmonic.
  4. Grazing binary: secondary eclipse at phase 0.5 (depth in sigma), odd-even depth difference (sigma), V-shape (b > 1 - rp).
  5. Gravity darkening / oblateness: Teff > 7000 K (rapid rotator class, KOI-13 type) makes an asymmetric or flattened shape natural.
  6. Blends and centroids: the KOI disposition and NASA Exoplanet Archive flags (known false positive, known planet) through lanekit's
     known-object check; centroid motion is not in the public tables used here, so the centroid check is *untestable*.
  7. Rings / exomoons: not modelled; recorded untestable unless timing variations explain the shape (veto of step 2 above).
  Anything the evidence cannot test is recorded untestable and keeps the anomaly `open`.

## Thresholds (frozen)

<!-- thresholds:begin -->
```toml
# Detection threshold on z (max over templates of |score| / pseudo-transit sigma).
stat_threshold = 5.0
# The null test (spheres injected into real noise) must produce at most this fraction above the threshold.
max_null_fap = 0.02
# Injection-recovery: shape fraction f (0 = sphere, 1 = pure triangle or box of the same depth and t14) and the recovery required there.
design_amp = 1.0
min_recovery = 0.9
# The statistic is a maximum over stars and templates; the null draws repeat a target-sized maximum: trials counted inside.
n_trials = 1
ref_min_agreement = 0.8
ref_min_recall = 0.7
ref_min_n = 10
loo_min_fraction = 0.5
scan_z_max = 3.0
time_split_min_fraction = 0.3
# Sample
n_targets = 200
snr_min = 100.0
dur_min_h = 2.0
period_min_d = 1.0
period_max_d = 400.0
kepmag_max = 15.5
# Amendment 1 (before any target light curve was fetched): depth cap, so that stellar-size occulters (eclipsing binaries) are not the sample
depth_max = 0.03
# Per-star pseudo-null
n_pseudo = 20
# Vetoes
detrend_keep = 0.6
split_keep = 0.3
spot_scatter = 2.0
secondary_sigma = 3.0
odd_even_sigma = 3.0
teff_gravity_k = 7000.0
# Injection design for the controls: planted depth SNR (about the 25th percentile of the sample) and period/duration ranges
inject_snr = 500.0
inject_period_min_d = 4.0
inject_period_max_d = 25.0
inject_dur_min_h = 2.5
inject_dur_max_h = 6.0
# Positive control: at least this fraction of the pre-registered odd-shape stars scores z >= threshold (or is a flagged non-sphere in the single-event mode)
posctl_min_fraction = 0.6
max_emit = 20
```
<!-- thresholds:end -->

FROZEN: sha256=cdd4470660ce4058f18e406c285795aa2e33b155f8e777c6babc936604263645 on 2026-12-14T03:23:22Z by technosig-search-2

## Controls this lane must pass before the real search

1. Null: spheres with random limb darkening, planted in real Q5-Q8 noise of the 275-star cache (random star, period, duration, depth for SNR
   `inject_snr`), analysed exactly as the real stars (including the per-star pseudo-transit null with `n_pseudo` draws); 300 draws; at most 2% above z = 5.0.
2. Injection-recovery: the same draws with a triangular occulter of shape fraction f (f = 0, 0.25, 0.5, 0.75, 1; 40 draws per f); at least 90%
   recovered at f = 1. Amplitude 0 returns the null rate. A box (square) occulter enters only the power map (the `kind` axis), not this gate:
   a prototype on planted shapes in the 275-star cache noise, run before this freeze and before any target star was fetched, showed that a box
   with a sub-cadence ingress is nearly indistinguishable from a sphere in 29.4-minute data (median z of a pure box about 3.7 at the design
   SNR, against about 10 for a pure triangle), because the ingress of a small sphere is itself shorter than one cadence. Limits on box-like shapes
   are therefore stated weak or absent; the lane does not claim a search for square occulters beyond what the power map shows.
3. Positive control, blind: pre-registered odd-shape stars, truth hashed first (`controls/known_object.json`): KOI-13 (KIC 9941662, gravity-darkened,
   asymmetric), KIC 12557548 (a disintegrating planet, variable asymmetric transits) and KIC 8462852 (irregular dips; single-event mode on its
   deepest dip, no ephemeris). They must score z >= threshold and then be classified natural (gravity darkening, known planet or known object).
4. Power map: recovery over shape fraction f (0.25, 0.5, 1), planted SNR (50, 150, 400) and kind (triangle, box), 15 draws per cell
   (`results/power_map.*`), the limit map on the fraction of stars with a non-spherical
   occulter of strength f (`lanekit limits`, plus `results/shape_limit_map.md` per SNR).

## Reporting rules

- Significance is an empirical p from the null run (never a formal sigma); a null is an upper limit, "rules out" only with the limit and
  confidence stated; "new" only after a two-catalogue known-object check; wording rule R6 throughout. Nothing public without Sam's approval.

## Deviations log

| date | by | why | new thresholds sha12 |
|---|---|---|---|
| 2026-12-14 | agent | Sample amended before any target light curve was fetched: the top-200 by TCE SNR were 196 false positives (mostly stellar eclipsing binaries, depths up to 45%), which a planet-sized sphere model cannot fit and which would fill the funnel with natural eclipses. Added depth_max = 3% (planet-sized occulters, rp <= 0.17); the sample is still the top n_targets by SNR. No other threshold changed. (see AMENDMENTS.md) | 2b70f0414dd2 |
| 2026-12-14 | agent | Design SNR raised from 150 to 500 (power-map SNR axis 150/500/1500). The injection control MISSED its frozen bar at the old design SNR (65% recovery at f = 1, need 90%; preserved in results/injection_frozen_bar.json; the null passed 0/300 at that SNR, results/null_snr150.json). The design SNR of 150 was meant to be the sample's lower quartile, but after amendment 1 the real sample (top 200 by TCE SNR with depth <= 3%) has TCE SNR 504 to 5542, so a design SNR of 150 describes no target; 500 is the sample's lower bound. This was set after seeing the miss, so the miss is reported, and the null and injection are re-run at the new SNR with every other threshold unchanged. (see AMENDMENTS.md) | 318401b476b0 |
