# muse_readnoise Amendment 1 - 2026-12-13 (compute optimisation, before aggregates)

Written after timing/profile of the first 3 frames only (1049 F062
wfi01-wfi03; no aggregate, per-detector, per-filter or scaling value was
looked at, and those 3 frames are discarded and recomputed). Estimator
definitions are unchanged in meaning; only the pair sample and arithmetic
precision change:

1. Lag pair estimators (lag-1 primary, lag-2 diagnostic, bands, shuffle and
   synthetic controls) now use neighbouring pairs whose start coordinate is
   even in both axes (stride 2), i.e. one quarter of the same-block
   neighbouring pairs (~3M pairs/frame instead of ~12M). With 128-px blocks
   (even width) every even-start pair is automatically same-block. Statistical
   precision of rho (SE ~0.0006) and of the robust pair-difference sigma is
   negligible compared with frame-to-frame scatter. The planted test is
   re-run under the amended estimator and must still pass both frozen criteria.
2. Medians/MADs computed in float32 (the native dtype of L2 data and of the
   block residuals) instead of float64 copies. No definition change.
3. Pipeline err/var_poisson medians computed on usable pixels on a
   every-4th-pixel grid (~0.9M pixels) instead of all usable pixels;
   float16 storage makes full-grid medians meaningless beyond this precision.
Sample, masking, controls, anomaly flags, gates and deliverables unchanged.
