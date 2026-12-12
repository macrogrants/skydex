import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, shutil, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
ID = "roman-commissioning-prism-test-grism-candidates"
SRC = "skydex/muse_prism/" + ID
os.makedirs(SRC + "/attach", exist_ok=True)
C = pd.read_csv("work/muse_prism/confirmation18.csv")
N8 = pd.read_csv("work/muse_prism/search_passers_vetted.csv")
new8 = N8[(N8.knot_offset_px.abs() <= 6) & (N8["loc"] >= 0.5) & (N8.cid != "prism_052727")].copy()
known_x = "prism_021570"
new7 = new8[new8.cid != known_x].copy()
def jname(ra, dec):
    from math import floor
    def fmt(v, sign):
        a = abs(v); h = int(a); m = int((a - h) * 60); s = ((a - h) * 60 - m) * 60
        return h, m, s
    rh, rm, rs = fmt(ra / 15, 1); dh, dm, ds = fmt(dec, 1)
    return "Roman J%02d%02d%04.1f%+03d%02d%04.1f" % (rh, rm, (rs * 10) // 1 / 10 if False else int(round(rs * 10)), -dh if dec < 0 else dh, dm, int(round(ds * 10)))
def sex(r):
    r = r % (3600 * 24); return int(r // 3600), int((r % 3600) // 60), r % 60
def j2000(ra, dec):
    h, m, s = sex(ra / 15 * 3600); dd = int(abs(dec)); dm = int((abs(dec) - dd) * 60); ds = (abs(dec) - dd) * 60 - dm
    return "Roman J%02d%02d%02d.%01d%+03d%02d%02d.%01d" % (h, m, int(s), int(round((s - int(s)) * 10)), -dd if dec < 0 else dd, dm, int(ds), int(round((ds - int(ds)) * 10)))
# --- figures (webp, <=150 KB each) ---
def to_webp(png, webp, maxw=1100):
    im = Image.open(png).convert("RGB")
    if im.width > maxw: im = im.resize((maxw, int(im.height * maxw / im.width)))
    im.save(webp, "WEBP", quality=72)
    return os.path.getsize(webp)
clean4 = ["pfac_004661", "pfac_032769", "pfac_005605", "pfac_037719"]
fig, axes = plt.subplots(2, 2, figsize=(11, 7))
for ax, cid in zip(axes.ravel(), clean4):
    z = np.load("work/muse_prism/spec/stack/PRISM_%s.npz" % cid); lam = z["lam"]; fl = z["flux"] * 1e17; sg = z["sigma"] * 1e17
    r = C[C.cid == cid].iloc[0]; m = np.isfinite(fl) & (lam >= 800) & (lam <= 1830)
    ax.plot(lam[m] / 1000, fl[m], lw=0.9, color="k"); ax.fill_between(lam[m] / 1000, -sg[m], sg[m], color="gray", alpha=0.3)
    ax.axvline(r.lam_grism / 1000, color="r", lw=1.2); ax.set_title("%s (grism %d nm)" % (cid, r.lam_grism), fontsize=10)
    ax.set_xlabel("micron"); ax.set_ylabel("1e-17 erg/s/cm2")
fig.tight_layout(); fig.savefig("/tmp/opencode_spec.png", dpi=90); plt.close(fig)
k1 = to_webp("/tmp/opencode_spec.png", SRC + "/spectra_confirmed.webp")
for cid, lam0 in [("pfac_004661", 1210.0), ("pfac_032485", 1698.0)]:
    cuts = []
    for f in sorted(glob.glob("work/muse_prism/spec/ext/PRISM/%s__*.npz" % cid)):
        z = np.load(f, allow_pickle=False)
        if "cut" in z.files: cuts.append((z["lam"], z["cut"].astype(float)))
    n = min(c[1].shape[0] for c in cuts); med = np.nanmedian(np.array([c[1][:n] for c in cuts]), axis=0); lam = cuts[0][0][:n]
    sel = np.abs(lam - lam0) <= 90
    fig, ax = plt.subplots(figsize=(5, 6)); v = np.nanpercentile(med[sel], 99.5)
    ax.imshow(med[sel], origin="lower", aspect="auto", cmap="gray", vmin=-0.05 * v, vmax=v, extent=(-20, 20, lam[sel][0], lam[sel][-1]))
    ax.axvline(0, color="r", lw=0.8); ax.axhline(lam0, color="b", lw=0.8)
    ax.set_title("%s prism cut (median %d exp)" % (cid, len(cuts)), fontsize=10); ax.set_xlabel("cross-dispersion px"); ax.set_ylabel("nm")
    fig.tight_layout(); p = "/tmp/opencode_cut.png"; fig.savefig(p, dpi=80); plt.close(fig)
    to_webp(p, SRC + "/cut_%s.webp" % cid)
# --- tables ---
C.to_csv(SRC + "/attach/confirmation18.csv", index=False)
new8.to_csv(SRC + "/attach/new_prism_knots8.csv", index=False)
H = pd.read_csv("work/muse_prism/spec/hiermodel_summary.csv"); H.to_csv(SRC + "/attach/hiermodel_summary.csv", index=False)
pd.read_csv("work/muse_prism/injection_recovery.csv").to_csv(SRC + "/attach/injection_recovery.csv", index=False)
with open(SRC + "/attach/minor_tables.txt", "w") as fh:
    for name, path in [("latent_check18.txt", "work/muse_prism/latent_check18.txt"), ("latent_check_new8.txt", "work/muse_prism/latent_check_new8.txt"),
                       ("catalogue_checks18.csv", "work/muse_prism/catalogue_checks18.csv"), ("catalogue_checks_new8.csv", "work/muse_prism/catalogue_checks_new8.csv"),
                       ("pixel18.csv", "work/muse_prism/pixel18.csv"), ("search_vet_summary.txt", None)]:
        fh.write("### %s\n" % name)
        if path and os.path.exists(path): fh.write(open(path).read() + "\n")
        else: fh.write("search vetting: 1358 frozen-cut passers; loc>=0.5 & |knot|<=6px: 9; minus prism_052727 trace-end artefact: 8 knots; minus known X-ray prism_021570: 7 new candidates; controls loc>=0.5: 0 of 15 passers (36 controls)\n")
shutil.copy("work/muse_prism/RULES.md", SRC + "/attach/RULES.md")
for f in sorted(glob.glob("code/muse_prism/*.py")) + ["code/muse_prism/run_all.sh"]:
    shutil.copy(f, SRC + "/attach/" + os.path.basename(f))
shutil.copy("work/muse_prism/final_passers_table.csv", SRC + "/attach/final_passers_table_wave1.csv")
conf = C.verdict.value_counts().to_dict()
lead = C[C.cid == "pfac_004661"].iloc[0]
rows_md = []
for r in C.itertuples():
    rows_md.append("| %s | %.6f, %+0.6f | %.0f | %.1f | %s | %.1f | %.1f | %s |" % (
        r.cid, r.ra, r.dec, r.lam_grism, r.flux_grism_1e17,
        ("%.0f" % r.lam_peak_prism) if np.isfinite(getattr(r, "lam_peak_prism", np.nan)) else "—",
        r.flux_prism_1e17 if np.isfinite(getattr(r, "flux_prism_1e17", np.nan)) else np.nan,
        r.sn_peak if np.isfinite(getattr(r, "sn_peak", np.nan)) else np.nan, r.verdict))
new_rows = []
for r in new7.sort_values("max_sn", ascending=False).itertuples():
    new_rows.append("| %s | %.6f, %+0.6f | %.2f | %.0f | %.1f | %.1f | %.2f | %d |" % (r.cid, r.ra, r.dec, r.m_f158, r.lam_max, r.line_flux_1e17, r.max_sn, r.loc, int(r.n_frames)))
ids = [j2000(r.ra, r.dec) for r in C.itertuples()] + [j2000(r.ra, r.dec) for r in new7.itertuples()]
fm = """---
id: %s
name: Prism test of the 18 PFAC grism emission-line candidates, plus 7 new prism candidates
batch_count: 14
short_description: 'Prism test: 7 of 18 grism candidates confirmed, 1 refuted, 8 contaminated, 2 indeterminate; 7 new prism knots'
claim: 'Follow-up to PR 726 (roman-commissioning-grism-emission-line-candidates). Prism spectra (programs 1084+1088, detectors validated in this work) were extracted for the 18 grism candidates under frozen rules: by the frozen criteria 7 are CONFIRMED (4 with prism/grism flux ratios 0.6-1.5; 3 with discrepant ratios 4-9x), 1 REFUTED (pfac_026233: expected prism S/N 46, measured 0.5), 8 CONTAMINATED (cmag or continuum-ratio cut; 4 of these still show a strong on-trace line) and 2 INDETERMINATE (pfac_007237 marginal 4.9-sigma peak at 1/27 of the grism flux; pfac_000014 at 1900 nm beyond the prism range). A frozen prism search of 8,314 objects yields 1,358 statistic passers dominated by continuum features (controls: 15/36 pass), but wavelength-localisation vetting in 2-D cuts leaves 8 clean knots (controls 0/15): 7 new candidates plus 1 known X-ray source flagged, not claimed.'
claim_type: confirmation
status: candidate
kind: emission-line-galaxy-candidates
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutouts:
  - src: findings/assets/%s/cut_pfac_004661.webp
    label: 'pfac_004661 median 2-D prism cut (11 exposures): emission knot at the 1210 nm rows on the trace'
  - src: findings/assets/%s/cut_pfac_032485.webp
    label: 'pfac_032485 (new prism candidate) median 2-D prism cut (6 exposures): compact knot at 1698 nm on the trace'
  cutout_label: 'Rectified prism cutouts (rows = wavelength, columns = cross-dispersion offset; trace at column 20)'
  fov_arcsec: 4.5
  scale_label: 'Rows span about 180 nm; columns span 41 px (4.5 arcsec)'
  figure: findings/assets/%s/spectra_confirmed.webp
  figure_caption: 'Continuum-subtracted prism line-sum spectra for the four clean-ratio confirmed candidates; red line = grism wavelength; grey band = blank-offset sigma. Prism resolution is 20-35 nm FWHM.'
coords:
  ra_deg: %.10f
  dec_deg: %.10f
  epoch_mjd: 61330.50
identifiers:
%s
summary_rows:
- label: prism-tested
  value: 18 of 18 candidates
  dim: '2-17 usable prism frames each (programs 1084+1088, detectors 1,2,4,7,8,10 of 1084 and 1,2,4,7,10 of 1088); latent test at prism epochs: 258 predecessor pairs, 0 hits'
- label: verdicts (frozen criteria)
  value: '7 confirmed, 1 refuted, 8 contaminated, 2 indeterminate'
  dim: 'confirmed includes 3 discrepant prism/grism flux ratios (4.3-9.4x); contaminated includes 4 objects with a strong on-trace prism line failing the cmag or continuum-ratio cut'
- label: injection recovery (prism)
  value: '76%% at 1.6e-16 erg/s/cm2 (S/N>=5)'
  dim: 'pixel injections 2,4,8,16e-17: recovery 1.8%%, 1.7%%, 34%%, 76%%; recovered/injected median 0.96-0.98; blank sigma at candidate wavelengths 0.9-12e-17'
- label: prism search
  value: '8,314 searched; 7 new candidates'
  dim: '1,358 pass frozen statistic cuts (controls 15/36 pass - statistic is continuum-dominated in prism); localisation vetting in 2-D cuts: 9 pass, controls 0/15; 1 trace-end artefact and 1 known X-ray source removed/flagged'
- label: wavelength accuracy (prism)
  value: 'tolerances 17-56 nm by detector/wavelength'
  dim: 'leave-one-out MAD of t_ref 2.2-4.6 px on usable detectors; tolerance = D(lambda) x sqrt(MAD_t^2 + (2 sigma_px)^2), D = 2.5-10.7 nm/px'
viewer_data:
  export_pill: Prism confirmation of PFAC grism candidates + new prism candidates
  plot:
    mode: scatter
    x_label: 'Wavelength (micron)'
    y_label: 'Prism line flux (1e-17 erg/s/cm2)'
    legend_pos: top-left
    series: [{"label":"pfac_004661 prism flux at grism wavelength","style":"line","points":[[1.213,236.9]]},{"label":"pfac_026233 prism upper limit","style":"line","points":[[1.381,1.2]]}]
reproduce:
  command: sh findings/code/%s/run_all.sh
  files:
%s
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 CAR-917 PFAC Deep Field (PI Thomas Barclay) and 1088 CAR-919 Dithered Grism Opportunity CAR (PI James Rhoads), processed and served by the Roman Science Operations Center at STScI (MAST)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1084 and 1088
  release: First public Roman commissioning release; bucket listing of 2026-12-12
  usage_rules: Public, non-proprietary data. Spectra and cutouts derived from the public Level-2 prism frames.
known_check:
  date: '2026-12-12'
  sources:
  - 'SIMBAD (Harvard TAP), 2026-12-12: 10 arcsec cones; control query NGC 6543 returned the Cat Eye PN. No match for the 18 grism candidates or for 7 of the 8 new prism knots; prism_021570 matches 1RXS J174235.2+731705 (X-ray source, about 7 arcsec) and is flagged as a known object, not claimed.'
  - 'DESI DR1 PFAC field list via the wave-1 control table (read-only): no match within 10 arcsec for the 18 or the new knots.'
  - 'Skydex position index on the existing snapshot (commit aa97817, 2026-12-12T09:35Z, no rebuild): 0 matches within 10 arcsec for the 18 and for the new knots; that snapshot does not yet contain the PR 726 positions, so this is a check against the snapshot as it stood, recorded plainly.'
  - 'NOT CHECKED: NED and VizieR cones; Euclid NISP grism catalogues. The live Skydex validator may return additional counterparts at publication (as it did for PR 726).'
  result: 'No SIMBAD/DESI/Skydex-snapshot match for the 18 or the 7 new candidates; prism_021570 is a known X-ray source and is excluded from the new list.'
reported_to: not yet
---

## Evidence
- **Parent result.** PR 726 (roman-commissioning-grism-emission-line-candidates) listed 18 PFAC grism emission-line candidates on single-date grism stacks (2026-10-17). This follow-up tests them in the second dispersed mode: prism spectra from programs 1084 and 1088 (different dates and pointings covering the same PFAC field). Rules were frozen in advance (attached RULES.md, dated 2026-12-12) with two dated amendments: (i) geometry scope extended from detectors 1/2/4 to also 3,7,8,10,12 after WCS coverage showed 7 candidates have no prism coverage on dets 1/2/4 (same pass criteria; dets 3 and 12 fail in both programs and 1088 det8 fails - excluded); (ii) the stack continuum window changed from +-40 to +-12 rows after prism controls showed the grism-copied window fails on the ~190-row prism trace (original-window verdicts preserved in the project tables; counts differ only for pfac_007237).
- **Geometry.** Per-exposure trace/wavelength fits on clean stars (wave-1 method, re-run here on all 224 frozen frames) plus a hierarchical model (global surface + per-exposure offset). Usable: 1084 dets 1,2,4,7,8,10 and 1088 dets 1,2,4,7,10. Leave-one-out MADs: trace column a 0.05-4.5 px; wavelength zero point t_ref 2.2-4.6 px. At prism dispersion (2.5 nm/px at 800 nm to 10.7 at 1800 nm) that is a wavelength tolerance of 17-56 nm depending on detector and wavelength (frozen formula in RULES P3). Failing detectors (3 and 12 in both programs, 1088 det8: t_ref MAD 14-46 px or too few stars) contribute nothing.
- **Extraction and statistic.** Wave-1 extraction (trace sum within ceil(2 sigma), sideband-median subtraction, 16 blank offsets, per-row contaminant magnitude cmag) applied to prism frames; line flux = box sum over +-h rows minus a running median (+-12 rows), converted through each detector's star calibration. Injections through the same pipeline (2,4,8,16e-17 erg/s/cm2 at 1100-1850 nm on 36 continuum-star controls): recovered/injected flux median 0.96-0.98 at all fluxes; recovery at S/N>=5: 1.8%%, 1.7%%, 34%%, 76%% respectively - the prism 50%%-recovery flux is about 1.3e-16 erg/s/cm2. Blank-offset sigma at the candidates' wavelengths: 0.9-12.4e-17 erg/s/cm2 per candidate.
- **Controls caution (measured, not assumed away).** The prism statistic is systematics-dominated for bright continua: all 36 continuum-star controls reach max S/N>=6 somewhere in 800-1800 nm (median 29), 32%% of control measurements at the 18 candidate wavelengths exceed 5 sigma, and anti-lines (min S/N<=-6) occur in 7,094 of 8,194 search objects. Blank sigma therefore understates the true continuum-feature noise for bright/extended sources; per-candidate spectra and 2-D cuts are attached so each verdict can be inspected. Injection recovery (sharp lines on real continua) is the cleaner sensitivity measure.
- **Pixel verification.** Median 2-D prism cuts for all 18 candidates: emission knots sit within 1 px cross-dispersion of the predicted trace for 17 (pfac_035670, no detected line, at -8 px). New-candidate knots (below) were verified the same way plus a wavelength-localisation test (centre rows vs sidebands, controls 0/15 pass at the same threshold).
- **Latent-image test.** At the prism epochs (different date/mode from the grism epoch, which passed wave-1 latent completion with 582 pairs, 0 hits): for every candidate and every contributing prism exposure, the two preceding exposures on the same detector were checked at the trace pixel (saturated DQ pixels within 3 px; catalogue sources AB<18 within 6 px where imaging catalogues exist). Candidates: 258 pairs, 0 hits. New knots: 88 pairs, 0 hits. All pass.
- **Catalogue checks.** SIMBAD Harvard TAP (control NGC 6543 returned, 2026-12-12), DESI field list, and the Skydex index snapshot (no rebuild) as detailed in known_check. One new knot (prism_021570) sits on the known X-ray source 1RXS J174235.2+731705 and is flagged, not claimed.

## Measured
Confirmation of the 18 (frozen criteria, +-12-row window primary). Fluxes in 1e-17 erg/s/cm2. Prism/grism ratio uses the peak flux within the frozen tolerance window.

| cid | RA, Dec (deg) | grism nm | grism flux | prism nm | prism flux | prism S/N | verdict |
|---|---|---|---|---|---|---|---|
%s

- **CONFIRMED (7).** pfac_004661 (ratio 0.65), pfac_032769 (1.11), pfac_005605 (0.61) and pfac_037719 (1.45) have consistent fluxes. pfac_001786 (8.0x), pfac_001507 (9.4x) and pfac_001139 (4.3x) are confirmed in position/S/N but with discrepant prism fluxes well above the grism values; their prism peaks sit 12-36 nm from the grism wavelength and the spectra show broad humps, so the prism feature may blend the line with a continuum feature. They are counted confirmed by the frozen rule and flagged discrepant here.
- **REFUTED (1).** pfac_026233: grism flux 202e-17 would be a 46-sigma prism detection (sigma 4.3e-17); prism peak within tolerance is 0.5 sigma (1.2e-17). Under the original +-40-row window pfac_007237 also refutes; under the primary window it is indeterminate (below).
- **INDETERMINATE (2).** pfac_007237: expected prism S/N 133; best peak in window 4.9 sigma at 1558 nm with flux 8.6e-17 (1/27 of grism) - no line at the grism flux is present, but the frozen refuted rule (peak <3 sigma) is not met. pfac_000014: grism line at 1900 nm lies beyond the prism extraction range (<=1830 nm); no prism measurement exists.
- **CONTAMINATED (8).** Frozen cmag/continuum-ratio failures at the expected wavelength. For transparency: pfac_019373 (40.8 sigma, ratio 1.24, continuum ratio 1.77 - just over the 1.7 cut), pfac_012527 (30.2 sigma, cmag 20.7, continuum ratio 8.9), pfac_026848 (19.6 sigma, ratio 0.93, continuum ratio 2.25) and pfac_021166 (15.8 sigma, ratio 0.70, continuum ratio 7.1) do show strong on-trace prism lines; the label records the frozen cut failure (bright/extended continuum in the prism aperture), not an absence of a line. pfac_018176 (1.8 sigma), pfac_010943 (4.4 sigma at 0.17x grism flux), pfac_030258 (0.3 sigma) and pfac_035670 (-2.1 sigma) show no significant prism line at the expected wavelength.

New prism candidates (frozen search + localisation vetting; flux in 1e-17 erg/s/cm2):

| cid | RA, Dec (deg) | F158 | lam (nm) | line flux | S/N | localisation | frames |
|---|---|---|---|---|---|---|---|
%s

The eighth localisation survivor, prism_052727, is rejected on its 2-D cut: a bright neighbouring trace ends at the peak rows (extracted continuum at the peak is about 60x the catalogue flux), not an emission knot of the target. prism_021570 (890 nm knot, localisation 0.53) coincides with the known X-ray source 1RXS J174235.2+731705 and is listed in the project tables, not claimed as new.

## Inferred
- At least the four clean-ratio confirmations (pfac_004661, pfac_032769, pfac_005605, pfac_037719) establish that those grism lines are real persistent spectral features seen in two modes at two epochs; their wavelengths agree within prism tolerances (offsets -3,-2,-22,+3 nm). The three discrepant-ratio confirmations establish a feature at the expected position but not a clean flux measurement.
- pfac_026233 (and effectively pfac_007237 at its grism flux) do not persist in prism: either the grism feature was a single-epoch artefact/contaminant that passed wave-1 vetting, or it is strongly variable. The prism data cannot distinguish those; no new claim is made for either object beyond the refuted/indeterminate measurements above.
- The 7 new prism knots are compact on-trace emission-like features with no catalogue counterpart in the checks above. Their wavelengths (890-1770 nm) lap the 1640-1710 nm continuum-feature cluster only partly (two of seven at 1685/1769 nm), which is why the control localisation test (0/15) matters. Single-mode, single-program (1084) detections: latent tests pass, but a second mode/epoch confirmation (grism at the same wavelength) is not available for most of them (three were in the wave-1 grism sample below its cuts).
- Search sensitivity: with the frozen statistic alone the prism search is not clean (17%% pass rate vs 42%% in bright-star controls); credible candidates emerge only after localisation vetting. The injection-calibrated line sensitivity (50%% at about 1.3e-16 erg/s/cm2, S/N>=5) applies to sharp lines on continua like the controls, not to the continuum-feature false positives that dominate the raw statistic.

## Confidence
Measured: prism spectra, fluxes, S/N, verdicts under the frozen rules, injection recovery, control rates, latent pairs, catalogue answers - all attached or summarised above. Inferred: that clean-ratio confirmations are the same physical lines as in grism (wavelength agreement within the stated tolerances); that localisation survivors are emission knots rather than continuum features (supported by 0/15 controls and on-trace compact cuts, not proven for the weakest). The contaminated label for four objects with strong prism lines is a frozen-cut outcome, reported with their measurements so the coordinator/readers can apply judgement. Redshifts and line identifications are not claimed for any prism object (prism resolution 20-35 nm FWHM; single-feature identifications only).

## Left out
- Prism detectors 3 and 12 (both programs) and 1088 det8: geometry fails the frozen criteria, excluded. All other prism detectors were out of the frozen scope (dets 1,2,4 plus the coverage-driven extension 3,7,8,10,12).
- Objects fainter than F158 22.5 or brighter than 18.0; search objects with <3 usable prism frames (19,654 of 39,154 mag-range sources); the 608 search passers with max S/N<30 and F158>20 that fail localisation - retained in project tables, not claimed.
- pfac_000014 (1900 nm, beyond prism range) cannot be tested in prism at all.
- NED/VizieR/Euclid checks not done (see known_check).

## Open questions
- Do the four contaminated-but-lined objects (pfac_019373, pfac_012527, pfac_026848, pfac_021166) confirm under a continuum-ratio cut recalibrated for extended prism apertures? Their on-trace knot S/N (16-41) suggests yes, but that recalibration would be post-hoc here.
- Are the discrepant-ratio confirmations blends (line + continuum feature) or prism flux-scale issues on specific detectors?
- A grism re-observation or higher-resolution spectrum would settle fluxes, widths and identifications for the confirmed and new objects.

## Reproduce
Code and tables are attached; run_all.sh lists the commands in order. Inputs: Roman Level-2 prism frames of programs 1084/1088 (STScI public bucket); PFAC master catalogue (project copy from muse_grism); wave-1 grism table (attached).

## Corrections
None. This entry is a follow-up to roman-commissioning-grism-emission-line-candidates (PR 726); it does not amend that entry's measurements.
""" % (ID, ID, ID, ID, lead.ra, lead.dec, "\n".join("- " + x for x in ids), ID,
       "\n".join("  - path: findings/code/%s/%s" % (ID, fn) for fn in ["run_all.sh", "confirmation18.csv", "new_prism_knots8.csv", "hiermodel_summary.csv", "injection_recovery.csv", "minor_tables.txt", "RULES.md", "final_passers_table_wave1.csv"] + sorted(os.listdir(SRC + "/attach"))),
       "\n".join(rows_md), "\n".join(new_rows))
# fix duplicate file entries in reproduce list
lines = fm.split("\n"); seen = set(); out = []
for ln in lines:
    if ln.strip().startswith("- path:"):
        if ln in seen: continue
        seen.add(ln)
    out.append(ln)
open(SRC + "/" + ID + ".md", "w").write("\n".join(out))
print("wrote", SRC + "/" + ID + ".md", "spectra webp KB", k1 // 1000)
for f in sorted(glob.glob(SRC + "/*.webp")): print(f, os.path.getsize(f) // 1000, "KB")
print("attach files:", len(os.listdir(SRC + "/attach")))
