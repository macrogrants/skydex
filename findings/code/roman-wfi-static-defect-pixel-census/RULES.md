# muse_hotpix RULES - FROZEN 2026-12-12 (before any counting for this census; write time recorded in HANDOFF)
Amendments after this file must be dated with reason. No candidate/Source claims: instrumental measurement only.

## Novelty check FIRST (2026-12-12, before freezing)
- cosmicrate (PR923 merged): transient sharp events (single-exposure, sig>=12, star/CR cuts).
  It EXCLUDED static pixels: DQ HOT(2048)/WARM(4096) maps, static-DNU >=3/4, persistent-seed >=3/4.
  It published only pilot wfi01 static-map counts (HOT 81190 px, WARM 129620 px, identical P1/P2) as an
  exclusion, NOT a per-detector static-defect census, tiers, DQ-overlap recovery/false rates, or time stability.
- persistence (PR920): latent-image decay after bright stars (lag1/lag2), sky-position pixels, not detector-static defects.
- skydex roman-wfi-hot-pixel-false-transients: SIX individual false-transient pixels (WFI01/04/10/11) traced case-by-case.
  Not a census. warm-pixel-companion followup: one source. No other static-defect census found in skydex_repo findings titles/content grep.
Conclusion: no duplicate static-defect census exists. Distinct scope = empirical persistent-pixel census in detector
coordinates across programs, per detector, cross-checked against measured DQ static maps (not assumed).

## Frozen primary sample (exact exposures, from data/index/exposures_<prog>.csv inventory 2026-12-12; all 18 detectors wfi01-wfi18 each; 108 det-exp)
Program 1084 F158 294.10974s (PFAC):
  E1 2026-10-14 r0108408002001001001_0001
  E2 2026-10-29 r0108409001001001001_0001
  E3 2026-12-01 r0108413002001002001_0001   (roll differs from E1/E2: sky moves in detector coords)
Program 1049 F158 60.08694s (COSMOS):
  E4 2026-10-24 r0104901001001002001_0001
  E5 2026-11-12 r0104902002001002001_0001
  E6 2026-12-08 r0104903003001002001_0001
6 exposures/detector, 18 detectors = 108 det-exp. Different programs/fields/exposure times: a sky source cannot
persist at the same detector pixel across E1-E6 (different pointings/fields), unlike transient CRs (cosmicrate boundary).
Order for splits: early = E1,E4,E2 ; late = E5,E3,E6 (by date). Program split: 1084={E1,E2,E3}, 1049={E4,E5,E6}.

## Frozen second-filter subset (validation only, 12 det-exp)
1084 F184 2026-10-14 r0108408001001002001_0001 and 1049 F062 2026-10-24 r0104901001001001001_0001,
detectors wfi01,wfi04,wfi07,wfi10,wfi13,wfi16 only. Fraction of primary empirical-static pixels seed-positive there.

## Frozen per-exposure seed definition (DQ-blind; DQ read afterwards. roman data/err/dq, 4088x4088)
Valid: finite data and err, err>0, interior 2px border excluded.
neigh_med = 3x3 median of data (centre-included median equals 8-neighbour median for an isolated spike).
excN = data - neigh_med; sigN = excN/err.
Seed pixel (all): local maximum in 3x3; sigN>=10; neigh_max_ratio=(max of 8 neighbours - neigh_med)/excN <=0.35;
sum3_ratio=(3x3 sum of excN)/excN <=1.90.
Loose list saved per det-exp: same cuts with sigN>=5 (for RTN low-state and persistence counts); headline uses >=10.
Inverted control: identical code on -data (same err), sig>=10; persistent inverted reported separately (cold/low pixels expected).

## Frozen static / tier / RTN definitions (detector coordinates, primary 6 exposures)
- Empirical static: seed (sig>=10) in >=5 of 6 primary exposures at same (detector,y,x).
- HOT-empirical: static AND median sigN over seed exposures >=20.
- WARM-empirical: static AND 10<=median sigN<20.
- Also report counts for >=6/6 and >=4/6 (sensitivity, not headline).
- RTN-like switching candidate (labelled candidate, NOT proven RTN with 6 sparse epochs): seed in 2-4 of 6,
  loose-list (sig>=5) in >=2, at least 2 exposures absent from loose list (sig<5 state), and
  max(excN over seed exposures) >= 3 x (largest excN upper-bound proxy: use max loose/absent bound 5*err at that pixel
  in absent exposures - recorded as a bound, stated as such).
- Transient-like: seed in exactly 1 of 6 (cosmicrate-like control population; not a static defect).

## Frozen DQ cross-check (measured, per detector)
Per det-exp DQ bit counts for bits 1(DO_NOT_USE),4(JUMP_DET),32,128,2048(HOT),4096(WARM), and LOW_QE/other bits as present.
Static-DQ pixel: bit set in >=5 of 6 primary exposures (same pixel/detector). Report per detector: static-HOT, static-WARM,
static-DNU counts/fractions; whether HOT/WARM static maps are identical across exposures (Jaccard E1 vs E6 etc).
Overlap (per detector and pooled):
 recovery_any = empirical-static pixels with any static bit in {HOT,WARM,DNU} / all empirical-static
 recovery_HOTWARM = same with {HOT,WARM}
 false_rate_HOTWARM = static HOT|WARM pixels not empirical-static / all static HOT|WARM
Cross-tabs by tier (hot/warm empirical x DQ class) reported. No assumption that DQ maps are complete or correct.

## Frozen controls / stability
- Inverted persistent >=5/6 count per detector (expect cold pixels, reported as control, not hot).
- Analytic random-persistence expectation: from per-det-exp seed fractions p_i, P(>=5/6 by chance) per pixel x Npix per detector.
- Time split: A=seed>=2/3 in early{E1,E4,E2}, B=seed>=2/3 in late{E5,E3,E6}; report |A|,|B|,|A&B|, overlap fractions.
- Program split: seed>=2/3 in 1084 trio vs >=2/3 in 1049 trio; overlap reported (sky cannot persist across programs).
- Planted proof (first primary det-exp, in-memory only): single-pixel spikes at sig 12/20/40 at sky-empty pixels and
  3x3 PSF-like stamps; report seed recovery/rejection. Planted pixels excluded from census (flagged coords).

## Machine / deliverables
1 computing worker; nice -n 19 ionice -c3; OMP/OPENBLAS/MKL/NUMEXPR threads=1 set in shell and at top of scripts before numpy;
load gate: check 1-min load before EACH det-exp launch/download-parse, start only if <27, 1 worker only;
range reads only (calio pattern copied into own code dir); frames never written to disk; delete nothing retained except in-memory arrays;
retained: per-det-exp loose-seed npz + DQ bit-count/static masks compressed npz per detector (small), tables, figures.
Own folders only: code/muse_hotpix, work/muse_hotpix, skydex/muse_hotpix. No git/PR/publishing. No candidate claims.
Draft entry (if completed): measurement/limits entry, house credit Muse Ember 1.1 only, staging limits <=95 files/<4MB with in-script failure, planted bad-path test.

## Amendment A1 - 2026-12-12 (before any census counting; clarifies RTN amplitude test to saved quantities)
RTN amplitude condition implemented as: among loose-list (sig>=5) exposures at that pixel, max(sigN)/min(sigN) >= 3.
The 5*err absent-state bound in the frozen text is not saved per-pixel for absent exposures; the loose-sig ratio is
the pre-registered operational substitute and is labelled as such in all outputs. All other definitions unchanged.

## Amendment A2 - 2026-12-12 (after v1 census run, BEFORE any static analysis; planted-control failure)
V1 planted proof recovered only 1/30 single-pixel spikes. Diagnosis on one det-exp (work/muse_hotpix/diag1.py):
scipy median_filter/uniform_filter propagate NaN, so sum3_ratio was NaN at most planted pixels and seeds near
non-finite pixels were lost. V1 seed lists are INVALID and archived under work/muse_hotpix/v1_nanbug/ (not analysed).
Fix: non-finite data/err are filled with the finite median ONLY for filter arithmetic; the candidate valid mask
still requires original finite data/err. Frozen thresholds/sample/definitions unchanged. Census rerun fresh (v2).
Sensitivity addition to analysis (not a headline change): also report loose-persistent counts (sig>=5 in >=5/6).
