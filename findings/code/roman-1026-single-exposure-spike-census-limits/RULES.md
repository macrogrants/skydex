# muse_1026flare RULES — single-exposure spike census, program 1026 (2026-12-13)

Task (prompt): 1026 is a SINGLE 101 s exposure — audit first; flare search =
single-exposure spike census vs cosmic rays with pixel PSF-growth vetting
only (no variability claim possible, stated). If pixel vetting cannot
separate, scoped limits result. Catalogue sharp spikes under frozen gates,
L2 pixel PSF-growth vetting on a capped sample, latent N/A (single
exposure, stated), Gaia/SIMBAD dispositions for passers. Headline
UNKNOWN table only for pixel-PSF passers; cosmic-ray background quantified
via morphology controls.

Written 2026-12-13 BEFORE any 1026 sharpness/fwhm/aperture statistic for
this task was computed and before any survivor was known. Seen before
freezing: AGENTS_COMMON.md, progress.md; sibling muse_1026varnative audit
(single exposure r0102601001001001001_0001, F146, 101.19905 s,
2026-10-23T04:04:00.853-04:05:45.215 UTC, 18 detectors, target
282.25/+38.33334, 156,835 S/N>=5 rows, 64,123 point-like); sibling
muse_1026orphan/brightflux/psfspatial code and rules (read-only templates:
normal sharpness locus [0.3,1.3] used there; range-request L2 cal cutouts
via calcut/growthlib copied unedited except this note — see staging).
progress-muse.md and PLAN_BACKGROUND.md do NOT exist on this host
(glob-checked 2026-12-13, as in sibling muse_* agents).

Machine: 1 computing worker; start only while 1-min load <40, NEVER >=48
(rechecked before every launch; macOS here so sysctl loadavg and no ionice,
nice -n 19 only — recorded). Thread vars =1 in os.environ before numpy and
in shell. No git/PRs/submissions. Own folders only:
code/muse_1026flare/, work/muse_1026flare/, skydex/muse_1026flare/.
External queries read-only, generic UA, <=1 concurrent per host in cones.

House credit EXACTLY:
discoverer "@pmcao, Anna Cao, Alex Cao"
found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"

## 1. Single-exposure consequence (binding wording)
Program 1026 = one 101.19905 s F146 exposure. No baseline, no second epoch:
NO flare, variability, amplitude or rate-in-time claim is possible for any
source, and none is made. "Spike census" means only: catalogue rows whose
morphology is spike-like (outside the normal PSF sharpness locus), vetted
at pixel level for PSF-like vs cosmic-ray-like growth in that same single
exposure. A PSF-passing spike is an UNKNOWN-morphology point source in one
snapshot (dispositioned against Gaia/SIMBAD), NOT a flare. Latent
(persistence) test: NOT APPLICABLE — there is no preceding exposure in this
program (single exposure; stated, never recorded as a pass).

## 2. Catalogue census and frozen spike tier
Fetch the 18 per-exposure L4 catalogues of r0102601001001001001_0001 one at
a time, slim columns, delete raw after extraction. Census counts are
reported for: all rows; S/N>=5 (psf_flux>0, finite ra/dec); S/N>=10;
normal-locus (sharpness in [0.3,1.3]); spike-side low (sharpness<0.3) and
high (sharpness>1.3), each split by is_extended and detector; fwhm and
fluxfrac_radius_50 extreme counts as morphology-control background.
NO image_flags/OTHER_BAD_PIXEL cut anywhere (AGENTS_COMMON lesson).

- SPIKE tier (pixel-vet eligible): S/N>=10, psf_flux>0, finite position,
  18.0 <= mag <= 24.0 (mag = 31.4-2.5log10 psf_flux_nJy; bright bound
  avoids the saturated regime, recorded), sharpness <0.3 OR >1.3,
  >=20 px from detector edge (x_psf,y_psf in [20,4068]).
  is_extended is NOT cut (streak-like CRs may be extended; growth decides).
- CONTROL tier (normal PSF locus): same cuts but sharpness in [0.3,1.3],
  is_extended == False, nn_distance > 2 arcsec (isolated).
- Capped pixel sample (frozen): brightest 60 SPIKE by S/N (ties: lower
  sharpness first) + brightest 60 CONTROL by S/N. The bright cap and its
  bias are stated; no inference to faint spikes beyond the census counts.

## 3. Planted test (binding, run BEFORE real pixel verdicts are gated)
01_planted.py: synthetic 41x41 stamps through the SAME measurement code as
02_pixels.py — (a) PSF-like: Gaussian sigma 0.7-0.9 px, uniform subpixel
offsets, fluxes spanning the capped-sample range, Gaussian noise sigma =
median real-stamp background MAD (fixed constant recorded in code);
(b) CR-like: single-pixel delta, 2-pixel diagonal, 3-pixel line, same
fluxes/noise. 200 stamps each class, seed 20261213.
SEPARATION GATE: PSF pass rate >=0.80 AND CR pass rate <=0.20. If it fails,
pixel vetting cannot separate -> scoped limits result: UNKNOWN table empty
regardless of real-stamp verdicts (verdicts still reported as diagnostics).

## 4. Pixel PSF-growth vetting (L2, same exposure only)
Range-request cutouts (half=20 px) centred at (x_psf,y_psf) via copied
calcut; data converted to nJy/px (njy_per_dn). Background = median of
annulus 12<=r<18 px. Aperture sums F(r) r in {1,1.5,2,3,5,8} px about the
catalogue centroid; peakfrac = max pixel (r<=2) / F3; sigma_mom =
flux-weighted rms radius r<5 (bg-subtracted, negative clipped at 0) /sqrt2;
centroid offset = windowed-centroid distance (px); dq_sat_r3 = pixels with
DQ SATURATED bit (2) at r<=3; F3_snr = F3 / (annulus MADsigma * sqrt(Npix_r3)).
Same-stamp shifted controls: F3 measured at (+12,+12) px offset inside the
same stamp (must be ~0 for a real centred source; used as sanity control).

Frozen verdicts (all from F3>0, F5>0):
- PASS_PSF: F1.5/F5 <= 0.85 AND F3/F5 <= 0.97 AND peakfrac <= 0.75 AND
  sigma_mom >= 0.50 px AND centroid_off <= 1.5 px AND dq_sat_r3 == 0 AND
  F3_snr >= 8. (Airy-core PSF at 0.11 arcsec/px: most flux inside 1.5 px
  is <~0.75 of the 5 px sum; a 1-2 px CR concentrates >=0.9 there.)
- FAIL_CR: peakfrac >= 0.80 OR F1.5/F5 >= 0.92 OR sigma_mom <= 0.40 px.
- FAIL_OTHER: saturated, off-centre, or F3_snr < 8 without CR signature.
- AMBIG: fitted neither (in the gaps between the above).
Headline eligibility additionally requires the Sec.3 planted gate PASS and
control-tier PASS_PSF rate >= 0.50 (otherwise the gate does not recognise
real PSF stamps -> scoped limits, UNKNOWN empty). SPIKE passers failing
Gaia/SIMBAD identity are UNKNOWN rows; matched passers are KNOWN rows in
the disposition table, not UNKNOWN. Controls never enter UNKNOWN.

Morphology-control background (quantified): census counts by tier x det x
mag bin; pixel PASS/FAIL_CR/AMBIG rates in SPIKE vs CONTROL; shifted-
position F3 distribution; planted pass rates. Real-vs-control counts at
every cut are reported side by side.

## 5. Gaia / SIMBAD dispositions (passers only)
For pixel PASS_PSF spike-tier sources only: Gaia DR3 and DR4 TAP cones
(canary first, must return rows at field centre), 5 arcsec query radius,
identity radius 2 arcsec after PM propagation of Gaia positions to the
Roman epoch (MJD 61336.17006) when pmra/pmdec present; SIMBAD TAP cone
30 arcsec, identity <2 arcsec (Harvard mirror, canary must pass).
Query failures = NOT CHECKED with reason, never a pass. Skydex index:
match.py --program 1026 recorded. No TNS/MPC/GCN, no submissions.

## 6. Deliverables
Figure(s) viewed (census locus + growth curves + stamp montage of passers
and representative fails/controls); draft entry with claim:/reproduce:/
images complete, UNKNOWN table (pixel-PSF passers only, possibly empty),
staging limits stated (<=95 files, <4 MB, <=500 KB/file, <=150 KB/image,
short_description <=120); staging script with if-grep-then-exit-1 leftover
test proven by a planted bad file in a scratch dry run; offline validator
(scripts/check_finding.py --offline in scratch checkout) exit 0; HANDOFF.md.

## Amendments
- A1 (2026-12-13, after the planted control only; NO real L2 pixel had been
  measured when made): the first planted run failed the separation gate
  (PSF pass 0.12, CR pass 0.02) because two frozen definitions were flawed:
  (i) F3/F5 <= 0.97 rejects any compact PSF (enclosed flux at 3 px already
  ~1.0 of the 5 px sum for Gaussian/Moffat cores, so the ratio does not
  discriminate CRs, whose F3/F5 is also ~1); (ii) sigma_mom with negatives
  clipped is inflated by positive noise pixels across r<5 for CR stamps
  (median CR sigma_mom 0.94 px). Amended definitions, applied identically
  to planted and real stamps: sigma_mom from the UNclipped
  background-subtracted second moment (zero-mean noise cancels in
  expectation); PASS_PSF drops the F3/F5 cut and uses F1.5/F5 <= 0.88,
  peakfrac <= 0.75, sigma_mom >= 0.45 px (other cuts unchanged);
  FAIL_CR uses peakfrac >= 0.80 OR F1.5/F5 >= 0.93 OR sigma_mom <= 0.35 px.
  Planted PSF model changed from Gaussian to Moffat beta=2.5, FWHM 1.7 px
  (a winged core like the real F146 PSF), and planted fluxes restricted to
  5e4-3e5 nJy (the capped sample's actual bright range, mag ~18.2-19.7) so
  the test exercises the S/N regime it will judge. The binding gate
  (PSF pass >=0.80, CR pass <=0.20) is unchanged.
- A2 (2026-12-13, after automatic pixel metrics were seen, BEFORE any
  Gaia/SIMBAD disposition or headline selection): visual second check.
  The automatic gate has no diffuse-source upper bound, so extended
  galaxies, close blends centred between two cores, and stamps whose
  catalogue position falls on a saturated neighbour can pass it. Every
  automatic SPIKE PASS_PSF stamp was therefore viewed in montages
  (03b_montage.py) and graded PASS only if a centred compact core is
  visible; blends, extended/diffuse hosts and offset saturated cores are
  visual FAILs with reasons in 03c_visual.py. Automatic verdicts are
  retained unchanged in pixel_verdicts.csv; headline eligibility now
  requires automatic PASS_PSF AND visual PASS. This is disclosed here
  and in the entry as a post-automatic-metric amendment, not presented
  as part of the original frozen gate.
