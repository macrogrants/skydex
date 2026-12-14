---
id: roman-commissioning-ecliptic-per-pixel-flat-gain-measurement
name: "Roman commissioning: per-pixel flat-field gain measurement in ecliptic programs 1020 and 1083"
short_description: "Native-pixel H8 split-half flat covariance per texp class in ecliptic 1020/1083 vs shift/shuffle nulls"
claim: "Per-pixel (native 4088x4088, 8x8-px high-pass) residual flat-field gain deviations are measured in the Roman commissioning ecliptic programs 1020 and 1083 from source-masked L2 cal pixels, in a sample frozen on 2026-12-14 before measurement: the 64 exposures, 1152 detector-exposures, block grids and planes of the frozen ecliptic sky-flat sample are reused read-only (1020 T307: 28 exposures over 4 epochs; 1020 T120: 21 strip units on one date; 1083 T294: 15 strip units on one date; 18 detectors), and each detector-exposure scalar level and plane is removed before stacking in the detector frame. Exposure-time classes are NEVER pooled: P1020_T120 (120.17 s), P1020_T307 (306.76 s) and P1083_T294 (294.11 s) are separate populations throughout, and a 1020 cross-texp correlation is reported descriptively only, gating nothing. Source masking is frozen: primary mask is the union of all L4 catalogue bounding boxes expanded by 2 px, with a bright variant dilating mag<19 boxes by 8 px per side, plus a frozen two-pass 5-sigma clip on the fractional residual. The gated amplitude per (program,texp_class,filter,detector) is the split-half covariance of the H8 high-pass half-stacks (local 8x8 block means removed, so the 128-px-block term measured by the ecliptic sky-flat search is excluded by construction), tested against circular-shift and permutation nulls, a 16-tile breadth gate, the bright-dilation variant, cross-detector and same-class cross-filter correlations, a median-stack pixel verification, and a seeded planted per-pixel pattern recovery. T120 and T294 are single-date strip classes: their reproducibility is across strip positions on one date, NOT cross-epoch, and only P1020_T307 supports a cross-epoch statement. L2 cal products are already pipeline flat-corrected, so this measures RESIDUAL per-pixel gain deviations remaining in the public cal products as traced by masked sky background, not the absolute quantum-efficiency flat. RESULT: 338 of 338 measurable groups pass all frozen gates (1020 P1020_T120 F062 wfi01 covRMS 9.06e-3 r_h 0.0103, 1020 P1020_T120 F062 wfi02 covRMS 7.78e-3 r_h 0.0085, 1020 P1020_T120 F062 wfi03 covRMS 8.39e-3 r_h 0.0094, 1020 P1020_T120 F062 wfi04 covRMS 8.28e-3 r_h 0.0088, 1020 P1020_T120 F062 wfi05 covRMS 8.60e-3 r_h 0.0105, 1020 P1020_T120 F062 wfi06 covRMS 8.54e-3 r_h 0.0103, 1020 P1020_T120 F062 wfi07 covRMS 7.64e-3 r_h 0.0087, 1020 P1020_T120 F062 wfi08 covRMS 7.41e-3 r_h 0.0081, 1020 P1020_T120 F062 wfi09 covRMS 7.97e-3 r_h 0.0089, 1020 P1020_T120 F062 wfi10 covRMS 9.37e-3 r_h 0.0125, 1020 P1020_T120 F062 wfi11 covRMS 7.99e-3 r_h 0.0092, 1020 P1020_T120 F062 wfi12 covRMS 8.36e-3 r_h 0.0097, 1020 P1020_T120 F062 wfi13 covRMS 7.87e-3 r_h 0.0087, 1020 P1020_T120 F062 wfi14 covRMS 7.59e-3 r_h 0.0082, 1020 P1020_T120 F062 wfi15 covRMS 7.40e-3 r_h 0.0080, 1020 P1020_T120 F062 wfi16 covRMS 7.16e-3 r_h 0.0080, 1020 P1020_T120 F062 wfi17 covRMS 7.28e-3 r_h 0.0086, 1020 P1020_T120 F062 wfi18 covRMS 8.77e-3 r_h 0.0109, 1020 P1020_T120 F087 wfi01 covRMS 9.56e-3 r_h 0.0105, 1020 P1020_T120 F087 wfi02 covRMS 7.87e-3 r_h 0.0085, 1020 P1020_T120 F087 wfi03 covRMS 8.98e-3 r_h 0.0102, 1020 P1020_T120 F087 wfi04 covRMS 8.75e-3 r_h 0.0096, 1020 P1020_T120 F087 wfi05 covRMS 9.00e-3 r_h 0.0110, 1020 P1020_T120 F087 wfi06 covRMS 9.09e-3 r_h 0.0109, 1020 P1020_T120 F087 wfi07 covRMS 7.88e-3 r_h 0.0087, 1020 P1020_T120 F087 wfi08 covRMS 7.84e-3 r_h 0.0087, 1020 P1020_T120 F087 wfi09 covRMS 7.72e-3 r_h 0.0081, 1020 P1020_T120 F087 wfi10 covRMS 9.68e-3 r_h 0.0125, 1020 P1020_T120 F087 wfi11 covRMS 8.36e-3 r_h 0.0095, 1020 P1020_T120 F087 wfi12 covRMS 8.33e-3 r_h 0.0091, 1020 P1020_T120 F087 wfi13 covRMS 8.23e-3 r_h 0.0090, 1020 P1020_T120 F087 wfi14 covRMS 8.05e-3 r_h 0.0091, 1020 P1020_T120 F087 wfi15 covRMS 8.57e-3 r_h 0.0100, 1020 P1020_T120 F087 wfi16 covRMS 7.25e-3 r_h 0.0076, 1020 P1020_T120 F087 wfi17 covRMS 7.38e-3 r_h 0.0083, 1020 P1020_T120 F087 wfi18 covRMS 9.02e-3 r_h 0.0108, 1020 P1020_T120 F106 wfi01 covRMS 7.62e-3 r_h 0.0099, 1020 P1020_T120 F106 wfi02 covRMS 6.76e-3 r_h 0.0087, 1020 P1020_T120 F106 wfi03 covRMS 7.64e-3 r_h 0.0102, 1020 P1020_T120 F106 wfi04 covRMS 7.56e-3 r_h 0.0103, 1020 P1020_T120 F106 wfi05 covRMS 7.35e-3 r_h 0.0104, 1020 P1020_T120 F106 wfi06 covRMS 7.81e-3 r_h 0.0108, 1020 P1020_T120 F106 wfi07 covRMS 6.44e-3 r_h 0.0083, 1020 P1020_T120 F106 wfi08 covRMS 6.57e-3 r_h 0.0084, 1020 P1020_T120 F106 wfi09 covRMS 6.71e-3 r_h 0.0086, 1020 P1020_T120 F106 wfi10 covRMS 8.34e-3 r_h 0.0130, 1020 P1020_T120 F106 wfi11 covRMS 6.95e-3 r_h 0.0090, 1020 P1020_T120 F106 wfi12 covRMS 6.90e-3 r_h 0.0089, 1020 P1020_T120 F106 wfi13 covRMS 7.04e-3 r_h 0.0091, 1020 P1020_T120 F106 wfi14 covRMS 6.79e-3 r_h 0.0090, 1020 P1020_T120 F106 wfi15 covRMS 6.91e-3 r_h 0.0086, 1020 P1020_T120 F106 wfi16 covRMS 6.11e-3 r_h 0.0074, 1020 P1020_T120 F106 wfi17 covRMS 6.42e-3 r_h 0.0085, 1020 P1020_T120 F106 wfi18 covRMS 7.28e-3 r_h 0.0104, 1020 P1020_T120 F129 wfi01 covRMS 8.19e-3 r_h 0.0108, 1020 P1020_T120 F129 wfi02 covRMS 7.00e-3 r_h 0.0086, 1020 P1020_T120 F129 wfi03 covRMS 7.80e-3 r_h 0.0098, 1020 P1020_T120 F129 wfi04 covRMS 7.81e-3 r_h 0.0102, 1020 P1020_T120 F129 wfi05 covRMS 7.66e-3 r_h 0.0105, 1020 P1020_T120 F129 wfi06 covRMS 7.99e-3 r_h 0.0104, 1020 P1020_T120 F129 wfi07 covRMS 6.87e-3 r_h 0.0087, 1020 P1020_T120 F129 wfi08 covRMS 6.73e-3 r_h 0.0082, 1020 P1020_T120 F129 wfi09 covRMS 7.16e-3 r_h 0.0091, 1020 P1020_T120 F129 wfi10 covRMS 8.72e-3 r_h 0.0132, 1020 P1020_T120 F129 wfi11 covRMS 7.42e-3 r_h 0.0096, 1020 P1020_T120 F129 wfi12 covRMS 7.42e-3 r_h 0.0096, 1020 P1020_T120 F129 wfi13 covRMS 7.33e-3 r_h 0.0091, 1020 P1020_T120 F129 wfi14 covRMS 7.11e-3 r_h 0.0091, 1020 P1020_T120 F129 wfi15 covRMS 7.15e-3 r_h 0.0086, 1020 P1020_T120 F129 wfi16 covRMS 6.68e-3 r_h 0.0081, 1020 P1020_T120 F129 wfi17 covRMS 6.84e-3 r_h 0.0090, 1020 P1020_T120 F129 wfi18 covRMS 7.74e-3 r_h 0.0112, 1020 P1020_T120 F158 wfi01 covRMS 8.07e-3 r_h 0.0102, 1020 P1020_T120 F158 wfi02 covRMS 6.67e-3 r_h 0.0079, 1020 P1020_T120 F158 wfi03 covRMS 7.71e-3 r_h 0.0098, 1020 P1020_T120 F158 wfi04 covRMS 7.78e-3 r_h 0.0101, 1020 P1020_T120 F158 wfi05 covRMS 7.58e-3 r_h 0.0103, 1020 P1020_T120 F158 wfi06 covRMS 7.79e-3 r_h 0.0101, 1020 P1020_T120 F158 wfi07 covRMS 6.64e-3 r_h 0.0081, 1020 P1020_T120 F158 wfi08 covRMS 6.70e-3 r_h 0.0081, 1020 P1020_T120 F158 wfi09 covRMS 7.08e-3 r_h 0.0089, 1020 P1020_T120 F158 wfi10 covRMS 8.94e-3 r_h 0.0138, 1020 P1020_T120 F158 wfi11 covRMS 7.04e-3 r_h 0.0087, 1020 P1020_T120 F158 wfi12 covRMS 7.19e-3 r_h 0.0090, 1020 P1020_T120 F158 wfi13 covRMS 7.28e-3 r_h 0.0090, 1020 P1020_T120 F158 wfi14 covRMS 7.23e-3 r_h 0.0095, 1020 P1020_T120 F158 wfi15 covRMS 7.31e-3 r_h 0.0091, 1020 P1020_T120 F158 wfi16 covRMS 6.81e-3 r_h 0.0085, 1020 P1020_T120 F158 wfi17 covRMS 7.02e-3 r_h 0.0094, 1020 P1020_T120 F158 wfi18 covRMS 7.69e-3 r_h 0.0108, 1020 P1020_T120 F184 wfi01 covRMS 10.80e-3 r_h 0.0105, 1020 P1020_T120 F184 wfi02 covRMS 8.76e-3 r_h 0.0081, 1020 P1020_T120 F184 wfi03 covRMS 10.43e-3 r_h 0.0102, 1020 P1020_T120 F184 wfi04 covRMS 9.56e-3 r_h 0.0089, 1020 P1020_T120 F184 wfi05 covRMS 10.10e-3 r_h 0.0106, 1020 P1020_T120 F184 wfi06 covRMS 10.75e-3 r_h 0.0110, 1020 P1020_T120 F184 wfi07 covRMS 9.10e-3 r_h 0.0088, 1020 P1020_T120 F184 wfi08 covRMS 8.84e-3 r_h 0.0081, 1020 P1020_T120 F184 wfi09 covRMS 9.02e-3 r_h 0.0082, 1020 P1020_T120 F184 wfi10 covRMS 10.86e-3 r_h 0.0120, 1020 P1020_T120 F184 wfi11 covRMS 9.49e-3 r_h 0.0093, 1020 P1020_T120 F184 wfi12 covRMS 9.28e-3 r_h 0.0086, 1020 P1020_T120 F184 wfi13 covRMS 9.49e-3 r_h 0.0088, 1020 P1020_T120 F184 wfi14 covRMS 9.19e-3 r_h 0.0090, 1020 P1020_T120 F184 wfi15 covRMS 9.45e-3 r_h 0.0087, 1020 P1020_T120 F184 wfi16 covRMS 8.84e-3 r_h 0.0082, 1020 P1020_T120 F184 wfi17 covRMS 8.66e-3 r_h 0.0083, 1020 P1020_T120 F184 wfi18 covRMS 10.27e-3 r_h 0.0108, 1020 P1020_T120 F213 wfi01 covRMS 6.34e-3 r_h 0.0158, 1020 P1020_T120 F213 wfi02 covRMS 5.46e-3 r_h 0.0122, 1020 P1020_T120 F213 wfi03 covRMS 6.15e-3 r_h 0.0136, 1020 P1020_T120 F213 wfi04 covRMS 6.20e-3 r_h 0.0153, 1020 P1020_T120 F213 wfi05 covRMS 5.93e-3 r_h 0.0144, 1020 P1020_T120 F213 wfi06 covRMS 6.16e-3 r_h 0.0137, 1020 P1020_T120 F213 wfi07 covRMS 5.04e-3 r_h 0.0103, 1020 P1020_T120 F213 wfi08 covRMS 5.69e-3 r_h 0.0128, 1020 P1020_T120 F213 wfi09 covRMS 5.55e-3 r_h 0.0118, 1020 P1020_T120 F213 wfi10 covRMS 7.16e-3 r_h 0.0214, 1020 P1020_T120 F213 wfi11 covRMS 5.84e-3 r_h 0.0138, 1020 P1020_T120 F213 wfi12 covRMS 6.21e-3 r_h 0.0146, 1020 P1020_T120 F213 wfi13 covRMS 6.32e-3 r_h 0.0163, 1020 P1020_T120 F213 wfi14 covRMS 5.56e-3 r_h 0.0128, 1020 P1020_T120 F213 wfi15 covRMS 5.52e-3 r_h 0.0113, 1020 P1020_T120 F213 wfi16 covRMS 5.28e-3 r_h 0.0114, 1020 P1020_T120 F213 wfi17 covRMS 5.83e-3 r_h 0.0143, 1020 P1020_T120 F213 wfi18 covRMS 6.18e-3 r_h 0.0148, 1020 P1020_T307 F062 wfi01 covRMS 5.16e-3 r_h 0.0230, 1020 P1020_T307 F062 wfi02 covRMS 4.65e-3 r_h 0.0195, 1020 P1020_T307 F062 wfi03 covRMS 5.13e-3 r_h 0.0228, 1020 P1020_T307 F062 wfi04 covRMS 5.19e-3 r_h 0.0230, 1020 P1020_T307 F062 wfi05 covRMS 5.12e-3 r_h 0.0234, 1020 P1020_T307 F062 wfi06 covRMS 4.78e-3 r_h 0.0206, 1020 P1020_T307 F062 wfi07 covRMS 4.30e-3 r_h 0.0171, 1020 P1020_T307 F062 wfi08 covRMS 4.77e-3 r_h 0.0207, 1020 P1020_T307 F062 wfi09 covRMS 4.81e-3 r_h 0.0203, 1020 P1020_T307 F062 wfi10 covRMS 6.26e-3 r_h 0.0363, 1020 P1020_T307 F062 wfi11 covRMS 4.88e-3 r_h 0.0218, 1020 P1020_T307 F062 wfi12 covRMS 4.71e-3 r_h 0.0199, 1020 P1020_T307 F062 wfi13 covRMS 4.64e-3 r_h 0.0204, 1020 P1020_T307 F062 wfi14 covRMS 4.79e-3 r_h 0.0205, 1020 P1020_T307 F062 wfi15 covRMS 4.48e-3 r_h 0.0183, 1020 P1020_T307 F062 wfi16 covRMS 4.49e-3 r_h 0.0199, 1020 P1020_T307 F062 wfi17 covRMS 4.49e-3 r_h 0.0202, 1020 P1020_T307 F062 wfi18 covRMS 4.49e-3 r_h 0.0179, 1020 P1020_T307 F087 wfi01 covRMS 5.24e-3 r_h 0.0231, 1020 P1020_T307 F087 wfi02 covRMS 4.73e-3 r_h 0.0197, 1020 P1020_T307 F087 wfi03 covRMS 5.25e-3 r_h 0.0230, 1020 P1020_T307 F087 wfi04 covRMS 5.27e-3 r_h 0.0234, 1020 P1020_T307 F087 wfi05 covRMS 5.14e-3 r_h 0.0233, 1020 P1020_T307 F087 wfi06 covRMS 4.96e-3 r_h 0.0208, 1020 P1020_T307 F087 wfi07 covRMS 4.49e-3 r_h 0.0182, 1020 P1020_T307 F087 wfi08 covRMS 4.90e-3 r_h 0.0213, 1020 P1020_T307 F087 wfi09 covRMS 4.88e-3 r_h 0.0206, 1020 P1020_T307 F087 wfi10 covRMS 6.43e-3 r_h 0.0368, 1020 P1020_T307 F087 wfi11 covRMS 5.04e-3 r_h 0.0224, 1020 P1020_T307 F087 wfi12 covRMS 4.81e-3 r_h 0.0199, 1020 P1020_T307 F087 wfi13 covRMS 4.85e-3 r_h 0.0214, 1020 P1020_T307 F087 wfi14 covRMS 4.87e-3 r_h 0.0210, 1020 P1020_T307 F087 wfi15 covRMS 4.63e-3 r_h 0.0186, 1020 P1020_T307 F087 wfi16 covRMS 4.49e-3 r_h 0.0189, 1020 P1020_T307 F087 wfi17 covRMS 4.61e-3 r_h 0.0208, 1020 P1020_T307 F087 wfi18 covRMS 4.74e-3 r_h 0.0198, 1020 P1020_T307 F106 wfi01 covRMS 4.78e-3 r_h 0.0229, 1020 P1020_T307 F106 wfi02 covRMS 4.33e-3 r_h 0.0197, 1020 P1020_T307 F106 wfi03 covRMS 4.94e-3 r_h 0.0239, 1020 P1020_T307 F106 wfi04 covRMS 4.82e-3 r_h 0.0237, 1020 P1020_T307 F106 wfi05 covRMS 4.88e-3 r_h 0.0251, 1020 P1020_T307 F106 wfi06 covRMS 4.68e-3 r_h 0.0215, 1020 P1020_T307 F106 wfi07 covRMS 4.09e-3 r_h 0.0181, 1020 P1020_T307 F106 wfi08 covRMS 4.56e-3 r_h 0.0216, 1020 P1020_T307 F106 wfi09 covRMS 4.49e-3 r_h 0.0206, 1020 P1020_T307 F106 wfi10 covRMS 6.24e-3 r_h 0.0408, 1020 P1020_T307 F106 wfi11 covRMS 4.63e-3 r_h 0.0222, 1020 P1020_T307 F106 wfi12 covRMS 4.46e-3 r_h 0.0206, 1020 P1020_T307 F106 wfi13 covRMS 4.54e-3 r_h 0.0220, 1020 P1020_T307 F106 wfi14 covRMS 4.54e-3 r_h 0.0218, 1020 P1020_T307 F106 wfi15 covRMS 4.40e-3 r_h 0.0194, 1020 P1020_T307 F106 wfi16 covRMS 4.24e-3 r_h 0.0196, 1020 P1020_T307 F106 wfi17 covRMS 4.31e-3 r_h 0.0210, 1020 P1020_T307 F106 wfi18 covRMS 4.36e-3 r_h 0.0202, 1020 P1020_T307 F129 wfi01 covRMS 4.66e-3 r_h 0.0235, 1020 P1020_T307 F129 wfi02 covRMS 4.27e-3 r_h 0.0200, 1020 P1020_T307 F129 wfi03 covRMS 4.78e-3 r_h 0.0235, 1020 P1020_T307 F129 wfi04 covRMS 4.74e-3 r_h 0.0243, 1020 P1020_T307 F129 wfi05 covRMS 4.67e-3 r_h 0.0243, 1020 P1020_T307 F129 wfi06 covRMS 4.54e-3 r_h 0.0210, 1020 P1020_T307 F129 wfi07 covRMS 4.03e-3 r_h 0.0185, 1020 P1020_T307 F129 wfi08 covRMS 4.49e-3 r_h 0.0219, 1020 P1020_T307 F129 wfi09 covRMS 4.42e-3 r_h 0.0211, 1020 P1020_T307 F129 wfi10 covRMS 6.13e-3 r_h 0.0416, 1020 P1020_T307 F129 wfi11 covRMS 4.53e-3 r_h 0.0225, 1020 P1020_T307 F129 wfi12 covRMS 4.38e-3 r_h 0.0209, 1020 P1020_T307 F129 wfi13 covRMS 4.42e-3 r_h 0.0218, 1020 P1020_T307 F129 wfi14 covRMS 4.50e-3 r_h 0.0225, 1020 P1020_T307 F129 wfi15 covRMS 4.30e-3 r_h 0.0193, 1020 P1020_T307 F129 wfi16 covRMS 4.23e-3 r_h 0.0202, 1020 P1020_T307 F129 wfi17 covRMS 4.28e-3 r_h 0.0216, 1020 P1020_T307 F129 wfi18 covRMS 4.21e-3 r_h 0.0205, 1020 P1020_T307 F158 wfi01 covRMS 4.70e-3 r_h 0.0234, 1020 P1020_T307 F158 wfi02 covRMS 4.31e-3 r_h 0.0205, 1020 P1020_T307 F158 wfi03 covRMS 4.81e-3 r_h 0.0241, 1020 P1020_T307 F158 wfi04 covRMS 4.78e-3 r_h 0.0246, 1020 P1020_T307 F158 wfi05 covRMS 4.69e-3 r_h 0.0245, 1020 P1020_T307 F158 wfi06 covRMS 4.49e-3 r_h 0.0208, 1020 P1020_T307 F158 wfi07 covRMS 4.01e-3 r_h 0.0183, 1020 P1020_T307 F158 wfi08 covRMS 4.52e-3 r_h 0.0223, 1020 P1020_T307 F158 wfi09 covRMS 4.39e-3 r_h 0.0209, 1020 P1020_T307 F158 wfi10 covRMS 6.11e-3 r_h 0.0411, 1020 P1020_T307 F158 wfi11 covRMS 4.52e-3 r_h 0.0225, 1020 P1020_T307 F158 wfi12 covRMS 4.39e-3 r_h 0.0210, 1020 P1020_T307 F158 wfi13 covRMS 4.34e-3 r_h 0.0211, 1020 P1020_T307 F158 wfi14 covRMS 4.43e-3 r_h 0.0220, 1020 P1020_T307 F158 wfi15 covRMS 4.19e-3 r_h 0.0186, 1020 P1020_T307 F158 wfi16 covRMS 4.18e-3 r_h 0.0199, 1020 P1020_T307 F158 wfi17 covRMS 4.28e-3 r_h 0.0217, 1020 P1020_T307 F158 wfi18 covRMS 4.30e-3 r_h 0.0213, 1020 P1020_T307 F184 wfi01 covRMS 6.76e-3 r_h 0.0249, 1020 P1020_T307 F184 wfi02 covRMS 5.92e-3 r_h 0.0204, 1020 P1020_T307 F184 wfi03 covRMS 6.69e-3 r_h 0.0238, 1020 P1020_T307 F184 wfi04 covRMS 6.41e-3 r_h 0.0231, 1020 P1020_T307 F184 wfi05 covRMS 6.42e-3 r_h 0.0237, 1020 P1020_T307 F184 wfi06 covRMS 6.42e-3 r_h 0.0217, 1020 P1020_T307 F184 wfi07 covRMS 5.75e-3 r_h 0.0191, 1020 P1020_T307 F184 wfi08 covRMS 6.24e-3 r_h 0.0218, 1020 P1020_T307 F184 wfi09 covRMS 6.25e-3 r_h 0.0216, 1020 P1020_T307 F184 wfi10 covRMS 7.81e-3 r_h 0.0353, 1020 P1020_T307 F184 wfi11 covRMS 6.25e-3 r_h 0.0223, 1020 P1020_T307 F184 wfi12 covRMS 6.09e-3 r_h 0.0206, 1020 P1020_T307 F184 wfi13 covRMS 6.26e-3 r_h 0.0229, 1020 P1020_T307 F184 wfi14 covRMS 6.12e-3 r_h 0.0218, 1020 P1020_T307 F184 wfi15 covRMS 6.09e-3 r_h 0.0200, 1020 P1020_T307 F184 wfi16 covRMS 5.90e-3 r_h 0.0205, 1020 P1020_T307 F184 wfi17 covRMS 5.76e-3 r_h 0.0202, 1020 P1020_T307 F184 wfi18 covRMS 6.05e-3 r_h 0.0209, 1020 P1020_T307 F213 wfi01 covRMS 4.68e-3 r_h 0.0379, 1020 P1020_T307 F213 wfi02 covRMS 3.93e-3 r_h 0.0272, 1020 P1020_T307 F213 wfi03 covRMS 4.59e-3 r_h 0.0330, 1020 P1020_T307 F213 wfi04 covRMS 4.28e-3 r_h 0.0318, 1020 P1020_T307 F213 wfi05 covRMS 4.34e-3 r_h 0.0329, 1020 P1020_T307 F213 wfi06 covRMS 4.14e-3 r_h 0.0269, 1020 P1020_T307 F213 wfi07 covRMS 3.59e-3 r_h 0.0225, 1020 P1020_T307 F213 wfi08 covRMS 4.23e-3 r_h 0.0300, 1020 P1020_T307 F213 wfi09 covRMS 4.02e-3 r_h 0.0266, 1020 P1020_T307 F213 wfi10 covRMS 5.07e-3 r_h 0.0462, 1020 P1020_T307 F213 wfi11 covRMS 4.27e-3 r_h 0.0317, 1020 P1020_T307 F213 wfi12 covRMS 4.53e-3 r_h 0.0335, 1020 P1020_T307 F213 wfi13 covRMS 5.10e-3 r_h 0.0461, 1020 P1020_T307 F213 wfi14 covRMS 4.22e-3 r_h 0.0311, 1020 P1020_T307 F213 wfi15 covRMS 4.10e-3 r_h 0.0268, 1020 P1020_T307 F213 wfi16 covRMS 3.83e-3 r_h 0.0258, 1020 P1020_T307 F213 wfi17 covRMS 3.98e-3 r_h 0.0286, 1020 P1020_T307 F213 wfi18 covRMS 4.29e-3 r_h 0.0307, 1083 P1083_T294 F062 wfi01 covRMS 7.32e-3 r_h 0.0193, 1083 P1083_T294 F062 wfi02 covRMS 6.83e-3 r_h 0.0154, 1083 P1083_T294 F062 wfi03 covRMS 7.49e-3 r_h 0.0186, 1083 P1083_T294 F062 wfi04 covRMS 7.55e-3 r_h 0.0177, 1083 P1083_T294 F062 wfi05 covRMS 7.85e-3 r_h 0.0184, 1083 P1083_T294 F062 wfi06 covRMS 7.33e-3 r_h 0.0166, 1083 P1083_T294 F062 wfi07 covRMS 6.33e-3 r_h 0.0147, 1083 P1083_T294 F062 wfi08 covRMS 7.09e-3 r_h 0.0168, 1083 P1083_T294 F062 wfi09 covRMS 7.18e-3 r_h 0.0160, 1083 P1083_T294 F062 wfi10 covRMS 6.40e-3 r_h 0.0236, 1083 P1083_T294 F062 wfi11 covRMS 6.16e-3 r_h 0.0174, 1083 P1083_T294 F062 wfi12 covRMS 6.00e-3 r_h 0.0162, 1083 P1083_T294 F062 wfi13 covRMS 3.86e-3 r_h 0.0161, 1083 P1083_T294 F062 wfi14 covRMS 5.21e-3 r_h 0.0170, 1083 P1083_T294 F062 wfi15 covRMS 5.40e-3 r_h 0.0148, 1083 P1083_T294 F062 wfi16 covRMS 2.75e-3 r_h 0.0145, 1083 P1083_T294 F062 wfi17 covRMS 4.27e-3 r_h 0.0174, 1083 P1083_T294 F062 wfi18 covRMS 6.17e-3 r_h 0.0194, 1083 P1083_T294 F106 wfi01 covRMS 5.87e-3 r_h 0.0178, 1083 P1083_T294 F106 wfi02 covRMS 5.82e-3 r_h 0.0153, 1083 P1083_T294 F106 wfi03 covRMS 7.15e-3 r_h 0.0190, 1083 P1083_T294 F106 wfi04 covRMS 5.36e-3 r_h 0.0187, 1083 P1083_T294 F106 wfi05 covRMS 6.18e-3 r_h 0.0184, 1083 P1083_T294 F106 wfi06 covRMS 6.21e-3 r_h 0.0158, 1083 P1083_T294 F106 wfi08 covRMS 5.08e-3 r_h 0.0161, 1083 P1083_T294 F106 wfi09 covRMS 6.14e-3 r_h 0.0161, 1083 P1083_T294 F106 wfi10 covRMS 7.58e-3 r_h 0.0241, 1083 P1083_T294 F106 wfi11 covRMS 6.30e-3 r_h 0.0166, 1083 P1083_T294 F106 wfi12 covRMS 6.28e-3 r_h 0.0155, 1083 P1083_T294 F106 wfi13 covRMS 6.57e-3 r_h 0.0172, 1083 P1083_T294 F106 wfi14 covRMS 6.38e-3 r_h 0.0152, 1083 P1083_T294 F106 wfi15 covRMS 6.42e-3 r_h 0.0152, 1083 P1083_T294 F106 wfi16 covRMS 6.32e-3 r_h 0.0151, 1083 P1083_T294 F106 wfi17 covRMS 6.24e-3 r_h 0.0153, 1083 P1083_T294 F106 wfi18 covRMS 6.49e-3 r_h 0.0158, 1083 P1083_T294 F146 wfi01 covRMS 3.95e-3 r_h 0.0308, 1083 P1083_T294 F146 wfi02 covRMS 3.82e-3 r_h 0.0247, 1083 P1083_T294 F146 wfi03 covRMS 4.32e-3 r_h 0.0260, 1083 P1083_T294 F146 wfi04 covRMS 3.77e-3 r_h 0.0304, 1083 P1083_T294 F146 wfi05 covRMS 4.14e-3 r_h 0.0288, 1083 P1083_T294 F146 wfi06 covRMS 4.07e-3 r_h 0.0249, 1083 P1083_T294 F146 wfi08 covRMS 3.52e-3 r_h 0.0255, 1083 P1083_T294 F146 wfi09 covRMS 3.99e-3 r_h 0.0247, 1083 P1083_T294 F146 wfi10 covRMS 5.76e-3 r_h 0.0498, 1083 P1083_T294 F146 wfi11 covRMS 4.04e-3 r_h 0.0254, 1083 P1083_T294 F146 wfi12 covRMS 4.15e-3 r_h 0.0253, 1083 P1083_T294 F146 wfi13 covRMS 4.06e-3 r_h 0.0243, 1083 P1083_T294 F146 wfi14 covRMS 4.17e-3 r_h 0.0231, 1083 P1083_T294 F146 wfi15 covRMS 3.97e-3 r_h 0.0216, 1083 P1083_T294 F146 wfi16 covRMS 4.07e-3 r_h 0.0225, 1083 P1083_T294 F146 wfi17 covRMS 4.28e-3 r_h 0.0257, 1083 P1083_T294 F146 wfi18 covRMS 4.13e-3 r_h 0.0236, 1083 P1083_T294 F158 wfi01 covRMS 6.42e-3 r_h 0.0185, 1083 P1083_T294 F158 wfi02 covRMS 6.38e-3 r_h 0.0154, 1083 P1083_T294 F158 wfi03 covRMS 6.75e-3 r_h 0.0186, 1083 P1083_T294 F158 wfi04 covRMS 6.76e-3 r_h 0.0174, 1083 P1083_T294 F158 wfi05 covRMS 7.55e-3 r_h 0.0188, 1083 P1083_T294 F158 wfi06 covRMS 7.06e-3 r_h 0.0169, 1083 P1083_T294 F158 wfi07 covRMS 5.96e-3 r_h 0.0144, 1083 P1083_T294 F158 wfi08 covRMS 6.78e-3 r_h 0.0163, 1083 P1083_T294 F158 wfi09 covRMS 6.70e-3 r_h 0.0159, 1083 P1083_T294 F158 wfi10 covRMS 6.81e-3 r_h 0.0277, 1083 P1083_T294 F158 wfi11 covRMS 5.89e-3 r_h 0.0170, 1083 P1083_T294 F158 wfi12 covRMS 5.48e-3 r_h 0.0153, 1083 P1083_T294 F158 wfi13 covRMS 4.86e-3 r_h 0.0165, 1083 P1083_T294 F158 wfi14 covRMS 5.53e-3 r_h 0.0165, 1083 P1083_T294 F158 wfi15 covRMS 5.74e-3 r_h 0.0150, 1083 P1083_T294 F158 wfi17 covRMS 5.18e-3 r_h 0.0176, 1083 P1083_T294 F158 wfi18 covRMS 5.79e-3 r_h 0.0171, 1083 P1083_T294 F213 wfi01 covRMS 5.24e-3 r_h 0.0342, 1083 P1083_T294 F213 wfi02 covRMS 4.36e-3 r_h 0.0225, 1083 P1083_T294 F213 wfi03 covRMS 5.17e-3 r_h 0.0268, 1083 P1083_T294 F213 wfi04 covRMS 4.57e-3 r_h 0.0263, 1083 P1083_T294 F213 wfi05 covRMS 4.80e-3 r_h 0.0267, 1083 P1083_T294 F213 wfi06 covRMS 4.48e-3 r_h 0.0211, 1083 P1083_T294 F213 wfi08 covRMS 4.54e-3 r_h 0.0252, 1083 P1083_T294 F213 wfi09 covRMS 4.56e-3 r_h 0.0221, 1083 P1083_T294 F213 wfi10 covRMS 6.50e-3 r_h 0.0480, 1083 P1083_T294 F213 wfi11 covRMS 4.77e-3 r_h 0.0257, 1083 P1083_T294 F213 wfi12 covRMS 4.93e-3 r_h 0.0255, 1083 P1083_T294 F213 wfi13 covRMS 5.69e-3 r_h 0.0364, 1083 P1083_T294 F213 wfi14 covRMS 4.77e-3 r_h 0.0246, 1083 P1083_T294 F213 wfi15 covRMS 4.57e-3 r_h 0.0217, 1083 P1083_T294 F213 wfi16 covRMS 4.48e-3 r_h 0.0214, 1083 P1083_T294 F213 wfi17 covRMS 4.56e-3 r_h 0.0229, 1083 P1083_T294 F213 wfi18 covRMS 4.74e-3 r_h 0.0233); 20 of 20 finalists pass the pre-stated median-stack pixel verification, leaving 20 verified groups (1020 P1020_T120 F062 wfi01, 1020 P1020_T120 F062 wfi02, 1020 P1020_T120 F062 wfi03, 1020 P1020_T120 F062 wfi04, 1020 P1020_T120 F062 wfi05, 1020 P1020_T120 F062 wfi06, 1020 P1020_T120 F062 wfi07, 1020 P1020_T120 F062 wfi08, 1020 P1020_T120 F062 wfi09, 1020 P1020_T120 F062 wfi10, 1020 P1020_T120 F062 wfi11, 1020 P1020_T120 F062 wfi12, 1020 P1020_T120 F062 wfi13, 1020 P1020_T120 F062 wfi14, 1020 P1020_T120 F062 wfi15, 1020 P1020_T120 F062 wfi16, 1020 P1020_T120 F062 wfi17, 1020 P1020_T120 F062 wfi18, 1020 P1020_T120 F087 wfi01, 1020 P1020_T120 F087 wfi02). By class (never pooled): P1020_T120 126 of 126 measurable pass (median covRMS_h 7.630 x1e-3 vs median floor 1.372 x1e-3); P1020_T307 126 of 126 (median 4.644 vs 0.628); P1083_T294 86 of 86 (median 5.713 vs 0.786). Passing groups are reported as CANDIDATE reproducible per-pixel residual gain patterns (candidate residual flat systematics); no astrophysical source claim and no cause beyond the named controls is made. Scoped against the 128-px-block ecliptic sky-flat patterns (muse_eclipticskyflat, quoted only as sample/plane source), the per-amplifier segment-step census in this field (muse_eclipticgain), the per-pixel flatpix measurements in disjoint fields (bulge 1054, Kepler tile 1087, LMC 1018/1006, wave 39), catalogue-level deep-field star-flat residuals (PR1076), and the ecliptic static-defect census (muse_ecliptichotpixels), none of which measures native per-pixel gains in 1020/1083."
claim_type: measurement
status: candidate
kind: per-pixel-flat-gain-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-14"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-ecliptic-per-pixel-flat-gain-measurement/fig_map.png
    label: "Planted-target full H8 map crop, planted differential and planted pattern"
  - src: findings/assets/roman-commissioning-ecliptic-per-pixel-flat-gain-measurement/fig_cov.png
    label: "Split-half covRMS_h vs per-group null floor and split-half significance, by texp class"
  - src: findings/assets/roman-commissioning-ecliptic-per-pixel-flat-gain-measurement/fig_bright.png
    label: "Primary vs bright-dilation covRMS_h per group"
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-commissioning-ecliptic-per-pixel-flat-gain-measurement/fig_cov.png
  figure_caption: "(A) Real split-half per-pixel covRMS_h (H8) vs the per-group null-floor amplitude, coloured by exposure-time class (classes are never pooled in the statistics; colour is display only); stars mark groups passing all frozen gates. (B) Split-half significance r_h sqrt(N_h) with the frozen gate line at 5."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI 1020 P1020_T120 F062 wfi01 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F062 wfi02 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F062 wfi03 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F062 wfi04 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F062 wfi05 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F062 wfi06 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F062 wfi07 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F062 wfi08 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F062 wfi09 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F062 wfi10 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F062 wfi11 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F062 wfi12 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F062 wfi13 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F062 wfi14 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F062 wfi15 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F062 wfi16 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F062 wfi17 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F062 wfi18 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F087 wfi01 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F087 wfi02 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F087 wfi03 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F087 wfi04 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F087 wfi05 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F087 wfi06 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F087 wfi07 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F087 wfi08 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F087 wfi09 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F087 wfi10 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F087 wfi11 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F087 wfi12 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F087 wfi13 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F087 wfi14 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F087 wfi15 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F087 wfi16 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F087 wfi17 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F087 wfi18 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F106 wfi01 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F106 wfi02 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F106 wfi03 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F106 wfi04 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F106 wfi05 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F106 wfi06 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F106 wfi07 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F106 wfi08 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F106 wfi09 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F106 wfi10 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F106 wfi11 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F106 wfi12 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F106 wfi13 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F106 wfi14 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F106 wfi15 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F106 wfi16 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F106 wfi17 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F106 wfi18 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F129 wfi01 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F129 wfi02 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F129 wfi03 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F129 wfi04 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F129 wfi05 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F129 wfi06 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F129 wfi07 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F129 wfi08 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F129 wfi09 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F129 wfi10 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F129 wfi11 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F129 wfi12 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F129 wfi13 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F129 wfi14 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F129 wfi15 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F129 wfi16 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F129 wfi17 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F129 wfi18 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F158 wfi01 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F158 wfi02 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F158 wfi03 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F158 wfi04 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F158 wfi05 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F158 wfi06 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F158 wfi07 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F158 wfi08 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F158 wfi09 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F158 wfi10 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F158 wfi11 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F158 wfi12 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F158 wfi13 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F158 wfi14 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F158 wfi15 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F158 wfi16 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F158 wfi17 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F158 wfi18 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F184 wfi01 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F184 wfi02 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F184 wfi03 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F184 wfi04 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F184 wfi05 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F184 wfi06 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F184 wfi07 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F184 wfi08 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F184 wfi09 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F184 wfi10 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F184 wfi11 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F184 wfi12 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F184 wfi13 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F184 wfi14 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F184 wfi15 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F184 wfi16 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F184 wfi17 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F184 wfi18 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F213 wfi01 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F213 wfi02 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F213 wfi03 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F213 wfi04 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F213 wfi05 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F213 wfi06 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F213 wfi07 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F213 wfi08 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F213 wfi09 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F213 wfi10 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F213 wfi11 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F213 wfi12 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F213 wfi13 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F213 wfi14 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F213 wfi15 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F213 wfi16 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F213 wfi17 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T120 F213 wfi18 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F062 wfi01 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F062 wfi02 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F062 wfi03 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F062 wfi04 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F062 wfi05 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F062 wfi06 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F062 wfi07 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F062 wfi08 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F062 wfi09 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F062 wfi10 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F062 wfi11 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F062 wfi12 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F062 wfi13 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F062 wfi14 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F062 wfi15 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F062 wfi16 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F062 wfi17 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F062 wfi18 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F087 wfi01 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F087 wfi02 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F087 wfi03 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F087 wfi04 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F087 wfi05 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F087 wfi06 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F087 wfi07 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F087 wfi08 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F087 wfi09 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F087 wfi10 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F087 wfi11 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F087 wfi12 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F087 wfi13 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F087 wfi14 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F087 wfi15 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F087 wfi16 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F087 wfi17 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F087 wfi18 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F106 wfi01 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F106 wfi02 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F106 wfi03 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F106 wfi04 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F106 wfi05 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F106 wfi06 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F106 wfi07 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F106 wfi08 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F106 wfi09 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F106 wfi10 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F106 wfi11 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F106 wfi12 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F106 wfi13 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F106 wfi14 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F106 wfi15 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F106 wfi16 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F106 wfi17 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F106 wfi18 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F129 wfi01 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F129 wfi02 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F129 wfi03 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F129 wfi04 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F129 wfi05 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F129 wfi06 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F129 wfi07 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F129 wfi08 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F129 wfi09 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F129 wfi10 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F129 wfi11 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F129 wfi12 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F129 wfi13 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F129 wfi14 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F129 wfi15 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F129 wfi16 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F129 wfi17 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F129 wfi18 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F158 wfi01 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F158 wfi02 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F158 wfi03 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F158 wfi04 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F158 wfi05 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F158 wfi06 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F158 wfi07 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F158 wfi08 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F158 wfi09 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F158 wfi10 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F158 wfi11 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F158 wfi12 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F158 wfi13 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F158 wfi14 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F158 wfi15 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F158 wfi16 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F158 wfi17 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F158 wfi18 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F184 wfi01 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F184 wfi02 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F184 wfi03 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F184 wfi04 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F184 wfi05 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F184 wfi06 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F184 wfi07 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F184 wfi08 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F184 wfi09 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F184 wfi10 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F184 wfi11 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F184 wfi12 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F184 wfi13 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F184 wfi14 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F184 wfi15 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F184 wfi16 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F184 wfi17 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F184 wfi18 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F213 wfi01 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F213 wfi02 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F213 wfi03 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F213 wfi04 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F213 wfi05 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F213 wfi06 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F213 wfi07 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F213 wfi08 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F213 wfi09 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F213 wfi10 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F213 wfi11 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F213 wfi12 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F213 wfi13 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F213 wfi14 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F213 wfi15 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F213 wfi16 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F213 wfi17 per-pixel flat gain pattern
- Roman WFI 1020 P1020_T307 F213 wfi18 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F062 wfi01 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F062 wfi02 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F062 wfi03 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F062 wfi04 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F062 wfi05 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F062 wfi06 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F062 wfi07 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F062 wfi08 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F062 wfi09 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F062 wfi10 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F062 wfi11 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F062 wfi12 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F062 wfi13 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F062 wfi14 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F062 wfi15 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F062 wfi16 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F062 wfi17 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F062 wfi18 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F106 wfi01 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F106 wfi02 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F106 wfi03 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F106 wfi04 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F106 wfi05 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F106 wfi06 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F106 wfi08 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F106 wfi09 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F106 wfi10 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F106 wfi11 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F106 wfi12 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F106 wfi13 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F106 wfi14 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F106 wfi15 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F106 wfi16 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F106 wfi17 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F106 wfi18 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F146 wfi01 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F146 wfi02 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F146 wfi03 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F146 wfi04 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F146 wfi05 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F146 wfi06 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F146 wfi08 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F146 wfi09 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F146 wfi10 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F146 wfi11 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F146 wfi12 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F146 wfi13 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F146 wfi14 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F146 wfi15 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F146 wfi16 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F146 wfi17 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F146 wfi18 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F158 wfi01 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F158 wfi02 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F158 wfi03 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F158 wfi04 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F158 wfi05 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F158 wfi06 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F158 wfi07 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F158 wfi08 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F158 wfi09 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F158 wfi10 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F158 wfi11 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F158 wfi12 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F158 wfi13 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F158 wfi14 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F158 wfi15 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F158 wfi17 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F158 wfi18 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F213 wfi01 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F213 wfi02 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F213 wfi03 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F213 wfi04 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F213 wfi05 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F213 wfi06 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F213 wfi08 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F213 wfi09 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F213 wfi10 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F213 wfi11 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F213 wfi12 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F213 wfi13 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F213 wfi14 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F213 wfi15 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F213 wfi16 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F213 wfi17 per-pixel flat gain pattern
- Roman WFI 1083 P1083_T294 F213 wfi18 per-pixel flat gain pattern
summary_rows:
- label: "1020 T120 120 s strip class: groups"
  value: "126 measurable of 126 groups, 126 pass all frozen gates"
  dim: "median covRMS_h 7.630 x1e-3 vs median floor 1.372 x1e-3; median r_h 0.00947; gate singles g1=126 g2=126 g3=126 g4=126"
- label: "1020 T307 307 s four-epoch class: groups"
  value: "126 measurable of 126 groups, 126 pass all frozen gates"
  dim: "median covRMS_h 4.644 x1e-3 vs median floor 0.628 x1e-3; median r_h 0.02177; gate singles g1=126 g2=126 g3=126 g4=126"
- label: "1083 T294 294 s strip class: groups"
  value: "86 measurable of 90 groups, 86 pass all frozen gates"
  dim: "median covRMS_h 5.713 x1e-3 vs median floor 0.786 x1e-3; median r_h 0.01859; gate singles g1=86 g2=86 g3=86 g4=86"
- label: "Median-stack pixel verification"
  value: "20 of 20 finalists PASS"
  dim: "per-pixel median stack on fresh range reads, H8, corr >= 0.5 frozen: 1020 P1020_T120 F062 wfi01 corr 0.854, 1020 P1020_T120 F062 wfi02 corr 0.854, 1020 P1020_T120 F062 wfi03 corr 0.855, 1020 P1020_T120 F062 wfi04 corr 0.853, 1020 P1020_T120 F062 wfi05 corr 0.855, 1020 P1020_T120 F062 wfi06 corr 0.855, 1020 P1020_T120 F062 wfi07 corr 0.854, 1020 P1020_T120 F062 wfi08 corr 0.854, 1020 P1020_T120 F062 wfi09 corr 0.854, 1020 P1020_T120 F062 wfi10 corr 0.855, 1020 P1020_T120 F062 wfi11 corr 0.855, 1020 P1020_T120 F062 wfi12 corr 0.854, 1020 P1020_T120 F062 wfi13 corr 0.854, 1020 P1020_T120 F062 wfi14 corr 0.854, 1020 P1020_T120 F062 wfi15 corr 0.855, 1020 P1020_T120 F062 wfi16 corr 0.854, 1020 P1020_T120 F062 wfi17 corr 0.853, 1020 P1020_T120 F062 wfi18 corr 0.853, 1020 P1020_T120 F087 wfi01 corr 0.854, 1020 P1020_T120 F087 wfi02 corr 0.855"
- label: "Verified headline groups"
  value: "20 groups"
  dim: "gate passers also passing pixel verification (and the planted test passing): 1020 P1020_T120 F062 wfi01, 1020 P1020_T120 F062 wfi02, 1020 P1020_T120 F062 wfi03, 1020 P1020_T120 F062 wfi04, 1020 P1020_T120 F062 wfi05, 1020 P1020_T120 F062 wfi06, 1020 P1020_T120 F062 wfi07, 1020 P1020_T120 F062 wfi08, 1020 P1020_T120 F062 wfi09, 1020 P1020_T120 F062 wfi10, 1020 P1020_T120 F062 wfi11, 1020 P1020_T120 F062 wfi12, 1020 P1020_T120 F062 wfi13, 1020 P1020_T120 F062 wfi14, 1020 P1020_T120 F062 wfi15, 1020 P1020_T120 F062 wfi16, 1020 P1020_T120 F062 wfi17, 1020 P1020_T120 F062 wfi18, 1020 P1020_T120 F087 wfi01, 1020 P1020_T120 F087 wfi02"
- label: "Near-passes excluded by the frozen bright gate"
  value: "0 groups pass gates 1+2+3 but fail gate 4"
  dim: "frozen gate 4: bright-dilation covRMS >= 0.5 primary and full H8 map correlation >= 0.5: none"
- label: "Planted recovery"
  value: "corr 1.000, amplitude ratio 1.000 [PASS]"
  dim: "seeded per-pixel N(0,0.01) pattern into all frames of 1020 P1020_T120 F062 wfi01; identical stacking rerun, H8 differential"
- label: "Coverage"
  value: "median usable fraction primary 0.904, bright variant 0.900"
  dim: "per detector-exposure after bbox catalogue masking and the frozen f-clip; 1148 frames measured OK in this pass"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1020 and 1083 (ecliptic fields); data processed and served by the Roman Science Operations Center at STScI (MAST)."
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1020 and 1083
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Per-texp-class median measurable per-pixel split-half covRMS_h (fractional x1e-3) with MAD by filter, ecliptic 1020/1083 (classes never pooled)"
  plot:
    mode: points
    x_label: "filter central wavelength (micron, nominal)"
    y_label: "median covRMS_h (fractional x1e-3)"
    series:
    - label: "P1020_T120 median covRMS_h per filter"
      color: "#2471a3"
      points:
      - [0.62, 7.980, 0.716]
      - [0.87, 8.345, 0.837]
      - [1.06, 6.929, 0.576]
      - [1.29, 7.373, 0.588]
      - [1.58, 7.256, 0.653]
      - [1.84, 9.467, 0.935]
      - [2.13, 5.887, 0.477]
    - label: "P1020_T307 median covRMS_h per filter"
      color: "#2471a3"
      points:
      - [0.62, 4.773, 0.424]
      - [0.87, 4.878, 0.304]
      - [1.06, 4.543, 0.291]
      - [1.29, 4.455, 0.272]
      - [1.58, 4.413, 0.180]
      - [1.84, 6.242, 0.262]
      - [2.13, 4.252, 0.371]
    - label: "P1083_T294 median covRMS_h per filter"
      color: "#2471a3"
      points:
      - [0.62, 6.365, 1.422]
      - [1.06, 6.283, 0.218]
      - [1.46, 4.072, 0.152]
      - [1.58, 6.377, 0.719]
      - [2.13, 4.740, 0.275]
reproduce:
  command: "sh code/muse_eclipticflatpix/run_all.sh"
  files:
    - path: findings/code/roman-commissioning-ecliptic-per-pixel-flat-gain-measurement/RULES.md
      label: Frozen rules (dated 2026-12-14, before any per-pixel statistic) including sample, texp classes, H8 estimator, gates and planted test
    - path: findings/code/roman-commissioning-ecliptic-per-pixel-flat-gain-measurement/run_all.sh
      label: Commands in order (gated)
    - path: findings/code/roman-commissioning-ecliptic-per-pixel-flat-gain-measurement/run_gated.sh
      label: Load-gated single-worker launcher (starts only below load 40, never at 48 or above, nice19 ionice3, thread vars 1)
    - path: findings/code/roman-commissioning-ecliptic-per-pixel-flat-gain-measurement/l3io.py
      label: HTTP range-read helper for public-bucket ASDF arrays (copied read-only from muse_eclipticskyflat)
    - path: findings/code/roman-commissioning-ecliptic-per-pixel-flat-gain-measurement/flatpix_lib.py
      label: Shared per-frame library (planes refitted from reused grids, bbox masks, fractional residuals, clipping)
    - path: findings/code/roman-commissioning-ecliptic-per-pixel-flat-gain-measurement/00_pilot.py
      label: Mechanics pilot (mask-union equivalence and plane refit proof, coverage and timing only)
    - path: findings/code/roman-commissioning-ecliptic-per-pixel-flat-gain-measurement/01_measure.py
      label: Per-group half-stacks, H8 split-half covariance, shift/permutation nulls, bright, rotation and tile controls
    - path: findings/code/roman-commissioning-ecliptic-per-pixel-flat-gain-measurement/02_analyze.py
      label: Frozen gates, within-class cross-detector/filter correlations, cross-texp descriptive, ensemble counts
    - path: findings/code/roman-commissioning-ecliptic-per-pixel-flat-gain-measurement/03_planted.py
      label: Seeded per-pixel planted recovery through the identical stacking path, plus null plant
    - path: findings/code/roman-commissioning-ecliptic-per-pixel-flat-gain-measurement/04_pixelcheck.py
      label: Median-stack pixel verification of gate passers on fresh range reads
    - path: findings/code/roman-commissioning-ecliptic-per-pixel-flat-gain-measurement/05_figs.py
      label: Figures (amplitude vs floor, bright variant, planted-target maps)
    - path: findings/code/roman-commissioning-ecliptic-per-pixel-flat-gain-measurement/06_make_entry.py
      label: Draft entry generator from the frozen pipeline tables
    - path: findings/code/roman-commissioning-ecliptic-per-pixel-flat-gain-measurement/tables.txt
      label: Bundled result tables (verdicts, controls, planted and pilot reports, coverage)
    - path: findings/assets/roman-commissioning-ecliptic-per-pixel-flat-gain-measurement/fig_map.png
      label: Planted-target full H8 map crop, planted differential and planted pattern
    - path: findings/assets/roman-commissioning-ecliptic-per-pixel-flat-gain-measurement/fig_cov.png
      label: Amplitude vs null floor and split-half significance by texp class
    - path: findings/assets/roman-commissioning-ecliptic-per-pixel-flat-gain-measurement/fig_bright.png
      label: Primary vs bright-dilation amplitudes
---

# Roman commissioning: per-pixel flat-field gain measurement in ecliptic programs 1020/1083

A measurement of the native-pixel (H8 high-pass) residual flat in the
public L2 cal products, per exposure-time class. No source is claimed;
the headline is the per-group verdict table. Exposure-time classes
(P1020_T120, P1020_T307, P1083_T294) are never pooled.

## What was measured

The sample, block grids and per-frame planes are reused read-only from
the frozen ecliptic sky-flat search (64 exposures: T307 four epochs,
T120 and T294 strip units on single dates, 1152 detector-exposures).
For every detector-exposure the scalar level and plane are removed at
pixel level, sources are masked (catalogue bounding boxes expanded by
2 px; a bright variant dilates mag<19 boxes to 8 px), and a two-pass
5-sigma clip is applied to the fractional residual. Units of a group
are stacked in the detector frame as two halves (T307 epochs 1-2 vs
3-4; strip classes first two vs last strip unit). Local 8x8-px block
means are subtracted (H8), so the gated covariance is the
pixel-to-pixel term, disjoint from the 128-px-block sky-flat pattern
in this field. The amplitude is the split-half covariance of the two
H8 half-mean maps over pixels valid in both halves and in valid 8x8
blocks: per-exposure noise and the different-pointing sky content are
independent between halves, so their product averages down, while a
detector-fixed per-pixel gain deviation is shared and survives.
Circular shifts and permutations of one half give the null floor per
group. L2 cal data are already pipeline flat-corrected, so this is the
residual gain deviation that remains in the public products, traced by
masked sky background, not the absolute quantum-efficiency flat.

## Measured

UNKNOWN-OBJECTS: none -- no astrophysical source or object is claimed;
the headline is the verdict table below, an instrument-product
measurement. Verdict counts over the 342 frozen
(prog,texp_class,filter,detector) groups: 338 measurable, of which
338 REPRODUCIBLE-PIXEL-GAIN and 0
MEASURABLE-NO-PATTERN; 4 UNMEASURABLE. By class (never
pooled): P1020_T120 126 of 126 measurable pass
(median covRMS_h 7.630 x1e-3 vs median floor
1.372 x1e-3, median r_h 0.00947);
P1020_T307 126 of 126 (median
4.644 vs 0.628, r_h
0.02177); P1083_T294 86 of
86 (median 5.713 vs
0.786, r_h 0.01859). Groups passing
all frozen gates (cov_h > 10x max(null-median, sigma_cov) and
covRMS_h >= 1e-3; >=12/16 tiles positive; r_h > 5/sqrt(N_h);
bright-dilation covRMS >= 0.5 primary and primary-bright H8 map
correlation >= 0.5). Descriptive cross-correlations of the stride-4
full H8 maps (medians over measurable groups, per class): cross-
detector r_xdet 0.0000 (T120),
0.0001 (T307),
-0.0000 (T294) -- consistent with zero,
so the patterns are detector-specific, not common-geometry;
same-class cross-filter r_xfilt 0.0175,
0.0409, 0.0312
-- small in absolute terms because the full maps are noise-dominated
(pattern RMS 4.6-7.6 x1e-3 against full-map RMS 24-53 x1e-3), at
approximately the level expected for a shared per-detector pattern
diluted by that noise; 1020 cross-texp descriptive r_xt median
0.0109 (T307 vs T120, same
filter/detector), well below the within-class covariance level, so a
single texp-independent flat map is NOT claimed: the reproducible
pattern amplitude is texp-class dependent (medians 7.6 x1e-3 at
120 s, 4.6 x1e-3 at 307 s, 5.7 x1e-3 at 294 s in 1083), and an
additive (level-scaled) component cannot be separated from a
multiplicative gain component by this estimator. Rotation medians
r_rot_h are consistent with zero in all classes (not symmetric):

| prog | texp | filt | det | common_h px | covRMS_h | floor amp | r_h | covRMS bright | r_brightcorr | r_xdet | r_xfilt | flags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1020 | P1020_T120 | F062 | wfi01 | 13067258 | 9.056 | 1.487 | 0.0103 | 9.070 | 1.000 | 0.000 | 0.021 | none |
| 1020 | P1020_T120 | F062 | wfi02 | 14209308 | 7.776 | 1.377 | 0.0085 | 7.778 | 1.000 | -0.000 | 0.016 | none |
| 1020 | P1020_T120 | F062 | wfi03 | 14117476 | 8.386 | 1.414 | 0.0094 | 8.400 | 1.000 | -0.000 | 0.019 | none |
| 1020 | P1020_T120 | F062 | wfi04 | 14099029 | 8.279 | 1.485 | 0.0088 | 8.289 | 1.000 | 0.000 | 0.019 | none |
| 1020 | P1020_T120 | F062 | wfi05 | 13854549 | 8.598 | 1.377 | 0.0105 | 8.614 | 1.000 | -0.000 | 0.019 | none |
| 1020 | P1020_T120 | F062 | wfi06 | 14268849 | 8.540 | 1.369 | 0.0103 | 8.527 | 1.000 | 0.001 | 0.020 | none |
| 1020 | P1020_T120 | F062 | wfi07 | 13555415 | 7.637 | 1.375 | 0.0087 | 7.641 | 1.000 | -0.001 | 0.015 | none |
| 1020 | P1020_T120 | F062 | wfi08 | 12912982 | 7.409 | 1.371 | 0.0081 | 7.439 | 1.000 | 0.000 | 0.018 | none |
| 1020 | P1020_T120 | F062 | wfi09 | 14026502 | 7.966 | 1.586 | 0.0089 | 7.977 | 1.000 | 0.000 | 0.016 | none |
| 1020 | P1020_T120 | F062 | wfi10 | 14054194 | 9.373 | 1.368 | 0.0125 | 9.379 | 1.000 | -0.000 | 0.023 | none |
| 1020 | P1020_T120 | F062 | wfi11 | 14271265 | 7.994 | 1.354 | 0.0092 | 7.978 | 1.000 | -0.000 | 0.018 | none |
| 1020 | P1020_T120 | F062 | wfi12 | 14140174 | 8.355 | 1.637 | 0.0097 | 8.348 | 1.000 | -0.000 | 0.019 | none |
| 1020 | P1020_T120 | F062 | wfi13 | 13542288 | 7.867 | 1.390 | 0.0087 | 7.846 | 1.000 | 0.000 | 0.017 | none |
| 1020 | P1020_T120 | F062 | wfi14 | 14332061 | 7.585 | 1.725 | 0.0082 | 7.588 | 1.000 | 0.000 | 0.015 | none |
| 1020 | P1020_T120 | F062 | wfi15 | 14150309 | 7.395 | 1.346 | 0.0080 | 7.391 | 1.000 | 0.000 | 0.017 | none |
| 1020 | P1020_T120 | F062 | wfi16 | 14300625 | 7.157 | 1.298 | 0.0080 | 7.159 | 1.000 | 0.000 | 0.015 | none |
| 1020 | P1020_T120 | F062 | wfi17 | 13961546 | 7.280 | 1.285 | 0.0086 | 7.266 | 1.000 | -0.001 | 0.017 | none |
| 1020 | P1020_T120 | F062 | wfi18 | 13224780 | 8.766 | 1.393 | 0.0109 | 8.782 | 1.000 | 0.000 | 0.020 | none |
| 1020 | P1020_T120 | F087 | wfi01 | 12535968 | 9.563 | 1.807 | 0.0105 | 9.577 | 1.000 | 0.000 | 0.021 | none |
| 1020 | P1020_T120 | F087 | wfi02 | 13712959 | 7.874 | 1.405 | 0.0085 | 7.869 | 1.000 | -0.000 | 0.016 | none |
| 1020 | P1020_T120 | F087 | wfi03 | 13664206 | 8.979 | 1.463 | 0.0102 | 8.983 | 1.000 | -0.000 | 0.019 | none |
| 1020 | P1020_T120 | F087 | wfi04 | 13483528 | 8.747 | 1.656 | 0.0096 | 8.743 | 1.000 | -0.000 | 0.019 | none |
| 1020 | P1020_T120 | F087 | wfi05 | 13335443 | 8.996 | 1.419 | 0.0110 | 8.993 | 1.000 | -0.001 | 0.019 | none |
| 1020 | P1020_T120 | F087 | wfi06 | 13806663 | 9.091 | 1.431 | 0.0109 | 9.063 | 1.000 | 0.000 | 0.020 | none |
| 1020 | P1020_T120 | F087 | wfi07 | 12569815 | 7.878 | 1.417 | 0.0087 | 7.866 | 1.000 | 0.000 | 0.015 | none |
| 1020 | P1020_T120 | F087 | wfi08 | 11438108 | 7.839 | 1.446 | 0.0087 | 7.891 | 1.000 | 0.001 | 0.018 | none |
| 1020 | P1020_T120 | F087 | wfi09 | 13445887 | 7.721 | 1.420 | 0.0081 | 7.707 | 1.000 | -0.001 | 0.016 | none |
| 1020 | P1020_T120 | F087 | wfi10 | 13591747 | 9.683 | 1.428 | 0.0125 | 9.705 | 1.000 | -0.000 | 0.025 | none |
| 1020 | P1020_T120 | F087 | wfi11 | 13797969 | 8.356 | 1.406 | 0.0095 | 8.367 | 1.000 | 0.000 | 0.017 | none |
| 1020 | P1020_T120 | F087 | wfi12 | 13542018 | 8.334 | 1.443 | 0.0091 | 8.332 | 1.000 | 0.000 | 0.018 | none |
| 1020 | P1020_T120 | F087 | wfi13 | 12919802 | 8.227 | 1.446 | 0.0090 | 8.253 | 1.000 | 0.000 | 0.017 | none |
| 1020 | P1020_T120 | F087 | wfi14 | 13859105 | 8.046 | 1.385 | 0.0091 | 8.012 | 1.000 | 0.000 | 0.017 | none |
| 1020 | P1020_T120 | F087 | wfi15 | 13616658 | 8.570 | 2.327 | 0.0100 | 8.554 | 1.000 | -0.000 | 0.015 | none |
| 1020 | P1020_T120 | F087 | wfi16 | 13742551 | 7.246 | 1.365 | 0.0076 | 7.239 | 1.000 | 0.000 | 0.016 | none |
| 1020 | P1020_T120 | F087 | wfi17 | 13444134 | 7.378 | 1.335 | 0.0083 | 7.388 | 1.000 | 0.000 | 0.016 | none |
| 1020 | P1020_T120 | F087 | wfi18 | 12539143 | 9.017 | 1.455 | 0.0108 | 9.020 | 1.000 | 0.000 | 0.020 | none |
| 1020 | P1020_T120 | F106 | wfi01 | 11691185 | 7.624 | 1.308 | 0.0099 | 7.640 | 1.000 | 0.000 | 0.020 | none |
| 1020 | P1020_T120 | F106 | wfi02 | 13044947 | 6.760 | 1.207 | 0.0087 | 6.765 | 1.000 | -0.000 | 0.016 | none |
| 1020 | P1020_T120 | F106 | wfi03 | 13269578 | 7.642 | 1.257 | 0.0102 | 7.637 | 1.000 | 0.000 | 0.019 | none |
| 1020 | P1020_T120 | F106 | wfi04 | 12512323 | 7.560 | 1.251 | 0.0103 | 7.578 | 1.000 | 0.000 | 0.018 | none |
| 1020 | P1020_T120 | F106 | wfi05 | 12833652 | 7.347 | 1.397 | 0.0104 | 7.362 | 1.000 | -0.001 | 0.021 | none |
| 1020 | P1020_T120 | F106 | wfi06 | 13186649 | 7.807 | 1.687 | 0.0108 | 7.822 | 1.000 | -0.000 | 0.020 | none |
| 1020 | P1020_T120 | F106 | wfi07 | 12197946 | 6.441 | 1.374 | 0.0083 | 6.426 | 1.000 | -0.000 | 0.016 | none |
| 1020 | P1020_T120 | F106 | wfi08 | 13405194 | 6.569 | 1.787 | 0.0084 | 6.572 | 1.000 | -0.000 | 0.017 | none |
| 1020 | P1020_T120 | F106 | wfi09 | 11910268 | 6.706 | 1.233 | 0.0086 | 6.705 | 1.000 | 0.000 | 0.017 | none |
| 1020 | P1020_T120 | F106 | wfi10 | 13023569 | 8.343 | 1.246 | 0.0130 | 8.337 | 1.000 | -0.001 | 0.023 | none |
| 1020 | P1020_T120 | F106 | wfi11 | 12365684 | 6.947 | 1.362 | 0.0090 | 6.936 | 1.000 | -0.000 | 0.018 | none |
| 1020 | P1020_T120 | F106 | wfi12 | 12756802 | 6.905 | 1.224 | 0.0089 | 6.917 | 1.000 | -0.000 | 0.019 | none |
| 1020 | P1020_T120 | F106 | wfi13 | 12836533 | 7.041 | 1.235 | 0.0091 | 7.030 | 1.000 | -0.000 | 0.018 | none |
| 1020 | P1020_T120 | F106 | wfi14 | 12235955 | 6.790 | 1.651 | 0.0090 | 6.778 | 1.000 | 0.000 | 0.016 | none |
| 1020 | P1020_T120 | F106 | wfi15 | 13214036 | 6.911 | 1.391 | 0.0086 | 6.929 | 1.000 | 0.000 | 0.015 | none |
| 1020 | P1020_T120 | F106 | wfi16 | 13081615 | 6.111 | 1.182 | 0.0074 | 6.102 | 1.000 | -0.000 | 0.016 | none |
| 1020 | P1020_T120 | F106 | wfi17 | 12627367 | 6.418 | 1.166 | 0.0085 | 6.424 | 1.000 | -0.000 | 0.017 | none |
| 1020 | P1020_T120 | F106 | wfi18 | 12976532 | 7.281 | 1.188 | 0.0104 | 7.276 | 1.000 | -0.000 | 0.020 | none |
| 1020 | P1020_T120 | F129 | wfi01 | 11395118 | 8.185 | 1.451 | 0.0108 | 8.191 | 1.000 | -0.000 | 0.021 | none |
| 1020 | P1020_T120 | F129 | wfi02 | 12927706 | 7.005 | 1.257 | 0.0086 | 6.999 | 1.000 | -0.000 | 0.015 | none |
| 1020 | P1020_T120 | F129 | wfi03 | 12813585 | 7.798 | 1.774 | 0.0098 | 7.799 | 1.000 | 0.001 | 0.019 | none |
| 1020 | P1020_T120 | F129 | wfi04 | 12472846 | 7.808 | 1.299 | 0.0102 | 7.793 | 1.000 | -0.000 | 0.019 | none |
| 1020 | P1020_T120 | F129 | wfi05 | 12115724 | 7.657 | 1.417 | 0.0105 | 7.672 | 1.000 | -0.001 | 0.020 | none |
| 1020 | P1020_T120 | F129 | wfi06 | 13101503 | 7.994 | 1.301 | 0.0104 | 7.988 | 1.000 | 0.000 | 0.021 | none |
| 1020 | P1020_T120 | F129 | wfi07 | 11053329 | 6.869 | 1.275 | 0.0087 | 6.865 | 1.000 | 0.000 | 0.016 | none |
| 1020 | P1020_T120 | F129 | wfi08 | 10523153 | 6.733 | 1.305 | 0.0082 | 6.730 | 1.000 | -0.000 | 0.015 | none |
| 1020 | P1020_T120 | F129 | wfi09 | 12523155 | 7.159 | 1.264 | 0.0091 | 7.173 | 1.000 | 0.000 | 0.015 | none |
| 1020 | P1020_T120 | F129 | wfi10 | 12653587 | 8.721 | 1.312 | 0.0132 | 8.739 | 1.000 | 0.000 | 0.026 | none |
| 1020 | P1020_T120 | F129 | wfi11 | 13017197 | 7.422 | 1.259 | 0.0096 | 7.439 | 1.000 | 0.000 | 0.018 | none |
| 1020 | P1020_T120 | F129 | wfi12 | 12713749 | 7.418 | 1.742 | 0.0096 | 7.438 | 1.000 | -0.000 | 0.018 | none |
| 1020 | P1020_T120 | F129 | wfi13 | 11544167 | 7.328 | 1.321 | 0.0091 | 7.303 | 1.000 | 0.000 | 0.018 | none |
| 1020 | P1020_T120 | F129 | wfi14 | 13092663 | 7.111 | 1.630 | 0.0091 | 7.111 | 1.000 | 0.000 | 0.017 | none |
| 1020 | P1020_T120 | F129 | wfi15 | 12806107 | 7.145 | 1.288 | 0.0086 | 7.149 | 1.000 | -0.001 | 0.016 | none |
| 1020 | P1020_T120 | F129 | wfi16 | 12845460 | 6.677 | 1.239 | 0.0081 | 6.650 | 1.000 | 0.000 | 0.016 | none |
| 1020 | P1020_T120 | F129 | wfi17 | 12583348 | 6.844 | 1.214 | 0.0090 | 6.843 | 1.000 | -0.000 | 0.016 | none |
| 1020 | P1020_T120 | F129 | wfi18 | 11244020 | 7.739 | 1.261 | 0.0112 | 7.750 | 1.000 | 0.000 | 0.019 | none |
| 1020 | P1020_T120 | F158 | wfi01 | 11137408 | 8.071 | 1.382 | 0.0102 | 8.081 | 1.000 | -0.000 | 0.020 | none |
| 1020 | P1020_T120 | F158 | wfi02 | 12483721 | 6.672 | 1.262 | 0.0079 | 6.687 | 1.000 | -0.001 | 0.015 | none |
| 1020 | P1020_T120 | F158 | wfi03 | 12472075 | 7.709 | 1.624 | 0.0098 | 7.710 | 1.000 | -0.000 | 0.019 | none |
| 1020 | P1020_T120 | F158 | wfi04 | 11927829 | 7.782 | 1.418 | 0.0101 | 7.764 | 1.000 | 0.000 | 0.020 | none |
| 1020 | P1020_T120 | F158 | wfi05 | 11584965 | 7.580 | 2.029 | 0.0103 | 7.575 | 1.000 | -0.000 | 0.020 | none |
| 1020 | P1020_T120 | F158 | wfi06 | 12637984 | 7.786 | 1.301 | 0.0101 | 7.772 | 1.000 | 0.000 | 0.021 | none |
| 1020 | P1020_T120 | F158 | wfi07 | 10130629 | 6.644 | 1.330 | 0.0081 | 6.646 | 1.000 | -0.001 | 0.016 | none |
| 1020 | P1020_T120 | F158 | wfi08 | 9851752 | 6.704 | 1.327 | 0.0081 | 6.708 | 1.000 | 0.000 | 0.018 | none |
| 1020 | P1020_T120 | F158 | wfi09 | 12072007 | 7.077 | 1.503 | 0.0089 | 7.110 | 1.000 | 0.000 | 0.016 | none |
| 1020 | P1020_T120 | F158 | wfi10 | 12360366 | 8.940 | 1.284 | 0.0138 | 8.946 | 1.000 | -0.000 | 0.024 | none |
| 1020 | P1020_T120 | F158 | wfi11 | 12589008 | 7.039 | 1.349 | 0.0087 | 7.054 | 1.000 | 0.000 | 0.017 | none |
| 1020 | P1020_T120 | F158 | wfi12 | 12376379 | 7.193 | 1.604 | 0.0090 | 7.212 | 1.000 | 0.000 | 0.018 | none |
| 1020 | P1020_T120 | F158 | wfi13 | 10969849 | 7.280 | 1.619 | 0.0090 | 7.281 | 1.000 | 0.001 | 0.018 | none |
| 1020 | P1020_T120 | F158 | wfi14 | 12699556 | 7.231 | 1.243 | 0.0095 | 7.246 | 1.000 | -0.001 | 0.017 | none |
| 1020 | P1020_T120 | F158 | wfi15 | 12357129 | 7.308 | 1.289 | 0.0091 | 7.322 | 1.000 | 0.000 | 0.016 | none |
| 1020 | P1020_T120 | F158 | wfi16 | 12370913 | 6.808 | 1.355 | 0.0085 | 6.825 | 1.000 | 0.000 | 0.015 | none |
| 1020 | P1020_T120 | F158 | wfi17 | 12087563 | 7.022 | 1.241 | 0.0094 | 7.036 | 1.000 | 0.001 | 0.017 | none |
| 1020 | P1020_T120 | F158 | wfi18 | 10774315 | 7.689 | 1.289 | 0.0108 | 7.707 | 1.000 | -0.000 | 0.021 | none |
| 1020 | P1020_T120 | F184 | wfi01 | 12194641 | 10.799 | 1.783 | 0.0105 | 10.792 | 1.000 | -0.000 | 0.019 | none |
| 1020 | P1020_T120 | F184 | wfi02 | 12655499 | 8.758 | 1.692 | 0.0081 | 8.725 | 1.000 | -0.000 | 0.014 | none |
| 1020 | P1020_T120 | F184 | wfi03 | 12902461 | 10.430 | 1.824 | 0.0102 | 10.420 | 1.000 | -0.000 | 0.020 | none |
| 1020 | P1020_T120 | F184 | wfi04 | 12452685 | 9.557 | 1.701 | 0.0089 | 9.561 | 1.000 | 0.000 | 0.017 | none |
| 1020 | P1020_T120 | F184 | wfi05 | 12524726 | 10.099 | 1.645 | 0.0106 | 10.095 | 1.000 | 0.000 | 0.019 | none |
| 1020 | P1020_T120 | F184 | wfi06 | 12786355 | 10.748 | 1.717 | 0.0110 | 10.758 | 1.000 | -0.000 | 0.019 | none |
| 1020 | P1020_T120 | F184 | wfi07 | 12025490 | 9.105 | 1.654 | 0.0088 | 9.072 | 1.000 | -0.000 | 0.017 | none |
| 1020 | P1020_T120 | F184 | wfi08 | 13085878 | 8.837 | 1.628 | 0.0081 | 8.831 | 1.000 | -0.000 | 0.017 | none |
| 1020 | P1020_T120 | F184 | wfi09 | 11993415 | 9.018 | 1.687 | 0.0082 | 9.014 | 1.000 | 0.001 | 0.015 | none |
| 1020 | P1020_T120 | F184 | wfi10 | 12855695 | 10.864 | 1.985 | 0.0120 | 10.890 | 1.000 | 0.001 | 0.023 | none |
| 1020 | P1020_T120 | F184 | wfi11 | 12307063 | 9.489 | 1.660 | 0.0093 | 9.453 | 1.000 | 0.000 | 0.017 | none |
| 1020 | P1020_T120 | F184 | wfi12 | 12533635 | 9.276 | 1.679 | 0.0086 | 9.279 | 1.000 | 0.001 | 0.017 | none |
| 1020 | P1020_T120 | F184 | wfi13 | 12423569 | 9.487 | 1.699 | 0.0088 | 9.477 | 1.000 | 0.000 | 0.018 | none |
| 1020 | P1020_T120 | F184 | wfi14 | 12148745 | 9.194 | 1.725 | 0.0090 | 9.192 | 1.000 | 0.000 | 0.016 | none |
| 1020 | P1020_T120 | F184 | wfi15 | 12861228 | 9.446 | 1.923 | 0.0087 | 9.455 | 1.000 | -0.000 | 0.016 | none |
| 1020 | P1020_T120 | F184 | wfi16 | 12821130 | 8.836 | 2.182 | 0.0082 | 8.843 | 1.000 | 0.000 | 0.015 | none |
| 1020 | P1020_T120 | F184 | wfi17 | 12342204 | 8.660 | 1.600 | 0.0083 | 8.678 | 1.000 | 0.000 | 0.016 | none |
| 1020 | P1020_T120 | F184 | wfi18 | 12692171 | 10.272 | 1.655 | 0.0108 | 10.261 | 1.000 | 0.000 | 0.021 | none |
| 1020 | P1020_T120 | F213 | wfi01 | 13180831 | 6.338 | 0.836 | 0.0158 | 6.329 | 1.000 | -0.000 | 0.017 | none |
| 1020 | P1020_T120 | F213 | wfi02 | 13345836 | 5.465 | 0.817 | 0.0122 | 5.460 | 1.000 | -0.000 | 0.015 | none |
| 1020 | P1020_T120 | F213 | wfi03 | 13551408 | 6.151 | 0.996 | 0.0136 | 6.134 | 1.000 | 0.000 | 0.018 | none |
| 1020 | P1020_T120 | F213 | wfi04 | 13163081 | 6.205 | 0.921 | 0.0153 | 6.200 | 1.000 | -0.000 | 0.020 | none |
| 1020 | P1020_T120 | F213 | wfi05 | 13281596 | 5.934 | 1.210 | 0.0144 | 5.935 | 1.000 | -0.001 | 0.019 | none |
| 1020 | P1020_T120 | F213 | wfi06 | 13435464 | 6.157 | 0.869 | 0.0137 | 6.161 | 1.000 | 0.000 | 0.020 | none |
| 1020 | P1020_T120 | F213 | wfi07 | 12743572 | 5.035 | 0.829 | 0.0103 | 5.044 | 1.000 | -0.000 | 0.015 | none |
| 1020 | P1020_T120 | F213 | wfi08 | 13724386 | 5.685 | 0.824 | 0.0128 | 5.688 | 1.000 | 0.001 | 0.016 | none |
| 1020 | P1020_T120 | F213 | wfi09 | 12994440 | 5.549 | 0.899 | 0.0118 | 5.549 | 1.000 | 0.000 | 0.016 | none |
| 1020 | P1020_T120 | F213 | wfi10 | 13503568 | 7.158 | 0.806 | 0.0214 | 7.156 | 1.000 | 0.000 | 0.025 | none |
| 1020 | P1020_T120 | F213 | wfi11 | 13143495 | 5.840 | 1.065 | 0.0138 | 5.830 | 1.000 | -0.001 | 0.016 | none |
| 1020 | P1020_T120 | F213 | wfi12 | 13348657 | 6.208 | 0.851 | 0.0146 | 6.215 | 1.000 | -0.000 | 0.018 | none |
| 1020 | P1020_T120 | F213 | wfi13 | 13297252 | 6.320 | 1.042 | 0.0163 | 6.324 | 1.000 | -0.000 | 0.016 | none |
| 1020 | P1020_T120 | F213 | wfi14 | 13006275 | 5.565 | 1.146 | 0.0128 | 5.560 | 1.000 | 0.000 | 0.016 | none |
| 1020 | P1020_T120 | F213 | wfi15 | 13528900 | 5.523 | 0.858 | 0.0113 | 5.517 | 1.000 | 0.001 | 0.015 | none |
| 1020 | P1020_T120 | F213 | wfi16 | 13521551 | 5.283 | 0.814 | 0.0114 | 5.274 | 1.000 | -0.001 | 0.015 | none |
| 1020 | P1020_T120 | F213 | wfi17 | 13230008 | 5.829 | 0.809 | 0.0143 | 5.833 | 1.000 | -0.000 | 0.017 | none |
| 1020 | P1020_T120 | F213 | wfi18 | 13365825 | 6.181 | 0.840 | 0.0148 | 6.175 | 1.000 | -0.000 | 0.019 | none |
| 1020 | P1020_T307 | F062 | wfi01 | 12496794 | 5.164 | 0.573 | 0.0230 | 5.162 | 1.000 | 0.000 | 0.047 | none |
| 1020 | P1020_T307 | F062 | wfi02 | 12008761 | 4.648 | 0.566 | 0.0195 | 4.648 | 1.000 | 0.000 | 0.039 | none |
| 1020 | P1020_T307 | F062 | wfi03 | 12078560 | 5.131 | 0.577 | 0.0228 | 5.131 | 1.000 | 0.000 | 0.045 | none |
| 1020 | P1020_T307 | F062 | wfi04 | 11763696 | 5.190 | 0.646 | 0.0230 | 5.193 | 1.000 | 0.000 | 0.043 | none |
| 1020 | P1020_T307 | F062 | wfi05 | 12463487 | 5.115 | 0.563 | 0.0234 | 5.119 | 1.000 | -0.000 | 0.046 | none |
| 1020 | P1020_T307 | F062 | wfi06 | 10891905 | 4.778 | 0.580 | 0.0206 | 4.786 | 1.000 | -0.001 | 0.040 | none |
| 1020 | P1020_T307 | F062 | wfi07 | 11380079 | 4.299 | 0.771 | 0.0171 | 4.298 | 1.000 | 0.000 | 0.035 | none |
| 1020 | P1020_T307 | F062 | wfi08 | 12219184 | 4.767 | 0.617 | 0.0207 | 4.757 | 1.000 | -0.000 | 0.041 | none |
| 1020 | P1020_T307 | F062 | wfi09 | 11926989 | 4.809 | 0.575 | 0.0203 | 4.809 | 1.000 | -0.000 | 0.039 | none |
| 1020 | P1020_T307 | F062 | wfi10 | 12258374 | 6.263 | 0.556 | 0.0363 | 6.260 | 1.000 | -0.001 | 0.063 | none |
| 1020 | P1020_T307 | F062 | wfi11 | 12024777 | 4.881 | 0.911 | 0.0218 | 4.882 | 1.000 | -0.000 | 0.041 | none |
| 1020 | P1020_T307 | F062 | wfi12 | 11954783 | 4.715 | 0.816 | 0.0199 | 4.719 | 1.000 | 0.000 | 0.038 | none |
| 1020 | P1020_T307 | F062 | wfi13 | 12604663 | 4.640 | 0.545 | 0.0204 | 4.644 | 1.000 | -0.001 | 0.042 | none |
| 1020 | P1020_T307 | F062 | wfi14 | 12316558 | 4.790 | 0.710 | 0.0205 | 4.789 | 1.000 | 0.000 | 0.039 | none |
| 1020 | P1020_T307 | F062 | wfi15 | 12547164 | 4.481 | 0.557 | 0.0183 | 4.484 | 1.000 | -0.000 | 0.037 | none |
| 1020 | P1020_T307 | F062 | wfi16 | 8849143 | 4.485 | 0.583 | 0.0199 | 4.488 | 1.000 | 0.000 | 0.038 | none |
| 1020 | P1020_T307 | F062 | wfi17 | 12424633 | 4.487 | 0.532 | 0.0202 | 4.480 | 1.000 | 0.000 | 0.037 | none |
| 1020 | P1020_T307 | F062 | wfi18 | 12084382 | 4.486 | 0.584 | 0.0179 | 4.492 | 1.000 | -0.000 | 0.035 | none |
| 1020 | P1020_T307 | F087 | wfi01 | 11783395 | 5.244 | 0.589 | 0.0231 | 5.240 | 1.000 | -0.000 | 0.047 | none |
| 1020 | P1020_T307 | F087 | wfi02 | 10766298 | 4.732 | 0.589 | 0.0197 | 4.727 | 1.000 | 0.001 | 0.041 | none |
| 1020 | P1020_T307 | F087 | wfi03 | 11408351 | 5.248 | 0.639 | 0.0230 | 5.251 | 1.000 | 0.000 | 0.045 | none |
| 1020 | P1020_T307 | F087 | wfi04 | 10443960 | 5.272 | 0.966 | 0.0234 | 5.272 | 1.000 | 0.000 | 0.045 | none |
| 1020 | P1020_T307 | F087 | wfi05 | 11516131 | 5.137 | 0.981 | 0.0233 | 5.136 | 1.000 | 0.000 | 0.048 | none |
| 1020 | P1020_T307 | F087 | wfi06 | 8822284 | 4.960 | 0.630 | 0.0208 | 4.957 | 1.000 | -0.001 | 0.042 | none |
| 1020 | P1020_T307 | F087 | wfi07 | 10394175 | 4.488 | 0.660 | 0.0182 | 4.484 | 1.000 | 0.000 | 0.035 | none |
| 1020 | P1020_T307 | F087 | wfi08 | 11283695 | 4.903 | 0.628 | 0.0213 | 4.906 | 1.000 | 0.000 | 0.041 | none |
| 1020 | P1020_T307 | F087 | wfi09 | 10641243 | 4.884 | 0.658 | 0.0206 | 4.895 | 1.000 | -0.001 | 0.039 | none |
| 1020 | P1020_T307 | F087 | wfi10 | 11427824 | 6.428 | 0.699 | 0.0368 | 6.429 | 1.000 | 0.000 | 0.067 | none |
| 1020 | P1020_T307 | F087 | wfi11 | 11284522 | 5.040 | 0.793 | 0.0224 | 5.033 | 1.000 | 0.001 | 0.042 | none |
| 1020 | P1020_T307 | F087 | wfi12 | 11004843 | 4.809 | 0.592 | 0.0199 | 4.817 | 1.000 | -0.001 | 0.037 | none |
| 1020 | P1020_T307 | F087 | wfi13 | 11890444 | 4.848 | 0.834 | 0.0214 | 4.850 | 1.000 | -0.000 | 0.043 | none |
| 1020 | P1020_T307 | F087 | wfi14 | 11568222 | 4.872 | 0.766 | 0.0210 | 4.868 | 1.000 | -0.000 | 0.039 | none |
| 1020 | P1020_T307 | F087 | wfi15 | 11822018 | 4.629 | 0.668 | 0.0186 | 4.637 | 1.000 | -0.000 | 0.038 | none |
| 1020 | P1020_T307 | F087 | wfi16 | 8909592 | 4.494 | 0.599 | 0.0189 | 4.493 | 1.000 | 0.000 | 0.038 | none |
| 1020 | P1020_T307 | F087 | wfi17 | 11652367 | 4.606 | 0.679 | 0.0208 | 4.603 | 1.000 | 0.001 | 0.038 | none |
| 1020 | P1020_T307 | F087 | wfi18 | 11372184 | 4.736 | 0.603 | 0.0198 | 4.734 | 1.000 | 0.001 | 0.036 | none |
| 1020 | P1020_T307 | F106 | wfi01 | 11045334 | 4.780 | 0.548 | 0.0229 | 4.780 | 1.000 | -0.001 | 0.049 | none |
| 1020 | P1020_T307 | F106 | wfi02 | 9699753 | 4.332 | 0.554 | 0.0197 | 4.332 | 1.000 | 0.000 | 0.041 | none |
| 1020 | P1020_T307 | F106 | wfi03 | 10520475 | 4.939 | 0.851 | 0.0239 | 4.927 | 1.000 | -0.001 | 0.046 | none |
| 1020 | P1020_T307 | F106 | wfi04 | 9466202 | 4.821 | 0.629 | 0.0237 | 4.825 | 1.000 | 0.000 | 0.046 | none |
| 1020 | P1020_T307 | F106 | wfi05 | 10770184 | 4.884 | 1.019 | 0.0251 | 4.888 | 1.000 | 0.001 | 0.048 | none |
| 1020 | P1020_T307 | F106 | wfi06 | 7663106 | 4.679 | 0.606 | 0.0215 | 4.681 | 1.000 | -0.000 | 0.043 | none |
| 1020 | P1020_T307 | F106 | wfi07 | 9527381 | 4.092 | 0.548 | 0.0181 | 4.084 | 1.000 | -0.000 | 0.037 | none |
| 1020 | P1020_T307 | F106 | wfi08 | 10438626 | 4.563 | 0.674 | 0.0216 | 4.558 | 1.000 | 0.000 | 0.042 | none |
| 1020 | P1020_T307 | F106 | wfi09 | 9609826 | 4.485 | 0.649 | 0.0206 | 4.498 | 1.000 | 0.000 | 0.040 | none |
| 1020 | P1020_T307 | F106 | wfi10 | 10682883 | 6.238 | 0.549 | 0.0408 | 6.234 | 1.000 | 0.000 | 0.070 | none |
| 1020 | P1020_T307 | F106 | wfi11 | 10497696 | 4.625 | 0.682 | 0.0222 | 4.628 | 1.000 | 0.000 | 0.042 | none |
| 1020 | P1020_T307 | F106 | wfi12 | 10233231 | 4.462 | 0.550 | 0.0206 | 4.467 | 1.000 | 0.000 | 0.039 | none |
| 1020 | P1020_T307 | F106 | wfi13 | 11141458 | 4.543 | 0.666 | 0.0220 | 4.540 | 1.000 | -0.000 | 0.043 | none |
| 1020 | P1020_T307 | F106 | wfi14 | 10809768 | 4.543 | 0.907 | 0.0218 | 4.538 | 1.000 | 0.000 | 0.040 | none |
| 1020 | P1020_T307 | F106 | wfi15 | 11142735 | 4.397 | 0.547 | 0.0194 | 4.398 | 1.000 | -0.000 | 0.041 | none |
| 1020 | P1020_T307 | F106 | wfi16 | 8407415 | 4.241 | 0.728 | 0.0196 | 4.235 | 1.000 | -0.000 | 0.040 | none |
| 1020 | P1020_T307 | F106 | wfi17 | 10966393 | 4.307 | 0.516 | 0.0210 | 4.298 | 1.000 | 0.000 | 0.039 | none |
| 1020 | P1020_T307 | F106 | wfi18 | 10631836 | 4.362 | 0.551 | 0.0202 | 4.362 | 1.000 | 0.000 | 0.040 | none |
| 1020 | P1020_T307 | F129 | wfi01 | 10526870 | 4.664 | 0.659 | 0.0235 | 4.665 | 1.000 | -0.000 | 0.048 | none |
| 1020 | P1020_T307 | F129 | wfi02 | 9087726 | 4.267 | 0.601 | 0.0200 | 4.262 | 1.000 | -0.000 | 0.041 | none |
| 1020 | P1020_T307 | F129 | wfi03 | 9928684 | 4.778 | 0.686 | 0.0235 | 4.783 | 1.000 | 0.001 | 0.045 | none |
| 1020 | P1020_T307 | F129 | wfi04 | 8689688 | 4.744 | 0.609 | 0.0243 | 4.747 | 1.000 | 0.000 | 0.047 | none |
| 1020 | P1020_T307 | F129 | wfi05 | 10257694 | 4.670 | 0.902 | 0.0243 | 4.677 | 1.000 | 0.001 | 0.048 | none |
| 1020 | P1020_T307 | F129 | wfi06 | 7377623 | 4.539 | 0.727 | 0.0210 | 4.547 | 1.000 | 0.000 | 0.043 | none |
| 1020 | P1020_T307 | F129 | wfi07 | 9018555 | 4.027 | 0.540 | 0.0185 | 4.032 | 1.000 | 0.000 | 0.037 | none |
| 1020 | P1020_T307 | F129 | wfi08 | 9691986 | 4.488 | 0.625 | 0.0219 | 4.487 | 1.000 | 0.000 | 0.041 | none |
| 1020 | P1020_T307 | F129 | wfi09 | 8758264 | 4.421 | 0.814 | 0.0211 | 4.430 | 1.000 | 0.000 | 0.041 | none |
| 1020 | P1020_T307 | F129 | wfi10 | 10130309 | 6.126 | 0.533 | 0.0416 | 6.120 | 1.000 | -0.000 | 0.068 | none |
| 1020 | P1020_T307 | F129 | wfi11 | 9742539 | 4.535 | 0.914 | 0.0225 | 4.532 | 1.000 | -0.000 | 0.043 | none |
| 1020 | P1020_T307 | F129 | wfi12 | 9544125 | 4.383 | 0.545 | 0.0209 | 4.382 | 1.000 | 0.001 | 0.039 | none |
| 1020 | P1020_T307 | F129 | wfi13 | 10659454 | 4.423 | 0.531 | 0.0218 | 4.421 | 1.000 | -0.000 | 0.044 | none |
| 1020 | P1020_T307 | F129 | wfi14 | 10291520 | 4.504 | 0.853 | 0.0225 | 4.501 | 1.000 | 0.001 | 0.041 | none |
| 1020 | P1020_T307 | F129 | wfi15 | 10645602 | 4.297 | 0.542 | 0.0193 | 4.300 | 1.000 | 0.000 | 0.040 | none |
| 1020 | P1020_T307 | F129 | wfi16 | 8406631 | 4.228 | 0.567 | 0.0202 | 4.226 | 1.000 | -0.000 | 0.039 | none |
| 1020 | P1020_T307 | F129 | wfi17 | 10427767 | 4.278 | 0.512 | 0.0216 | 4.280 | 1.000 | -0.000 | 0.040 | none |
| 1020 | P1020_T307 | F129 | wfi18 | 10107423 | 4.210 | 0.522 | 0.0205 | 4.211 | 1.000 | 0.000 | 0.039 | none |
| 1020 | P1020_T307 | F158 | wfi01 | 10043812 | 4.695 | 0.603 | 0.0234 | 4.695 | 1.000 | 0.000 | 0.047 | none |
| 1020 | P1020_T307 | F158 | wfi02 | 8238212 | 4.309 | 0.561 | 0.0205 | 4.301 | 1.000 | 0.000 | 0.042 | none |
| 1020 | P1020_T307 | F158 | wfi03 | 9219497 | 4.814 | 0.771 | 0.0241 | 4.814 | 1.000 | -0.000 | 0.046 | none |
| 1020 | P1020_T307 | F158 | wfi04 | 8157642 | 4.777 | 1.017 | 0.0246 | 4.789 | 1.000 | 0.000 | 0.048 | none |
| 1020 | P1020_T307 | F158 | wfi05 | 9562510 | 4.690 | 1.098 | 0.0245 | 4.694 | 1.000 | 0.000 | 0.048 | none |
| 1020 | P1020_T307 | F158 | wfi06 | 6409756 | 4.486 | 0.618 | 0.0208 | 4.497 | 1.000 | 0.001 | 0.043 | none |
| 1020 | P1020_T307 | F158 | wfi07 | 8431254 | 4.015 | 0.647 | 0.0183 | 4.016 | 1.000 | 0.001 | 0.036 | none |
| 1020 | P1020_T307 | F158 | wfi08 | 8996425 | 4.522 | 0.553 | 0.0223 | 4.523 | 1.000 | -0.000 | 0.040 | none |
| 1020 | P1020_T307 | F158 | wfi09 | 7927930 | 4.390 | 0.572 | 0.0209 | 4.393 | 1.000 | 0.001 | 0.040 | none |
| 1020 | P1020_T307 | F158 | wfi10 | 9685835 | 6.106 | 0.540 | 0.0411 | 6.104 | 1.000 | -0.001 | 0.072 | none |
| 1020 | P1020_T307 | F158 | wfi11 | 9362105 | 4.518 | 0.738 | 0.0225 | 4.518 | 1.000 | 0.001 | 0.043 | none |
| 1020 | P1020_T307 | F158 | wfi12 | 8755690 | 4.391 | 0.557 | 0.0210 | 4.392 | 1.000 | 0.001 | 0.040 | none |
| 1020 | P1020_T307 | F158 | wfi13 | 10155641 | 4.339 | 0.530 | 0.0211 | 4.342 | 1.000 | -0.000 | 0.043 | none |
| 1020 | P1020_T307 | F158 | wfi14 | 9758282 | 4.435 | 0.894 | 0.0220 | 4.429 | 1.000 | -0.000 | 0.042 | none |
| 1020 | P1020_T307 | F158 | wfi15 | 9935413 | 4.193 | 0.780 | 0.0186 | 4.186 | 1.000 | -0.001 | 0.040 | none |
| 1020 | P1020_T307 | F158 | wfi16 | 8031208 | 4.179 | 0.558 | 0.0199 | 4.172 | 1.000 | -0.000 | 0.039 | none |
| 1020 | P1020_T307 | F158 | wfi17 | 9950171 | 4.279 | 0.518 | 0.0217 | 4.276 | 1.000 | -0.000 | 0.041 | none |
| 1020 | P1020_T307 | F158 | wfi18 | 9608955 | 4.305 | 0.530 | 0.0213 | 4.303 | 1.000 | -0.000 | 0.041 | none |
| 1020 | P1020_T307 | F184 | wfi01 | 10347309 | 6.760 | 0.878 | 0.0249 | 6.771 | 1.000 | 0.000 | 0.049 | none |
| 1020 | P1020_T307 | F184 | wfi02 | 8900614 | 5.922 | 0.773 | 0.0204 | 5.927 | 1.000 | 0.000 | 0.041 | none |
| 1020 | P1020_T307 | F184 | wfi03 | 9743658 | 6.691 | 0.777 | 0.0238 | 6.707 | 1.000 | -0.001 | 0.046 | none |
| 1020 | P1020_T307 | F184 | wfi04 | 8848203 | 6.413 | 0.773 | 0.0231 | 6.418 | 1.000 | -0.000 | 0.046 | none |
| 1020 | P1020_T307 | F184 | wfi05 | 9986850 | 6.421 | 1.344 | 0.0237 | 6.421 | 1.000 | 0.000 | 0.047 | none |
| 1020 | P1020_T307 | F184 | wfi06 | 6193939 | 6.417 | 0.872 | 0.0217 | 6.404 | 1.000 | 0.000 | 0.042 | none |
| 1020 | P1020_T307 | F184 | wfi07 | 9173743 | 5.746 | 0.806 | 0.0191 | 5.750 | 1.000 | -0.000 | 0.037 | none |
| 1020 | P1020_T307 | F184 | wfi08 | 9653903 | 6.237 | 0.759 | 0.0218 | 6.254 | 1.000 | 0.001 | 0.040 | none |
| 1020 | P1020_T307 | F184 | wfi09 | 9027214 | 6.247 | 0.887 | 0.0216 | 6.254 | 1.000 | 0.001 | 0.041 | none |
| 1020 | P1020_T307 | F184 | wfi10 | 9893743 | 7.809 | 0.741 | 0.0353 | 7.797 | 1.000 | 0.000 | 0.066 | none |
| 1020 | P1020_T307 | F184 | wfi11 | 9766616 | 6.252 | 0.748 | 0.0223 | 6.243 | 1.000 | 0.001 | 0.044 | none |
| 1020 | P1020_T307 | F184 | wfi12 | 9490507 | 6.088 | 0.764 | 0.0206 | 6.092 | 1.000 | 0.000 | 0.039 | none |
| 1020 | P1020_T307 | F184 | wfi13 | 10449459 | 6.263 | 0.847 | 0.0229 | 6.252 | 1.000 | 0.000 | 0.045 | none |
| 1020 | P1020_T307 | F184 | wfi14 | 10098657 | 6.118 | 0.868 | 0.0218 | 6.124 | 1.000 | 0.000 | 0.041 | none |
| 1020 | P1020_T307 | F184 | wfi15 | 10491980 | 6.089 | 1.033 | 0.0200 | 6.081 | 1.000 | 0.000 | 0.039 | none |
| 1020 | P1020_T307 | F184 | wfi16 | 9182509 | 5.895 | 0.759 | 0.0205 | 5.890 | 1.000 | 0.001 | 0.039 | none |
| 1020 | P1020_T307 | F184 | wfi17 | 10409882 | 5.760 | 1.126 | 0.0202 | 5.752 | 1.000 | 0.000 | 0.039 | none |
| 1020 | P1020_T307 | F184 | wfi18 | 10050719 | 6.050 | 0.743 | 0.0209 | 6.046 | 1.000 | 0.000 | 0.041 | none |
| 1020 | P1020_T307 | F213 | wfi01 | 11390971 | 4.676 | 0.413 | 0.0379 | 4.675 | 1.000 | 0.000 | 0.043 | none |
| 1020 | P1020_T307 | F213 | wfi02 | 10214119 | 3.932 | 0.551 | 0.0272 | 3.929 | 1.000 | 0.000 | 0.040 | none |
| 1020 | P1020_T307 | F213 | wfi03 | 11202894 | 4.592 | 0.590 | 0.0330 | 4.588 | 1.000 | -0.000 | 0.044 | none |
| 1020 | P1020_T307 | F213 | wfi04 | 10425503 | 4.280 | 0.747 | 0.0318 | 4.281 | 1.000 | -0.000 | 0.046 | none |
| 1020 | P1020_T307 | F213 | wfi05 | 11308053 | 4.343 | 0.955 | 0.0329 | 4.340 | 1.000 | 0.001 | 0.046 | none |
| 1020 | P1020_T307 | F213 | wfi06 | 7755948 | 4.135 | 0.478 | 0.0269 | 4.130 | 1.000 | 0.000 | 0.040 | none |
| 1020 | P1020_T307 | F213 | wfi07 | 10447802 | 3.587 | 0.557 | 0.0225 | 3.588 | 1.000 | 0.000 | 0.035 | none |
| 1020 | P1020_T307 | F213 | wfi08 | 11096756 | 4.229 | 0.454 | 0.0300 | 4.225 | 1.000 | 0.001 | 0.041 | none |
| 1020 | P1020_T307 | F213 | wfi09 | 10581683 | 4.021 | 0.688 | 0.0266 | 4.023 | 1.000 | -0.001 | 0.040 | none |
| 1020 | P1020_T307 | F213 | wfi10 | 10877102 | 5.065 | 0.452 | 0.0462 | 5.057 | 1.000 | -0.000 | 0.059 | none |
| 1020 | P1020_T307 | F213 | wfi11 | 11003993 | 4.275 | 0.800 | 0.0317 | 4.273 | 1.000 | 0.000 | 0.042 | none |
| 1020 | P1020_T307 | F213 | wfi12 | 10834210 | 4.533 | 0.571 | 0.0335 | 4.531 | 1.000 | 0.001 | 0.037 | none |
| 1020 | P1020_T307 | F213 | wfi13 | 11595078 | 5.102 | 0.470 | 0.0461 | 5.102 | 1.000 | -0.000 | 0.041 | none |
| 1020 | P1020_T307 | F213 | wfi14 | 11278929 | 4.216 | 0.884 | 0.0311 | 4.217 | 1.000 | -0.000 | 0.041 | none |
| 1020 | P1020_T307 | F213 | wfi15 | 11675093 | 4.104 | 0.433 | 0.0268 | 4.101 | 1.000 | 0.000 | 0.037 | none |
| 1020 | P1020_T307 | F213 | wfi16 | 10596145 | 3.829 | 0.554 | 0.0258 | 3.829 | 1.000 | 0.001 | 0.036 | none |
| 1020 | P1020_T307 | F213 | wfi17 | 11626231 | 3.983 | 0.462 | 0.0286 | 3.985 | 1.000 | -0.000 | 0.039 | none |
| 1020 | P1020_T307 | F213 | wfi18 | 11204898 | 4.288 | 0.438 | 0.0307 | 4.293 | 1.000 | -0.000 | 0.039 | none |
| 1083 | P1083_T294 | F062 | wfi01 | 7634565 | 7.322 | 1.003 | 0.0193 | 7.327 | 1.000 | -0.000 | 0.034 | none |
| 1083 | P1083_T294 | F062 | wfi02 | 14550127 | 6.831 | 1.175 | 0.0154 | 6.831 | 1.000 | -0.000 | 0.027 | none |
| 1083 | P1083_T294 | F062 | wfi03 | 15007840 | 7.494 | 0.883 | 0.0186 | 7.509 | 1.000 | -0.001 | 0.031 | none |
| 1083 | P1083_T294 | F062 | wfi04 | 6761557 | 7.548 | 1.113 | 0.0177 | 7.575 | 1.000 | 0.001 | 0.032 | none |
| 1083 | P1083_T294 | F062 | wfi05 | 12650385 | 7.855 | 1.579 | 0.0184 | 7.852 | 1.000 | 0.000 | 0.029 | none |
| 1083 | P1083_T294 | F062 | wfi06 | 14091165 | 7.330 | 0.928 | 0.0166 | 7.351 | 1.000 | -0.000 | 0.030 | none |
| 1083 | P1083_T294 | F062 | wfi07 | 13928963 | 6.334 | 1.015 | 0.0147 | 6.323 | 1.000 | 0.000 | 0.031 | none |
| 1083 | P1083_T294 | F062 | wfi08 | 14838179 | 7.092 | 0.882 | 0.0168 | 7.087 | 1.000 | -0.000 | 0.027 | none |
| 1083 | P1083_T294 | F062 | wfi09 | 14215052 | 7.177 | 1.282 | 0.0160 | 7.162 | 1.000 | -0.000 | 0.028 | none |
| 1083 | P1083_T294 | F062 | wfi10 | 13920271 | 6.395 | 0.682 | 0.0236 | 6.350 | 1.000 | 0.000 | 0.051 | none |
| 1083 | P1083_T294 | F062 | wfi11 | 14982171 | 6.164 | 1.033 | 0.0174 | 6.122 | 1.000 | 0.000 | 0.029 | none |
| 1083 | P1083_T294 | F062 | wfi12 | 14652455 | 6.000 | 0.829 | 0.0162 | 5.994 | 1.000 | -0.001 | 0.027 | none |
| 1083 | P1083_T294 | F062 | wfi13 | 13480420 | 3.860 | 0.502 | 0.0161 | 3.860 | 1.000 | 0.000 | 0.026 | none |
| 1083 | P1083_T294 | F062 | wfi14 | 13380724 | 5.206 | 0.851 | 0.0170 | 5.181 | 1.000 | -0.000 | 0.027 | none |
| 1083 | P1083_T294 | F062 | wfi15 | 14463051 | 5.404 | 0.751 | 0.0148 | 5.420 | 1.000 | 0.001 | 0.025 | none |
| 1083 | P1083_T294 | F062 | wfi16 | 12045191 | 2.752 | 0.422 | 0.0145 | 2.852 | 1.000 | 0.000 | 0.020 | none |
| 1083 | P1083_T294 | F062 | wfi17 | 13855463 | 4.268 | 0.531 | 0.0174 | 4.259 | 1.000 | 0.000 | 0.025 | none |
| 1083 | P1083_T294 | F062 | wfi18 | 13869431 | 6.175 | 0.726 | 0.0194 | 6.117 | 1.000 | 0.000 | 0.025 | none |
| 1083 | P1083_T294 | F106 | wfi01 | 12101938 | 5.871 | 0.747 | 0.0178 | 5.923 | 1.000 | 0.000 | 0.035 | none |
| 1083 | P1083_T294 | F106 | wfi02 | 12915871 | 5.819 | 0.784 | 0.0153 | 5.778 | 1.000 | -0.001 | 0.030 | none |
| 1083 | P1083_T294 | F106 | wfi03 | 7905214 | 7.147 | 1.527 | 0.0190 | 7.136 | 1.000 | -0.000 | 0.033 | none |
| 1083 | P1083_T294 | F106 | wfi04 | 11759362 | 5.361 | 1.034 | 0.0187 | 5.314 | 1.000 | -0.000 | 0.034 | none |
| 1083 | P1083_T294 | F106 | wfi05 | 12813139 | 6.180 | 1.003 | 0.0184 | 6.146 | 1.000 | 0.000 | 0.035 | none |
| 1083 | P1083_T294 | F106 | wfi06 | 11098929 | 6.208 | 0.855 | 0.0158 | 6.164 | 1.000 | -0.000 | 0.031 | none |
| 1083 | P1083_T294 | F106 | wfi08 | 12619355 | 5.078 | 0.671 | 0.0161 | 5.090 | 1.000 | 0.000 | 0.031 | none |
| 1083 | P1083_T294 | F106 | wfi09 | 10877331 | 6.136 | 0.842 | 0.0161 | 6.142 | 1.000 | 0.001 | 0.030 | none |
| 1083 | P1083_T294 | F106 | wfi10 | 11669738 | 7.580 | 0.835 | 0.0241 | 7.514 | 1.000 | -0.000 | 0.052 | none |
| 1083 | P1083_T294 | F106 | wfi11 | 11607425 | 6.296 | 1.027 | 0.0166 | 6.314 | 1.000 | -0.001 | 0.032 | none |
| 1083 | P1083_T294 | F106 | wfi12 | 11996176 | 6.283 | 0.859 | 0.0155 | 6.248 | 1.000 | -0.000 | 0.030 | none |
| 1083 | P1083_T294 | F106 | wfi13 | 12519042 | 6.566 | 0.842 | 0.0172 | 6.561 | 1.000 | -0.001 | 0.030 | none |
| 1083 | P1083_T294 | F106 | wfi14 | 5448806 | 6.381 | 1.579 | 0.0152 | 6.310 | 1.000 | 0.000 | 0.031 | none |
| 1083 | P1083_T294 | F106 | wfi15 | 9392057 | 6.418 | 0.940 | 0.0152 | 6.388 | 1.000 | 0.000 | 0.027 | none |
| 1083 | P1083_T294 | F106 | wfi16 | 11149322 | 6.318 | 1.029 | 0.0151 | 6.319 | 1.000 | -0.000 | 0.032 | none |
| 1083 | P1083_T294 | F106 | wfi17 | 10310227 | 6.238 | 0.891 | 0.0153 | 6.235 | 1.000 | -0.001 | 0.027 | none |
| 1083 | P1083_T294 | F106 | wfi18 | 12305933 | 6.490 | 0.872 | 0.0158 | 6.475 | 1.000 | -0.001 | 0.027 | none |
| 1083 | P1083_T294 | F146 | wfi01 | 10253892 | 3.951 | 0.398 | 0.0308 | 3.971 | 1.000 | 0.000 | 0.042 | none |
| 1083 | P1083_T294 | F146 | wfi02 | 10368427 | 3.818 | 0.428 | 0.0247 | 3.782 | 1.000 | 0.000 | 0.034 | none |
| 1083 | P1083_T294 | F146 | wfi03 | 6688303 | 4.316 | 0.526 | 0.0260 | 4.291 | 1.000 | -0.001 | 0.038 | none |
| 1083 | P1083_T294 | F146 | wfi04 | 9881321 | 3.768 | 0.449 | 0.0304 | 3.670 | 1.000 | 0.000 | 0.045 | none |
| 1083 | P1083_T294 | F146 | wfi05 | 9394382 | 4.137 | 0.760 | 0.0288 | 4.098 | 1.000 | 0.000 | 0.042 | none |
| 1083 | P1083_T294 | F146 | wfi06 | 9039465 | 4.072 | 0.568 | 0.0249 | 4.005 | 1.000 | 0.001 | 0.037 | none |
| 1083 | P1083_T294 | F146 | wfi08 | 9955109 | 3.523 | 0.465 | 0.0255 | 3.516 | 1.000 | -0.000 | 0.037 | none |
| 1083 | P1083_T294 | F146 | wfi09 | 8153129 | 3.988 | 0.610 | 0.0247 | 4.010 | 1.000 | -0.001 | 0.033 | none |
| 1083 | P1083_T294 | F146 | wfi10 | 9245462 | 5.756 | 0.689 | 0.0498 | 5.708 | 1.000 | 0.001 | 0.066 | none |
| 1083 | P1083_T294 | F146 | wfi11 | 9069529 | 4.043 | 0.712 | 0.0254 | 4.045 | 1.000 | 0.001 | 0.038 | none |
| 1083 | P1083_T294 | F146 | wfi12 | 9235818 | 4.152 | 0.474 | 0.0253 | 4.123 | 1.000 | -0.001 | 0.036 | none |
| 1083 | P1083_T294 | F146 | wfi13 | 9633881 | 4.061 | 0.468 | 0.0243 | 4.025 | 1.000 | -0.000 | 0.039 | none |
| 1083 | P1083_T294 | F146 | wfi14 | 5209393 | 4.175 | 0.865 | 0.0231 | 4.158 | 1.000 | 0.001 | 0.038 | none |
| 1083 | P1083_T294 | F146 | wfi15 | 7364043 | 3.967 | 0.519 | 0.0216 | 3.954 | 1.000 | 0.000 | 0.034 | none |
| 1083 | P1083_T294 | F146 | wfi16 | 7534181 | 4.074 | 0.636 | 0.0225 | 4.082 | 1.000 | -0.000 | 0.036 | none |
| 1083 | P1083_T294 | F146 | wfi17 | 8181481 | 4.277 | 0.499 | 0.0257 | 4.253 | 1.000 | -0.001 | 0.037 | none |
| 1083 | P1083_T294 | F146 | wfi18 | 10106537 | 4.129 | 0.476 | 0.0236 | 4.103 | 1.000 | 0.000 | 0.036 | none |
| 1083 | P1083_T294 | F158 | wfi01 | 6942773 | 6.420 | 0.920 | 0.0185 | 6.395 | 1.000 | -0.000 | 0.038 | none |
| 1083 | P1083_T294 | F158 | wfi02 | 10466236 | 6.377 | 0.902 | 0.0154 | 6.361 | 1.000 | 0.000 | 0.029 | none |
| 1083 | P1083_T294 | F158 | wfi03 | 11819301 | 6.747 | 1.158 | 0.0186 | 6.715 | 1.000 | 0.001 | 0.035 | none |
| 1083 | P1083_T294 | F158 | wfi04 | 8424687 | 6.761 | 0.952 | 0.0174 | 6.729 | 1.000 | 0.001 | 0.034 | none |
| 1083 | P1083_T294 | F158 | wfi05 | 9337422 | 7.553 | 1.005 | 0.0188 | 7.502 | 1.000 | 0.000 | 0.033 | none |
| 1083 | P1083_T294 | F158 | wfi06 | 10937191 | 7.061 | 0.945 | 0.0169 | 7.107 | 1.000 | -0.001 | 0.032 | none |
| 1083 | P1083_T294 | F158 | wfi07 | 10479541 | 5.962 | 0.872 | 0.0144 | 5.919 | 1.000 | -0.000 | 0.031 | none |
| 1083 | P1083_T294 | F158 | wfi08 | 11404551 | 6.779 | 0.913 | 0.0163 | 6.787 | 1.000 | -0.001 | 0.030 | none |
| 1083 | P1083_T294 | F158 | wfi09 | 10553766 | 6.698 | 0.932 | 0.0159 | 6.679 | 1.000 | 0.001 | 0.031 | none |
| 1083 | P1083_T294 | F158 | wfi10 | 11405244 | 6.806 | 0.877 | 0.0277 | 6.741 | 1.000 | -0.000 | 0.052 | none |
| 1083 | P1083_T294 | F158 | wfi11 | 10446316 | 5.892 | 0.958 | 0.0170 | 5.851 | 1.000 | -0.001 | 0.031 | none |
| 1083 | P1083_T294 | F158 | wfi12 | 12065565 | 5.479 | 0.752 | 0.0153 | 5.554 | 1.000 | 0.000 | 0.028 | none |
| 1083 | P1083_T294 | F158 | wfi13 | 9898751 | 4.862 | 0.675 | 0.0165 | 4.809 | 1.000 | 0.001 | 0.031 | none |
| 1083 | P1083_T294 | F158 | wfi14 | 11002318 | 5.531 | 0.747 | 0.0165 | 5.434 | 1.000 | -0.001 | 0.029 | none |
| 1083 | P1083_T294 | F158 | wfi15 | 11329966 | 5.736 | 0.807 | 0.0150 | 5.782 | 1.000 | -0.000 | 0.029 | none |
| 1083 | P1083_T294 | F158 | wfi17 | 10368227 | 5.177 | 0.688 | 0.0176 | 5.175 | 1.000 | -0.001 | 0.029 | none |
| 1083 | P1083_T294 | F158 | wfi18 | 10259560 | 5.788 | 0.867 | 0.0171 | 5.851 | 0.999 | 0.001 | 0.027 | none |
| 1083 | P1083_T294 | F213 | wfi01 | 12259991 | 5.236 | 0.616 | 0.0342 | 5.286 | 1.000 | 0.000 | 0.037 | none |
| 1083 | P1083_T294 | F213 | wfi02 | 12588822 | 4.358 | 0.571 | 0.0225 | 4.325 | 1.000 | -0.000 | 0.028 | none |
| 1083 | P1083_T294 | F213 | wfi03 | 8516918 | 5.170 | 0.789 | 0.0268 | 5.165 | 1.000 | 0.001 | 0.033 | none |
| 1083 | P1083_T294 | F213 | wfi04 | 12357762 | 4.569 | 0.863 | 0.0263 | 4.504 | 1.000 | -0.001 | 0.035 | none |
| 1083 | P1083_T294 | F213 | wfi05 | 11987603 | 4.803 | 1.117 | 0.0267 | 4.784 | 1.000 | 0.000 | 0.034 | none |
| 1083 | P1083_T294 | F213 | wfi06 | 12270748 | 4.479 | 0.521 | 0.0211 | 4.422 | 1.000 | -0.000 | 0.030 | none |
| 1083 | P1083_T294 | F213 | wfi08 | 12145856 | 4.539 | 0.685 | 0.0252 | 4.556 | 1.000 | 0.000 | 0.031 | none |
| 1083 | P1083_T294 | F213 | wfi09 | 11660134 | 4.559 | 0.525 | 0.0221 | 4.562 | 1.000 | -0.001 | 0.027 | none |
| 1083 | P1083_T294 | F213 | wfi10 | 11871775 | 6.500 | 0.515 | 0.0480 | 6.471 | 1.000 | 0.000 | 0.057 | none |
| 1083 | P1083_T294 | F213 | wfi11 | 12303169 | 4.770 | 0.742 | 0.0257 | 4.722 | 1.000 | 0.000 | 0.032 | none |
| 1083 | P1083_T294 | F213 | wfi12 | 11922548 | 4.925 | 0.595 | 0.0255 | 4.925 | 1.000 | 0.000 | 0.029 | none |
| 1083 | P1083_T294 | F213 | wfi13 | 12512355 | 5.691 | 0.514 | 0.0364 | 5.677 | 1.000 | -0.000 | 0.030 | none |
| 1083 | P1083_T294 | F213 | wfi14 | 10135054 | 4.770 | 0.742 | 0.0246 | 4.760 | 1.000 | -0.000 | 0.030 | none |
| 1083 | P1083_T294 | F213 | wfi15 | 11984838 | 4.570 | 0.655 | 0.0217 | 4.638 | 1.000 | -0.000 | 0.025 | none |
| 1083 | P1083_T294 | F213 | wfi16 | 9433530 | 4.483 | 0.566 | 0.0214 | 4.487 | 1.000 | 0.000 | 0.032 | none |
| 1083 | P1083_T294 | F213 | wfi17 | 12128580 | 4.563 | 0.511 | 0.0229 | 4.573 | 1.000 | -0.000 | 0.029 | none |
| 1083 | P1083_T294 | F213 | wfi18 | 12076563 | 4.740 | 0.560 | 0.0233 | 4.742 | 1.000 | -0.001 | 0.027 | none |

Median-stack pixel verification (fresh range reads, pre-stated
threshold corr >= 0.5 on H8 maps): 20 of 20 finalists
PASS (1020 P1020_T120 F062 wfi01 corr 0.854, 1020 P1020_T120 F062 wfi02 corr 0.854, 1020 P1020_T120 F062 wfi03 corr 0.855, 1020 P1020_T120 F062 wfi04 corr 0.853, 1020 P1020_T120 F062 wfi05 corr 0.855, 1020 P1020_T120 F062 wfi06 corr 0.855, 1020 P1020_T120 F062 wfi07 corr 0.854, 1020 P1020_T120 F062 wfi08 corr 0.854, 1020 P1020_T120 F062 wfi09 corr 0.854, 1020 P1020_T120 F062 wfi10 corr 0.855, 1020 P1020_T120 F062 wfi11 corr 0.855, 1020 P1020_T120 F062 wfi12 corr 0.854, 1020 P1020_T120 F062 wfi13 corr 0.854, 1020 P1020_T120 F062 wfi14 corr 0.854, 1020 P1020_T120 F062 wfi15 corr 0.855, 1020 P1020_T120 F062 wfi16 corr 0.854, 1020 P1020_T120 F062 wfi17 corr 0.853, 1020 P1020_T120 F062 wfi18 corr 0.853, 1020 P1020_T120 F087 wfi01 corr 0.854, 1020 P1020_T120 F087 wfi02 corr 0.855). Only groups passing the frozen
gates, this verification, and with the planted test passing (20)
are carried as verified headline patterns. Planted recovery: seeded
per-pixel pattern RMS 10 x1e-3 into all frames of one measurable
group, corr 1.000, amplitude ratio 1.000 (status PASS; frozen corr >= 0.9 and ratio in [0.5, 2.0]; target 1020 P1020_T120 F062 wfi01). Near-passes passing gates 1+2+3 but failing the
bright gate (0): none. Full per-group quantities,
including raw all-scale covariances (descriptive only), are in
tables.txt.

## Controls

Split-half (independent units at different pointings; epochs for
T307); 3 circular shifts + 2 seeded permutations of the late H8 half
per group (the operative null, also the false-positive calibration in
tables.txt); bright-source bbox-dilation variant; within-texp-class
cross-detector and cross-filter full-map correlations (never across
texp classes; the 1020 cross-texp correlation is descriptive only);
180-degree rotation; 16 tile band covariances; planted per-pixel
recovery through the identical stacking path plus a null plant;
median-stack pixel verification of finalists on fresh range reads.

## Confidence

Statements are limited to the frozen sample and to ordinary pixels
surviving the clip: persistently extreme defective pixels are excluded
by the clip and are the separate static-defect census observable.
T120 and T294 are single-date strip classes with 2-vs-1 unit halves:
their sensitivity is correspondingly lower and their reproducibility
is strip-position reproducibility on one date, not cross-epoch.
Bbox masking leaves bright-star wings partially unmasked by design;
the bright-dilation variant bounds that term. The 1e-3 materiality
floor means shared variance below 0.1% RMS is reported as a limit at
the stated per-group null floor. The 1083 stare segments are not
measured (single pointing: sky-fixed and detector-fixed structure are
confounded there).

## Not checked

Live validator: coordinator only (the agent ran the offline validator).
Known-object and archive checks: not applicable (no objects claimed).
Direct preceding-exposure latent pairing: NOT RUN (the quantity is a
multi-unit two-half covariance, not a single-exposure feature; the
clip and dilation variant bound sparse latents, and the ecliptic
persistence measurement PR1417 covers that term on these programs).
Satellite trails are not explicitly masked (stated limitation).

## Scope against neighbouring measurements

The 128-px-block sky-flat patterns in this field average native pixels
away by construction (quoted here only as the sample/plane source);
the per-amplifier segment census measures channel-boundary steps from
those blocks; the wave-39 per-pixel flatpix measurements are in
disjoint fields (bulge 1054, Kepler tile 1087, LMC 1018/1006) with the
same observable; star-flat (PR1076) is catalogue-level coarse-bin
sensitivity in deep fields; the ecliptic static-defect census counts
extreme pixels this estimator clips out. None measures the native
per-pixel gain distribution in 1020/1083, and no exposure-time class
is pooled with another here.
