# muse_bulgeagb frozen rules — frozen 2026-12-13 BEFORE any very-red box count in 1054
# (step-zero inventory + AGB model colours seen; no box passer counted or listed yet)

## 0. Novelty (checked first; STOP gate passed = proceed)
- muse_lmcmira: LMC 1018 F146 long-trend Mira search (55-star bright-red parent, 0 passers P>=30d trends). Different field/program/filters/question. NOT duplicate.
- muse_bulgepn (PR1039): bulge PN BLUE boxes in same 1054 subfields; opposite colour tail, PN positive control 0. This task is the RED tail (extreme/dust AGB). Boundary stated in draft.
- muse_lmcrgb (PR940): LMC 1006-colour RGB/AGB CMD census. Different field. muse_carbonstars: deep fields 1049/1062/1084, excludes f158-f184>=0.80 rises. muse_miradeep: PFAC 1084 variability. muse_bulgecross (PR908): F146 variable recovery, no colour census.
- Skydex/gh grep 2026-12-13: no bulge extreme-AGB/dust-enshrouded census entry. PROCEED.

## 1. Step-zero audit (00_stepzero.py -> stepzero_audit.txt, model_colours_agb_bulge.csv)
Exposures_1054: 942 rows. Totals F062 112, F087 42, F106 84, F129 84, F146 270, F158 84, F184 112, F213 154.
On-disk catalogues (work/bulge/cat, read-only, NO bulk downloads):
- f062/f184 954 det-files each (53 exp): pairing 954/954 <2arcsec same detector. COMPLETE pairs on disk.
- f087 756 (42 exp), f213 2772 (154 exp): pairing f087-f213 756/756 <2arcsec. COMPLETE pairs.
- f106/f129/f158: 7 det-files each ONLY (Oct12 segment 1018, 3 exposures). Other 77 exposures/filter NOT on disk; excluded (recorded limit).
- f146: 112 scattered det-files, no complete co-pointed subset; not used as a colour filter (no F146 colour pair).
Model colours (Planck star 2200-4000K + dust 500/800/1200K fdust 0-10 x star-at-F213 + Av grid 0/3/6/10/15, A_lam=Av*(lam/0.55)^-1.7*0.83):
At Av=0, T2800 fdust0: F062-F184=+2.49, F087-F213=+0.98, F106-F158=+0.47, F129-F158=+0.15. T2200 dust800 fdust3: +5.00/+3.48/+1.33/+0.68. T3400 dust-free: +1.48/+0.36/+0.18/+0.03 (fails all frozen boxes: only cool/dusty AGB selected, stated).
Comparison dust-free stars: 6000K Av0 -0.44/-0.79/-0.34/-0.20; Av6 +2.99/+1.00/+0.46/+0.13; Av10 +5.27/+2.20/+1.00/+0.36. 3500K Av6 +4.78/+2.08/+0.95/+0.35.
EXTINCTION DEGENERACY (plain): bulge Av of order several to >10, small-scale varying. Reddening adds ~0.57*Av to F062-F184, ~0.30*Av to F087-F213, ~0.13*Av to F106-F158. A red box selects reddened normal stars as well as dusty AGB; colours alone never prove extreme-AGB status. Deliverable = measured known-LPV recovery + real-vs-control counts; scoped limits if no excess.

## 2. Subfields, loose set, parent, saturation handling (02_build.py, 03_select.py)
Matching 0.3arcsec ra_psf/dec_psf per detector pointing (bulgepn pattern, copied logic in own dir).
- SA (F062/F184 pairs): 954 det pointings, anchor F184, colour F062-F184.
- SB (F087/F213 pairs): 756 det pointings, anchor F213, colour F087-F213.
- SC (Oct12 trio): 7 common (segment,det) pointings F106/F129/F158, anchor F158, colours F106-F158 + F129-F158.
Loose matched set (staged controls only): finite psf_flux>0, S/N>=3 in every subfield filter.
Parent (frozen, unsaturated tier): S/N>=10 in ref and primary-blue filters (SC secondary F129 S/N>=8), sharpness_ref in [0.20,1.60] (no is_extended cut), 17.5<=m_ref<=25.0 (AB=31.4-2.5log10(psf_flux/nJy)), nn_distance_ref>=0.8arcsec. No image_flags cut (OTHER_BAD_PIXEL lesson).
SATURATION: bright tier m_ref<17.5 counted DIAGNOSTICALLY per subfield (loose rows and fraction of known-LPV loose matches there); no candidate claimed from m_ref<17.5 because catalogue fluxes there are saturation-suspect (lmcrgb/lmcmira lesson: both-unsaturated fraction ~0 below F146 17.5 in LMC exposures). Pixel saturation flag recorded for pixel sample (any saturated pixel in central 7x7 in ref filter -> pixel SAT flag, not pass).

## 3. Frozen very-red boxes (all required; from sec.1 models, NOT tuned to data)
- SA: F062-F184 >= +2.00  (T2800 dust-free Av0 passes; T3400 dust-free Av0 fails; 6000K needs Av~9)
- SB: F087-F213 >= +1.00  (T2800 fdust>=1 passes at Av0; 6000K needs Av~6)
- SC: F106-F158 >= +0.80 AND F129-F158 >= +0.35  (only T<=2800 dusty models pass both at Av0; 6000K Av10 fails F129)
Colour errors propagated; sig = min over required colours of (colour-threshold)/err.

## 4. Frozen controls + positive control + claim rule
Controls per subfield (parent rows):
(a) shifted boxes: every threshold shifted by -0.30/-0.15/+0.15/+0.30 (note sign direction for red boxes);
(b) BLUE MIRROR: reflect primary colour about parent median: count parent with c_primary <= 2*median - threshold (SC: primary F106-F158 only; secondary cut mirrored separately reported as primary-only mirror);
(c) shuffle x20 seed 20261213 within integer m_ref bins (SC: both colours permuted independently; single-colour shuffle is permutation-invariant = vacuous, recorded as Amendment-style note if used);
(d) locus percentiles p50/p95/p99/p99.9 of parent primary colour (diagnostic);
(e) per-subfield reporting throughout (no pooled claim).
Positive controls (headline): known LPV/Mira/AGB staged loose->parent->box per subfield:
 (i) SIMBAD box query (01_simbad.py, control object must return): ra 264.5-269.4, dec -31.3..-27.0, otypes Mi*/SR*/C* (+LPV if code exists);
 (ii) on-disk muse_bulgecross tables (read-only): OGLE-OCVS cls lpv/o3lpv, VSX cls M/SR/SRS/SRA/SRB, VIVACE cls LPV.
 Recovery denominators reported at each stage incl. bright-tier fraction (sec.2).
Claim rule (frozen): NEW extreme-AGB candidate only if its subfield real >= mean(-0.15/+0.15 shifted controls)+3sigma Poisson AND real/mean>=1.5 AND pixel pass all filters (sec.5) AND no SIMBAD/OGLE/VSX/VIVACE match <2arcsec AND latent pass. Otherwise scoped limits/no-go draft. Unmatched pixel-passers never promoted on colours alone.

## 5. Frozen pixel verification + latent (04_pixel.py)
Cap 48 deduped passers (round-robin subfields by sig desc; fewer=all).
L2 cal ranged cutouts (calcut pattern) in all subfield filters: PASS = peak S/N>=5 within central 7x7, peak within 3px of centre, in EVERY filter, AND no saturated pixel (>=60000 ADU in central 7x7; threshold recorded) in ref filter. Saturation proxy threshold stated in output header.
Latent check (two parts, both reported): (a) catalogue-level: brightest source within 6px in preceding on-disk exposure on same detector (any filter, by time); PASS(a) if 1.2e-4*flux_back1 (+0.19x back2 where available, catalogue part uses back1 only) <20% of passer ref psf_flux. (b) pixel-level predecessor: L2 cutout at same detector pixel in preceding exposure (ref filter exposure sequence from timeline; fetched where predecessor exp identified) — central 7x7 peak recorded; PASS(b) if predecessor peak S/N<5 or <20% of passer peak above background. latent_pass = PASS(a) AND PASS(b) where (b) fetched, else PASS(a) with (b)=not fetched stated.
Full predecessor timeline beyond back1 recorded as not checked.

## 6. Disposition, draft, staging (frozen)
Per deduped passer: nearest SIMBAD box object <2as (known Mira/SR/C*, other), nearest on-disk OGLE/VSX/VIVACE LPV <2as, pixel/latent verdicts (cap subset), Skydex match.py --csv on pixel subset (10as), +60as Dec-shifted SIMBAD control. Draft in skydex/muse_bulgeagb/, limits entry unless sec.4 claim rule passes for a named candidate.
House credit EXACTLY: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".
Draft must have claim:, reproduce: files list naming every staged file, images.figure if viewer figure. Stage limits <=95 files/<4MB/<=500KB per file/<=150KB per image; staging script fails if exceeded; planted-bad-file test; offline validator exit 0. View all figures (pixel statistics + on-kurn render check; coordinator views panels).
Disclosure: step-zero inventory/model colours seen before freeze. No very-red box survivor counted/listed before this freeze.

## Amendment A1 (2026-12-13, after first 03_select run; thresholds/parent/boxes UNCHANGED)
First 03_select run (killed by agent before any survivor listing beyond aggregate counts) showed box_rows SC 82,876 / SA 3,038,787 / SB 4,934,266 (total 8,311,929 rows) and parent medians SC F106-F158=+3.31, SA F062-F184=+4.80, SB F087-F213=+1.38, i.e. the frozen boxes contain ~88-99% of every parent. Full <1arcsec dedupe of 8.3M rows is not a meaningful deliverable and the frozen pixel cap is 48, so: dedupe/disposition sample = top 20000 box rows by colour significance per subfield, then <1arcsec greedy dedupe (1arcsec spatial hash). Pixel selection (cap 48 round-robin by sig) proceeds from that deduped sample. All counts in the entry distinguish box_rows (full) from the deduped disposition sample. No threshold was changed after seeing counts; the claim rule (sec.4) is evaluated on full box_rows vs full-parent controls as frozen.
Also: known-LPV staging trees are cached per subfield (implementation only).

## Amendment A2 (2026-12-13, after pixel run; no threshold changed)
Pixel part (b) predecessor is, for the co-pointed filter sequences (SC trio and the SA/SB pairs on the same detector/pointing minutes apart), usually the same source in the previous filter exposure: e.g. SC latentB peak_snr values equal the f129 pixel SNRs of the same passer. Part (b) therefore cannot separate persistence from the source itself in those sequences and is retained as a recorded diagnostic only; part (a) (1.2e-4 x brightest catalogue predecessor within 6px <20% of passer flux, all filters) is the persistence estimate. Measured: latent A pass 48/48, latent B pass 29/48, combined frozen latent_pass 29/48. Entry reports all three numbers with this interpretation. Pixel pass by subfield SC 12/16, SA 7/16, SB 1/16.
