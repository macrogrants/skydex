# muse_lmcrsg — dated rules

Frozen: 2026-12-12 by the coordinator from the completed step-zero aggregates
(work/muse_lmcrsg/stepzero_audit.txt, agent-run 2026-12-13T02:49Z segment),
BEFORE any census/box count. The agent session ended at the load gate with
scripts complete; the design below is the agent frozen design in HANDOFF.md.

## Scope and novelty
LMC red-supergiant bright-end CMD census. Distinct from lmcrgb PR940 (faint
RGB/AGB box, unsaturated F158 18-23 tier; this search is the bright complement
F158<18, disjoint at F158=18) and lmcmira PR933 (cross-epoch trends, 55-star
saturated-collapsed parent, no CMD census). No Roman LMC RSG census found in
Skydex index / progress files / code/muse_* list at agent novelty check.

## Step-zero findings (aggregates only, before freezing)
- 1018: 865 exposures, all F146 (no colour from 1018 alone); colours from
  program 1006 pointing visit 01001001 idx047 via the lmcrgb matched flow
  (read-only reuse, provenance in tables).
- Saturation (both-epoch unsaturated fraction, common_valid): 0.000 at
  F158 13.5-17.5, 0.035 at 17.5-18, 0.929 at 18-18.5. The bright RSG regime
  is saturated in 1018; Tier S counts are diagnostic only.
- Colour completeness: sn10fin ~0.99+ at F158>=17.5 bins in the audit.
- OGLE OSARG RGB control quantiles (matched): c106 q05=0.267, c129 q05=0.162.

## Frozen selection (before any box count)
- Parent Sdiag: common_valid + finite/SN>=10 in F106/F129/F158 + sharpness
  0.35-1.10 + F158 in [12,18), NO saturation cut.
- Tier U (unsaturated tail): Sdiag + sat1<=0.2 and sat2<=0.2.
- Box R: F106-F158 >= 0.25 AND F129-F158 >= 0.15, no upper bound
  (OGLE OSARG q05-based, Planck-checked).
- Descriptive cool subset: R + finite F062-F158 >= 1.0. lmcrgb box G
  tabulated as reference only.
- Controls: c106/c129 +-0.30 shifts, blue mirror, faint 18-23 same-colour
  magnitude-shift, per-detector, descriptive annuli. No completeness
  correction. No per-star claims for saturated sources.
- OGLE/ext overlap at 1 arcsec offset-corrected to Sdiag and to common;
  groups OSARG RGB/AGB (OGLE3+EROS2), Mira, SRV, Gaia LPV, RRlyr negative,
  SIMBAD Y*O/Y*?, VSX YSO, SIMBAD WR. On-disk provenance:
  work/lmcvar/ext/ext_all.parquet + query_log.csv (2026-12-11 builds);
  zero ext rows with supergiant/SG/RSG vtype at agent check.

## Reporting
Counts real vs controls per tier; saturation fractions per bin; OGLE overlap
disposition. Saturated-tier counts are diagnostics, never candidates.
