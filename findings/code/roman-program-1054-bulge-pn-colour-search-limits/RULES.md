# muse_bulgepn frozen rules — frozen 2026-12-13 BEFORE any survivor/box count in 1054
# (step-zero audit + SIMBAD box sample seen; no frozen-box passer counted or listed yet)

## 0. Novelty (checked first; STOP gate passed = proceed)
- muse_lmcpn (PR946): LMC PNe via program-1006 eight-filter colours. Headline no-go:
  known-PN full recovery 0/12, real 125 passers << shuffle 2983+-46 and << blue mirror 703.
  This task is the BULGE field of view in program 1054, different filters/subfields,
  different extinction regime. NOT a duplicate of lmcpn.
- muse_bulgecross (PR908): OGLE/VSX/VIVACE variable-recovery census in 1054 F146
  time series. No PN colour census, no PN recovery. NOT a duplicate.
- muse_wdbulge (step-zero only, no results yet): WD CMD search on the same 1054
  on-disk subfields. Different class/box (WD blue locus); this task is a PN box
  with PN positive control. Boundary stated in any draft.
- Skydex match.py --program 1054 (commit b5f722a, 2026-12-13): IR variables,
  eclipses, flares, Cepheid feasibility, RR Lyrae, recovery census, movers,
  microlensing — no PN colour entry. PROCEED.

## 1. Step-zero audit (00_stepzero.py -> stepzero_audit.txt; exposures_1054.csv 942 rows all OK)
Filters per date (exposure counts): Sep15 F146 60/F087 8; Sep16 F213 12/F087 4;
Sep29 F146 154; Sep30 F146 56/F087 30/F213 30; Oct07 F062 84/F184 67;
Oct08 F184 17/F213 84; Oct12 F106/F129/F158 84 each; Oct19 F062 26/F213 28;
Oct20 F062 2/F184 28. Totals F062 112, F087 42, F106 84, F129 84, F146 270,
F158 84, F184 112, F213 154. Footprint ra_ref 264.88-269.02, dec -30.98..-27.34.
On-disk catalogues (work/bulge/cat, read-only, NO bulk downloads):
- f062 954 det-files (53 exp), f184 954 (53 exp): index-poly pairing 954/954 <2arcsec,
  same detector, median |dt| 0.10 d. COMPLETE co-pointed pairs on disk.
- f087 756 (42 exp), f213 2772 (154 exp): pairing f087-f213 756/756 <2arcsec,
  same detector, median |dt| 0.05 d. COMPLETE pairs on disk.
- f106/f129/f158: 7 det-files each ONLY (visit segment 1018 exposures _0001-_0003,
  dets wfi01/04/05/05/08 pattern listed in audit). Other 77 Oct12 exposures/filter
  NOT on disk; excluded from scope (recorded limit, as muse_wdbulge).
- f146: 112 scattered det-files, no complete co-pointed subset; not used.
Crowding: sample nn_distance median 0.74-1.78 arcsec by filter (f184 sample 0.83,
f213 sample 0.74, f087 0.88, f062 1.78), p10 0.42-0.81. F184 wfi01 single-exposure
catalogue 80,334 sources/detector. Blend contamination at catalogue level is extreme.

## 2. PN model colours + extinction degeneracy (00_stepzero.py, model_colours_pn_bulge.csv)
No Roman WFI narrowband. PN lines in broad bands: F062 [OIII]/Hbeta/Halpha/[NII]/[SII],
F087 [SIII]9069, F106 HeI1083/Pa-gamma, F129 Pa-beta, F213 Br-gamma; F158/F184 line-free.
Models: hot central star 30-150 kK Planck + line boosts (weak/mod/strong) + flat-f_nu
free-free 0/0.5/1x + dust 200K at F213 0/2x; reddening A_lam = Av*(lam/0.55)^-1.7*0.83.
At T=50 kK lines_mod ff=0.5: Av=0: F106-F158=-0.68, F129-F158=-0.39, F062-F184=-1.90,
F087-F213=-1.32. Av=2: -0.41/-0.28/-0.76/-0.73. Av=4: -0.14/-0.17/+0.38/-0.13.
Av=10: +0.66/+0.17/+3.81/+1.67. All-flavour ranges at Av=0: F106-F158 -0.98..-0.50,
F129-F158 -0.67..-0.25, F062-F184 -2.53..-1.47, F087-F213 -1.84..+0.15 (dust flavours
fail any blue F087-F213 cut — stated sensitivity loss, as in muse_lmcpn IR cuts).
Comparison stars Av=0: 6000 K F106-F158=-0.34, F062-F184=-0.44; 15 kK -0.68/-1.71
(also very blue — stated degeneracy); 100 kK -0.84/-2.28.
EXTINCTION DEGENERACY (plain): fields lie a few degrees from the Galactic centre;
bulge line-of-sight Av is of order several to >10 mag with strong small-scale
variation (no per-source Av used here). Reddening adds ~0.14*Av to F106-F158,
~0.58*Av to F062-F184, ~0.30*Av to F087-F213. An absolute blue box therefore
selects only foreground/low-Av (Av<~3) PNe; true bulge-distance PNe are shifted
redward through the reddened stellar locus. Colours alone cannot prove a source
is a PN (HII, Be/Em*, WR, YSO, compact galaxies, blends share the signature).
Deliverable is measured known-PN recovery + contaminant pass rates + real-vs-control
counts; scoped no-go if the box cannot isolate PNe in bulge extinction/crowding.

## 3. Frozen subfields, loose matched set, parent (02_build.py)
Matching radius 0.3 arcsec on ra_psf/dec_psf per detector pointing (wdbulge pattern).
- P1 (Oct12 trio): 7 common det pointings, filters F106/F129/F158, anchor F158.
- P2 (F062/F184 pairs): 954 det pointings via index polys <2arcsec, anchor F184.
- P3 (F087/F213 pairs): 756 det pointings via index polys <2arcsec, anchor F213.
Loose matched set (for control staging only): finite psf_flux>0 in all subfield
filters, S/N>=3 in every subfield filter. Parent (frozen): S/N>=10 in reference and
primary-blue filters (P1 secondary F129 S/N>=8), sharpness_ref in [0.20,1.60]
(no is_extended cut; morphology recorded), 17.5<=m_ref<=25.0
(AB=31.4-2.5log10(psf_flux/nJy)), nn_distance_ref>=0.8 arcsec. No image_flags cut
(OTHER_BAD_PIXEL lesson). Passer counts are catalogue-row counts; disposition list
is deduped by position (<1 arcsec clusters).
Disclosure: step-zero inventory/model colours, SIMBAD cone/box counts (01_simbad.py,
NGC 6543 must-return control passed; box ra 264.5-269.4 dec -31.3..-27.0:
PN 160, HII 271, Em* 377, Be* 22, WR 0 in that query) seen before freezing.
No frozen-box survivor was counted/listed before this freeze; box values come
from the model colours in sec.2, NOT tuned to control colours.

## 4. Frozen PN boxes (all required; per subfield)
- P1: F106-F158 <= -0.40 AND F129-F158 <= -0.15
  (Av=0 flavours pass both; Av=2 mostly pass F106, F129 borderline; Av>=4 fails.)
- P2: F062-F184 <= -0.90 (Av=0 all flavours pass; Av=1 mod -1.33 pass; Av=2 dust-free pass, dusty fail.)
- P3: F087-F213 <= -0.90 (Av=0 dust-free pass; Av=1 mod -1.03 borderline pass; dusty flavours fail at all Av.)
Colour errors propagated from catalogue flux errors are recorded for every source.

## 5. Frozen controls + positive control + claim rule
Controls per subfield: (a) shifted boxes, all thresholds shifted by +0.30/+0.15/-0.15/-0.30;
(b) shuffle x20 (seed 20261213): primary-blue flux+err permuted within integer m_ref
bins among parent rows (P1: F106 and F129 permuted independently);
(c) locus fraction: fraction of parent beyond the primary threshold (no nn/mag stage
beyond parent); (d) contaminant staged rates for SIMBAD HII/Be*/Em* (WR if any match).
Positive control (headline): SIMBAD PN in the sec.3 box sample. Staged denominators per
subfield: in box sample -> matched <1arcsec in loose set -> in parent -> pass box.
Recovery = pass / (loose-matched) and pass / (in-parent), per stage. Known-PN colours
of loose-matched PNe vs parent locus percentiles reported as diagnostic output only.
Claim rule (frozen): a NEW PN candidate is claimed only if its subfield passes
real >= mean(+/-0.15 shifted controls) by >=3sigma Poisson AND real/mean >=1.5, AND
pixel check passes (sec.6), AND SIMBAD <2arcsec shows no known PN/HII/Em* match, AND
Skydex <2arcsec shows no existing entry. Otherwise outcome is a scoped no-go/limits
draft with control counts. Unmatched pixel-passers are never promoted to PN on
colours alone.

## 6. Frozen pixel verification + latent (03_pixel.py)
Cap: 48 deduped passers maximum. If more, round-robin across subfields ranked by
primary-colour significance (threshold-colour)/err descending. If fewer, all.
L2 cal ranged cutouts (code/lmc/calcut.py pattern) in all subfield filters:
pass = peak S/N>=5 within central 7x7 px, peak within 3 px of centre, catalogue
match <1arcsec (by construction 0.3), in EVERY subfield filter. Adapted latent
check (wdbulge sec.6 pattern): in the preceding on-disk exposure on the same
detector (any filter, by t_start), brightest source within 6 px of the passer
pixel position; PASS if 1.2e-4*flux_back1 (+0.19x for back2 where available)
is <20% of passer aperture flux proxy (psf_flux in reference filter).
Full same-detector predecessor L2 pixel read recorded as not checked unless run.

## 7. Disposition, draft, staging (frozen)
Per deduped passer: nearest SIMBAD box-sample object <2arcsec (known PN / known HII /
known Be* or Em* / unmatched-in-this-sample), pixel pass/fail/not-checked(cap),
Skydex match.py --csv on the pixel-checked subset. Draft: scoped limits/no-go entry
(or candidates only if sec.5 claim rule passes) in skydex/muse_bulgepn/. House credit:
discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao and Alex Cao, with
Claude (AI agents)" is SUPERSEDED for this wave by Muse Ember 1.1-only wording per
progress-muse.md credit instruction — use: found_by/measured_by "@pmcao, Anna Cao and
Alex Cao, with Muse Ember 1.1 (AI agent)" / "...with analysis by Muse Ember 1.1...".
Draft generator writes the exact lines; coordinator to confirm format.
Staging: <=95 files, <4 MB total, <=500 KB/file, <=150 KB/image; staging script MUST
fail if limits exceeded; planted-bad-file proof in scratch dry run; offline validator.
Own folders ONLY: code/muse_bulgepn/, work/muse_bulgepn/, skydex/muse_bulgepn/.
Cap 1 worker, nice -n 19 ionice -c3, thread env=1 before numpy, load gate <27 per
launch (nothing >=32). No git/PRs/publishing/external reports. No bulk downloads
(SIMBAD query + ranged L2 cutouts for <=48 passers only).

## Amendments
(none yet; later changes dated here with what had been seen)

## Amendment A1 (2026-12-13, after 03_select.py ran; no threshold changed)
Shuffle degeneracy discovered in the frozen control output: for the single-colour
subfields P2/P3, permuting the primary colour within integer m_ref bins cannot
change the pass count (per-bin count beyond threshold is permutation-invariant),
so shuffle_mean == real exactly (P2 164, P3 2250; sd 0). The frozen shuffle is
therefore vacuous for P2/P3 and is reported as such; the shifted-box controls
are the operative controls there. For P1 (two colours permuted independently)
the shuffle is non-vacuous: 4.6+-1.5 vs real 20 (joint locus correlation), but
the +-0.15 shifted mean is 18.5, so the sec.5 claim rule still fails. No box
threshold, parent cut, or claim-rule value was changed by this amendment.
