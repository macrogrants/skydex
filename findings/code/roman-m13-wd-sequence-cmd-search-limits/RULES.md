# muse_m13wd RULES — frozen 2026-12-13 03:26 UTC (BEFORE any WD-box survivor count)
# Step-zero audit completed before this freeze; see sec.1. Amendments must be dated.

Search: M13 (NGC 6205) white-dwarf CMD-sequence candidates in Roman program 1055,
selected by position in a Roman colour-magnitude diagram (WD locus box), in the
cluster zone versus an offset field zone in the same catalogues. Folders ONLY:
code/muse_m13wd/, work/muse_m13wd/, skydex/muse_m13wd/. No git/PRs/submissions.
Cap (task brief): 1 computing worker, nice -n 19 ionice -c3, thread vars=1 in
shell and script tops before numpy, gate: start a worker only while 1-min load
<27, nothing at >=32. Credit in any draft: house credit (discoverer three names;
found_by/measured_by Muse Ember 1.1 wording per AGENTS_COMMON/progress-muse).

## Novelty check (done BEFORE freeze, 2026-12-13)
- PR607 roman-m13-periodic-variable-candidates (README:109): variability search
  on the F146 time series (periodic variables near M13). PR652 (README:167) is
  its tier-B latent-image follow-up; PR653 its minor-planet follow-up. PR903
  (muse_eclipse, progress-muse:736): BLS eclipsing-binary census on M13+bulge
  light curves; HANDOFF boundary states M13 sine catalogue PR607 is distinct
  territory. None of these is a WD CMD-sequence (locus-position) search.
- muse_wdseq (PR856): blue-WD CMD box in 1062/1084/1049 deep fields only; 1055
  not searched. muse_wdcool (PR980): cool/red WD box in 1062/1084 only.
  muse_wdvar/wdpuls: variability of pm/deepvar WD candidates, not a 1055 locus
  search. muse_wdforced/wdbulge: other fields/samples (bulge forced photometry).
- The on-disk M13 coadd CMD (work/m13/results/cmd.png, F062-F158 vs F146 for
  searched stars within 8 arcmin) was a diagnostic for the periodic search,
  not a WD-sequence candidate search: no WD box was frozen, no WD candidates
  were listed, no cluster-vs-field WD excess was tested.
Conclusion: no duplicate M13 WD CMD-sequence search exists. If one is found,
STOP and report. This search proceeds.

## 1. Step-zero audit (aggregates only, before freeze)
Audit scripts (no box counts computed): code/muse_m13wd/01_audit.py ->
work/muse_m13wd/results/audit.out; 01b_audit2.py -> audit2.out.

Exposure/inventory audit (data/index/exposures_1055.csv, 1600 exposures, all
66.41188 s, all OK): F146 1468 (728 on 2026-10-02; 562 on 2026-11-04 + 178 on
2026-11-05), F213 28, F087 28 (16+12), F158 28 (16 on 10-02 + 12 on 11-04; no
F158 sky-cell coadd for visit 2 in the on-disk colour set below), F062/F106/
F129/F184 12 each (2026-11-04).
On-disk colour catalogues (read-only reuse): work/m13/colors/*.parquet, the
per-visit sky-cell coadd (L4) catalogues built by code/m13/02b_coadd_colors.py:
visit 1 (2026-10-02) F213 397210, F087 504029, F146 570892, F158 510643 rows;
visit 2 (2026-11-04/05) F213 360582, F062 378967, F106 419876, F129 424682,
F184 408483, F146 485268, F087 409737 rows. Columns include ra/dec, psf_flux/
err, is_extended (bool), nn_distance. AB mag = 31.4 - 2.5log10(psf_flux_nJy)
(same convention as code/m13/05_startable.py).
Audit-1 lesson (recorded): joining the colour catalogues at 1.0 arcsec in the
crowded M13 field produces nonsensical faint colours (neighbours within 1");
the is_extended==False subset there is also a tiny biased subset in visit 2
(87-90% of visit-2 rows are is_extended=True). Therefore the parent for this
search is the on-disk startable table (below), whose colours were matched at
0.12 arcsec to the F146 light-curve reference stars by the M13 team
(code/m13/05_startable.py), and whose locus is sane (audit2). Audit-1 numbers
are retained in audit.out as the crowding systematics evidence, not used for
selection.

Parent (read-only): work/m13/results/startable.parquet (560789 rows: date0
205643 qual + 100137 not qual; date1 183539 qual + 71470 not qual). One row per
light-curve reference star per date, with lag F146 mag, detector/sid (date1),
Gaia DR3 match (0.3 arcsec, PM-propagated to 2026.80 upstream), PM membership,
multi-band coadd magnitudes m_f062/f087/f106/f129/f146/f158/f184/f213 and
visit-1 magnitudes m_f087_d0/f146_d0/f213_d0, each with errors e_*, plus
nn, is_ext, sat_frac, r_arcmin from M13 centre (250.4218, +36.4599).
Audit-2 locus aggregates (date1 qual, finite m_f062/m_f158/m_f213, errors
<0.15 mag in those three: 144381 stars), median [q05,q95] by F146 mag bin:
 18-20: F062-F213 -0.40[-0.59,-0.01], F106-F213 -0.50[-0.61,-0.25]
 20-21: +0.07[-0.30,+0.53], -0.27[-0.44,0.00]
 21-22: +0.73[+0.30,+1.21], +0.02[-0.17,+0.27]
 22-23: +1.22[+0.88,+1.61], +0.14[-0.01,+0.40]
 23-24: +1.48[+1.11,+1.83], +0.19[-0.06,+0.47]
 24-25: +1.48[+1.16,+1.89], +0.07[-0.23,+0.61]
 i.e. the main-sequence locus at the cluster-WD magnitudes is at
 F062-F213 ~ +1.2..+1.5 (q05 >= +0.88), more than 1 mag redward of any WD.
Radial dependence in audit aggregates: the clean sample is strongly
crowding-limited in the core (r<2 arcmin: 12716 clean, none at m146 23-25;
r2-5: 64626 clean; r5-8: 41122; r8-15: 25013; r15-45: 904). The r15-45 zone
is coverage-poor in the date1 light-curve footprint, so field comparisons
must be scaled by clean counts, not by geometric area alone (sec.4).

Cluster parameters stated (literature, frozen wording): M13 centre
250.4218,+36.4599 (Harris 1996, 2010 ed., as used on disk); distance modulus
(m-M) ~14.3 (7.1-7.4 kpc; the on-disk startable PM work adopts parallax
0.135 mas = 7.4 kpc, code/m13/05_startable.py PLX_M13); E(B-V)=0.02 (Harris),
so reddening colour shifts are <~0.03 mag in F062-F213 and are absorbed in
the box margins below. No per-star distance is claimed for any passer:
cluster membership is argued only from (a) CMD position at the cluster
distance modulus, (b) cluster-vs-field excess, and (c) Gaia PM membership
where available (startable pm_member). A hot WD (10000-12000 K) at this
distance modulus has apparent F146 roughly 23.5-25; a 6000 K WD roughly
27-28 (unreachable in the colour coadds). The searched tiers below cover
the hot end only; this blindness is stated in every output.

Theory colours (audit-1 blackbody, monochromatic AB, m_a-m_213):
 12000K: F062 -1.79, F106 -1.16; 10000K: -1.57,-1.08; 8000K: -1.24,-0.96;
 6000K: -0.64,-0.73; 5000K: -0.13,-0.54; 4000K: +0.66,-0.24.
Rayleigh-Jeans limit F062-F213 ~ -2.68.

## 2. Frozen clean sample and WD locus box
Parent rows: startable date==1 AND qual==True.
Clean (all required): finite m_f062, m_f106, m_f146(=lc mag), m_f213;
errors e_f062<0.15, e_f106<0.15, e_f213<0.15 (mag err; ~S/N>7);
is_ext==False in the lc reference (startable is_ext); sat_frac==0.
NO image_flags cut (OTHER_BAD_PIXEL lesson; flag fractions measured in
selection output). nn (arcsec, startable) recorded for every passer;
nn<1.0 arcsec flags blend risk (claim rule), not a pre-cut.

CMD box (frozen from audit locus aggregates + theory above, NOT from any
box survivor list):
 C1 = m_f062 - m_f213 in [-2.20, -0.35]
 C2 = m_f106 - m_f213 in [-1.60, -0.35]
Magnitude tiers on lc F146 mag:
 A (hot cluster WD): 23.0-24.5
 B (fainter cluster WD): 24.5-26.0
 C (field-WD / blue-HB control tier, counts + positive controls only,
    NO cluster candidate claimed): 18.0-23.0
 m146<18 and m146>=26.0: counted in cutflow only.
Rationale recorded: C1 upper edge -0.35 is >1.2 mag blueward of the faint
locus q05 (+0.88..+1.16) and includes a 6000 K WD (-0.64) with margin;
C2 similarly blueward of locus (q05 -0.23..-0.06 at 23-25, median +0.07..+0.19);
lower edges exclude unphysical colours below the RJ limit with margin.

Zones (r_arcmin from cluster centre, startable column):
 Cluster zone: r <= 8 (primary candidate zone)
 Intermediate: 8 < r < 15 (reported, no claim)
 Field zone (offset field, same cuts): r >= 15 (field comparison)
 Also reported in radial bins 0-2,2-5,5-8,8-15,>=15 per tier (crowding
 systematics: completeness falls toward the core at faint mags, audit sec.1).

## 3. Positive controls (frozen)
PC1 SIMBAD WD list on disk: work/m13/ext/simbad_field_0p75deg.csv (previous
M13 team SIMBAD field query, 0.75 deg cone): otype WD* n=10, WD? n=21.
Audit-2 matched 5/31 to a date1 startable star within 0.5 arcsec (3 within
0.12 arcsec); their colours are mixed (one very blue hot WD:
F062-F213 -1.82; others redder / possible mismatches in the crowd).
Recovery = fraction of PC1 objects (a) matched to a clean date1 star within
0.5 arcsec and (b) inside the frozen box, reported per otype and zone.
If a SIMBAD WD has no clean match it counts against recovery, stated.
(The PSR J1641+3627F companion WD* at r=0.95 arcmin matched in audit-1 at
1.0 arcsec to a 19.75 mag F146-catalogue source has no date1 startable match
within 0.5 arcsec in audit-2; it is reported explicitly, not silently dropped:
0.5-arcsec matching in the core is a stated PC1 limitation.)
PC2 Gaia strict-WD subset: startable date1 stars with gaia_parallax/
parallax_error > 5, gaia_phot_g_mean_mag < 21, gaia_bp_rp < 1.0, and
M_G = G + 5log10(parallax_mas/1000) + 5 > 9.5. Recovery in box per tier.
PC2 objects are foreground field WDs; their tiers are expected mostly in C.
Recovery is reported, never tuned on.

## 4. Controls (frozen; reported with every count)
1. Shifted boxes: C1 shifted by +0.7, -0.7, +1.4 mag (same width/tiers/zones,
   C2 unchanged), and C1 shifted +0.7 with C2 shifted +0.7 (joint shift).
2. Scrambled colours: independent permutation of C1 within zone x tier
   (seed 20261213, 20 permutations; C2/magnitude stay with source).
3. Field comparison: field-zone (r>=15) box rate per clean star per tier,
   scaled to cluster-zone clean counts per tier = field-expected count.
   Poisson significance of real vs field-expected reported per tier.
4. Extended gauge: box counts (same colour/mag/error cuts, is_ext allowed)
   among is_ext==True date1 qual stars per zone x tier (galaxy/blend context).
5. Stellar-locus contamination: box fraction of clean per zone x tier;
   Gaia MS-refutation rate among matched passers (sec.5).

## 5. Gaia subset check (frozen; uses startable gaia_* columns)
Support: PC2 strict criteria (parallax S/N>3 accepted for passers, stated).
Refute: matched Gaia source with parallax S/N>3 and (M_G < 6 and BP-RP<0.8)
or (BP-RP>1.2 and M_G<8). No Gaia match = inconclusive, never support.
PM membership (pm_member==member) recorded for every passer.

## 6. Pixel verification and latent test (frozen)
Trigger: (a) every claim-eligible passer under sec.7, brightest (smallest
m146) first, cap 36 total across tiers; (b) PC1/PC2 box passers (positive
controls) up to the same cap, labelled as controls, not candidates.
If the eligible set exceeds the cap, the unvetted remainder is listed and
never claimed. Method: date1 detector/sid from startable; star pixel from
work/m13/lc/wfiNN_d1_ref.parquet; L2 cal ranged read (calcut pattern copied
read-only from code/m13/calcut.py) for one date1 F146 exposure on that
detector; re-derive the exposure list from work/m13/lc/wfiNN_d1_exposures.csv.
Pass iff ALL: single peak within 1.0 arcsec of catalogue position; centroid
offset <0.3 arcsec; no second peak within 1.0 arcsec with >30% of the
aperture flux; growth ratio aper(r=6px)/aper(r=2px) consistent with bright
isolated stars in the same exposure/detector (same-exposure comparison set,
>=5 stars, recorded); peak not saturated/bleed.
Latent-predecessor test: for the pixel exposure, same detector/pixel in the
1-2 preceding exposures on that detector (date1 staring series: preceding
exposures in the lc exposure list): brightest catalogued source within 6 px
in the preceding lc ref/catalogue, estimated latent = 1.2e-4 x flux_back1
(+0.19x again for back2). PASS if estimated latent <20% of the source
single-exposure aperture flux. Crowding caveat stated: in the M13 core the
predecessor test and growth test are neighbour-dominated; failures are
reported per passer, and pixel pass rate is reported versus radial zone.
Second-epoch colour check (catalogue level, frozen): visit-1 colours from
startable (m_f087_d0 - m_f213_d0) where finite must be < -0.10 for a claim
(theory <= -0.52 at 5000 K); if visit-1 colours are missing the passer is
downgraded to unresolved, recorded per passer.

## 7. Claim rule (frozen) and draft rule
A source is a CLAIMED M13 WD candidate only if ALL hold:
1. Clean, in frozen box, tier A or B, cluster zone (r<=8).
2. Tier excess (per tier, cluster zone): real count exceeds BOTH
   (a) mean of +0.7/-0.7 shifted controls by >=3 sigma (Poisson,
   sigma=sqrt(real+mean_control)) AND ratio >=1.5, and
   (b) field-expected count (sec.4.3) by >=3 sigma AND ratio >=1.5.
   If a tier fails, NO Roman-only candidate is claimed from that tier;
   PC1/PC2 passers there are reported as known-consistent recovery only.
3. Scramble check: real count exceeds the 20-permutation scramble mean
   (principal control if the box were on the locus; recorded either way).
4. Pixel pass (sec.6) including latent; visit-1 colour check passed or
   recorded missing->unresolved (not claimed).
5. Gaia does not refute (sec.5); Skydex index cone (match.py, 2 arcsec)
   shows no existing entry; SIMBAD disposition per passer (sec.8).
6. nn >= 1.0 arcsec; is_ext False (already clean).
Otherwise: scoped limits/candidates draft (box vs shifted/field/scramble
counts per zone x tier, PC recovery, pixel subsample, completeness model
sec.9, explicit hot-WD-only sensitivity at DM penalty stated).
Draft staging: <=95 files, <4 MB total, <=500 KB/ file, <=150 KB/image,
short_description <=120 chars; staging script must FAIL if exceeded;
planted-bad-file proof (if-grep form) in scratch; offline validator exit
recorded. House credit. No publishing by this agent.

## 8. SIMBAD / Skydex disposition (frozen)
- Skydex: code/skydex/match.py cones (2 arcsec) on every tier A/B cluster-zone
  passer and every pixel-sample passer; control cone on AT 2026amvp recorded.
- SIMBAD: controlled Harvard-mirror TAP cones (canary on a known object must
  return rows) on the pixel sample; failures recorded not checked + reason.
  On-disk SIMBAD field file (PC1) disposition for every tier A/B passer:
  nearest PC1/known_simbad object within 2 arcsec flagged known.
- Known M13 variable lists on disk (candidates_final.csv bycatch) matched
  within 2 arcsec for every passer; matches flagged, never re-claimed.

## 9. Completeness / injection model (frozen, catalogue level)
Synthetic cluster WDs: for T in {6000,8000,10000,12000} K (theory colours
sec.1) x m146 grid 23.0-26.0 in 0.25 mag steps, predicted mags in
F062/F106/F213; colour-catalogue error-vs-mag relations taken from the
on-disk colour catalogues (median e_mag in mag bins, all sources) give
e_f062/e_f106/e_f213 at the predicted mags. Recovery per (T,m146) =
probability (analytic Gaussian colour scatter from those errors) that the
source passes the clean error cuts (e<0.15 in 062/106/213) AND lands in the
frozen box, times the empirical clean-match fraction at that m146 from the
real clean sample. Pixel-stage efficiency is NOT included (stated); this is
a catalogue-level sensitivity model, labelled as such. No injection is
claimed beyond this model.

## Amendments
- (none at freeze)

## Amendment A1 — 2026-12-13 03:27 UTC (after v1 counts + positive controls, before any pixel read or claim)
Reason (control failure, not passer tuning): under the frozen v1 clean sample
(is_ext==False AND sat_frac==0 AND errors<0.15), the positive controls fail
completely: PC2 strict Gaia WDs 0/50 in clean sample (26/49 with finite
colours are in the box, tier C), PC1 SIMBAD WDs 0/31 matched to a clean star
within 0.5 arcsec. Diagnosis from aggregates: startable is_ext is True for
73% of date1 qual stars (91% at mag 18-20, 98% of PC2); sat_frac>0 for 22%.
is_ext in this deep crowded F146 reference table is therefore NOT the
point-source selector it was in the wdseq highz masters (ext<0.2 weighted
mean); applying it discards the controls. The WD box edges, tiers, zones,
controls, claim rule and caps are UNCHANGED.
Amendment: the amended primary clean sample drops the is_ext and sat_frac
cuts (both still recorded per passer; saturation/blends are handled by the
nn>=1.0 claim cut and the pixel stage). Amended clean = date1 qual + finite
m_f062/m_f106/m_f213 + e_f062/e_f106/e_f213 < 0.15. All counts, controls
(shifted/scramble/field/extended-gauge), PC1/PC2 recovery and excess tests
are recomputed under A1 (02b_select.py). The v1 counts (02_select.py,
results/select.out, counts.csv v1) are reported verbatim in the draft as a
sensitivity subset. No candidate is claimed from v1 alone; A1 candidates
must still pass every sec.7 rule including pixels.

## Amendment A2 — 2026-12-13 03:28 UTC (after A1 counts, before any pixel read)
No tier passes the sec.7 excess rule under A1 (tier A cluster: real 3 vs
shifted mean 6.5, ratio 0.46; field-scaled expected >> real; tier B: 0 real,
0 shifted, 0 field), so there are no claim-eligible candidates to pixel-
verify under sec.6(a). Pixel stage is re-scoped (vetting/demonstration only,
never candidate claims) to a labelled sample within the frozen cap 36:
(a) all 3 tier-A cluster-zone passers; (b) tier-A inter/field passers as a
field-contamination demonstration (2 inter with nn>=1 arcsec + 3 brightest
field); (c) PC1 SIMBAD inbox passers (2); (d) 3 brightest PC2 Gaia inbox
tier-C cluster passers (positive-control pixels). Total 13 targets.
Method unchanged (F146 date1 L2 ranged read via calcut copied read-only from
code/m13; growth vs same-exposure bright isolated stars; centroid/second-peak;
catalogue-level latent-predecessor estimate from the lc reference catalogue
at the same detector pixel, stated as catalogue-level). No other rule changes.
