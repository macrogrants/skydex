# muse_lmc213excess frozen rules - Extreme F158-F213 sources in the LMC (1006 colours)

Frozen 2026-12-13, BEFORE any extreme F158-F213 box was counted on field
sources (03_census.py). Calibration seen before freezing: step-zero audit
(00_stepzero.py: inventory, saturation by magnitude, TierP-locus extreme
quantiles, Planck photosphere plus reddening plus dusty model colours),
fresh SIMBAD cones (01_simbad.py, must-return controls NGC 6543 PN and
BAT99 109 WR* passed), and parent calibration aggregates (02_parent.py:
locus percentiles by tier, SIMBAD matched quantiles per otype, ext OGLE/VMC
matched quantiles; no colour box applied). No threshold changes after
counting; any later change must be appended dated with reason.

## Novelty and dedup (checked on disk before counting)
- muse_lmcpn (PN census): box requires very blue optical colours
  (F062-F158<=-0.90, F106-F158<=-0.40) plus moderate IR excess
  (F158-F213>=-0.45). Disjoint from this extreme-red box.
- muse_lmcwr (WR census): blue cuts F062-F158<=-0.50 etc plus wind IR
  thresholds F158-F213>=-0.40. Disjoint by colour.
- muse_lmcyso (YSO census): primary red screen F158-F213>=+0.10 and
  F158-F184>=+0.05, strong tier +0.30/+0.15, plus a 1018 variability
  requirement for promotion. This task is the extreme tail beyond the
  YSO strong tier, with no variability requirement and no class claim;
  the headline is an unknown-objects table, not a YSO list.
- muse_lmcrgb (RGB/AGB CMD census, F106-F158>=0.15) and muse_lmcmira
  (bright red trend, mean F146<=18.5) overlap in red sources but neither
  applies an extreme F158-F213 gate, pixel-vets an extreme sample, or
  dispositions it against OGLE/VMC/SIMBAD as unknowns. Overlap in the
  underlying red population is stated, not hidden.
- Skydex index: no extreme F158-F213 census for programs 1006/1018.
  Verdict: DISTINCT, proceed. If a duplicate is found later, stop and
  hand off.

## Data and tiers (frozen)
Program 1018 is F146-only (865 exposures, 2026-11-17 and 2026-11-29/30),
so it gives no colour; colours come from program 1006 pointing visit
01001001 idx 047 (2026-11-09) through muse_lmcrgb matched_all.parquet
(lmcmira epochs_all positional join to lmcvar colors.parquet on det,sid;
sid is the date-B row index). Colour errors: sigma_mag = 1.0857/SNR per
band, propagated in quadrature.
- common_valid: finite mean1018 and n1>=150 and n2>=450 (745251 rows).
- TierS (saturated-inclusive diagnostic): common_valid + finite
  F106/F129/F158/F184/F213 + SNR>=10 in those five + sharpness 0.35-1.10.
  No magnitude or saturation cut. Counts and catalogue-match aggregates
  only; NO per-star claim, naming, or pixel promotion from TierS.
- TierP (primary, the only claimable tier): TierS + sat1<=0.2 and
  sat2<=0.2 in both 1018 epochs + 18.0<=F158<=23.0.
Saturation measured in step-zero: both-unsaturated fraction is 0.000 at
every F158 bin below 17.5 (that is, 1018 saturates below F158 17.5; the
brief wording "1018 saturates <17.5" is this measured regime), 0.035 at
17.5-18.0, 0.929 at 18.0-18.5, at least 0.99 at 18.5-20.0, falling to
0.905 at 22.5-23.0. Bright extreme-red objects (known Mira/SIMBAD Mi*
matched median F158 14.16, parentS 0 of 40) therefore sit in the
saturated regime; TierP starts at F158 18.0 by saturation, not by choice.

## Frozen extreme box X (all required)
  F158-F213 >= +0.60 and at least 3 sigma above threshold
  F158-F184 >= +0.30 and at least 3 sigma above threshold
  nearest parent neighbour nn >= 1.2 arcsec
  parent TierP (or TierS for diagnostic counts)
No optical colour cut is imposed: extreme-red optical colours are
allowed, because dusty and reddened models span F106-F158 from about
-0.35 to +1.0 at these IR colours. Basis frozen here: TierP locus
median F158-F213 = -0.497, q99 = -0.218, q99.9 = +0.394, q99.99 = +0.625;
median F158-F184 = -0.218, q99.9 = +0.282. The +0.60/+0.30 corner sits
at the locus 99.99th percentile level. Model grid (42 reddened
photospheres T2500-8000 Av0-8; 180 dusty models): photospheres passing
the joint colour corner 0/42 at +0.60/+0.30 (1/42 at +0.50/+0.25, the
T2500 Av8 case); dusty models 70/180 at +0.60/+0.30. SIMBAD matched
aggregates: Mi* median F158-F213 = +0.81 (but 0 in parentS, saturated),
C* median +0.14, Y*O median +0.14.
Stated degeneracy (required): dust-enshrouded AGB/Mira/carbon stars,
reddened cool photospheres at extreme Av, YSO disk excess, compact red
background galaxies, and crowded-field catalogue mismatches/blends can
all produce F158-F213 >= +0.60. Colours alone never prove a class.
No class claim of any kind is made for any source in this entry.

## Controls (frozen, identical code path)
1. Shifted boxes: both IR thresholds shifted by -0.30, -0.15, +0.15,
   +0.30 mag, TierP, all other cuts unchanged.
2. Shuffle x20 (seed 20261213): permute (F184,F213) jointly within
   detector x 1-mag F158 bins in TierP; recompute colours; box X with
   original colour errors and nn. Report mean and sd.
3. Locus fraction: TierP count beyond both IR thresholds without the
   significance and nn cuts, per tier.
4. Blue mirror: F158-F213 <= -0.90 and F158-F184 <= -0.50, TierP, with
   the same significance form mirrored (at least 3 sigma beyond).
5. Model pass fractions: colour-only joint corner pass fraction for
   photospheres and dusty models, and by dust213 for dusty models.
6. Recovery/contaminant pass rates: SIMBAD cone060all otypes
   (C*, cC*, Mi*, LP*, Y*O, Y*?, PN, Em*, Be*, HII) and ext groups
   (OGLE3 Mira, OGLE3 SRV, OGLE3 OSARG AGB, OGLE3 OSARG RGB, Gaia LPV,
   VMC all, VSX all, OGLE4 RRLYR negative control) matched within
   1 arcsec to parentS rows, through box X in TierP and TierS.

## Pixel verification (frozen)
Cap 60: all TierP box-X passers if at most 60, else top 60 by minimum
IR significance (min of the two IR significances), stated truncation.
L2 cutouts (1006 pointing 01001001/047) in F158 and F213 via the lmcpn/
lmcyso calcut method. Primary pixel PASS requires all of:
 (i) peak SNR>=5 in central 7x7 px, peak offset<=3 px, nearest catalogue
     source separation<1 arcsec in both F158 and F213;
 (ii) aperture colour (3 px radius, 10-15 px annulus background)
     F158-F213 >= 0.0 and within 0.40 mag of the catalogue colour;
 (iii) catalogue nearest neighbour >=1.0 arcsec;
 (iv) latent2 bright-star test: in the preceding filter exposure on the
     same detector (by exposure time in the pointing), the aperture
     magnitude at the same pixel is >17.5 in both F158 and F213
     predecessor exposures, per the AGENTS_COMMON latent section.
The frozen-form predecessor-peak latent column is also recorded for
transparency; it is diagnostic only (a real source in a same-pointing
predecessor filter fails it by construction, as in muse_lmcyso A1).
Full two-exposure predecessor test: not checked unless run and stated.

## Disposition and headline unknowns (frozen)
Every TierP box-X passer is dispositioned:
 known_catalogued: SIMBAD cone060all match <2 arcsec (any otype), or
   ext_all match <2 arcsec (OGLE/VMC/VSX/Gaia/EROS/MACHO/SIMBAD subsets
   on disk), with ids and types recorded;
 artefact_pixel_fail: in pixel sample and primary pixel PASS false;
 unknown_pixel_pass: in pixel sample, primary pixel PASS true, and no
   known_catalogued match (HEADLINE UNKNOWN-OBJECTS TABLE);
 colour_only_below_pixel_cap: TierP passer beyond the cap;
 no_pixel_coverage: pixel sample member with no usable L2 cutout.
Checks: SIMBAD cone060all <2 arcsec plus +60 arcsec Dec-shifted control
cones; cone2deg_red <2 arcsec as a secondary wide-cone check; ext_all
on disk; Skydex index match.py on unknown_pixel_pass sources.
TierS box-X passers: counted, with SIMBAD/ext <2 arcsec match counts in
aggregate only, labelled diagnostic, never promoted or pixel-checked.
An unknown_pixel_pass source is reported as an unknown object with
extreme F158-F213 colours. No class (dust/AGB/YSO/PN/galaxy) is claimed.

## Draft, credit, staging (frozen)
House credit exactly: discoverer "@pmcao, Anna Cao, Alex Cao";
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)";
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out
by Muse Ember 1.1 (AI agent) on the public products".
Entry must have claim: and reproduce: with files list naming every
staged code file; images.figure set if viewer is figure. Staging
limits: at most 95 files, under 4 MB total, at most 500 KB per file,
at most 150 KB per image; short_description at most 120 chars; staging
script fails on either limit and on leftover local paths (if-grep
form), with planted-bad-file proof in a scratch dry run; offline
validator exit recorded. Every figure viewed before finishing.

## Amendments and pre-freeze debug record
- Pre-freeze (before any box count): 01_simbad.py cone lines lost their
  single quotes around ICRS and otype literals during file creation
  (shell quoting), producing TAP 400 errors; rewritten with escaped
  quotes and rerun; controls NGC 6543 and BAT99 109 pass. 02_parent.py
  dropped the m_f146 column (absent in matched_all.parquet). No colour
  threshold was affected; step-zero aggregates were recomputed by the
  reruns and match the first run where valid.
- Harvard TAP returned intermittent 400 errors for identical queries
  on 2026-12-13 (unresolved ICRS / invalid identifier); a 4-attempt
  retry was added to 01_simbad.py before freezing. Final cone queries
  returned status 200 on attempt 1.
- No amendment after freeze yet.

## Post-freeze debug amendment 2026-12-13 (pixel stage; criteria unchanged)
Seen before this amendment: first pixel run assumed the 1018 detector
number (matched_all det) equals the 1006 pointing detector. Two of four
passers then had nearest catalogue separations of 67 and 106 arcsec in
the assumed detector, exposing the wrong-detector assumption (the same
fault and fix recorded by muse_lmcwr). No verdict from that run is used.
Fix: the covering 1006 detector is determined by sky position from the
read-only muse_lmcbe sample (nearest row within 2 arcsec); passers with
no sample row within 2 arcsec are recorded as no 1006/047 coverage.
Peak, aperture, neighbour and latent criteria are unchanged.
