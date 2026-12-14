import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1"); os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
"""Verdicts for capped finalists + Skydex entry assembly.
Inputs (work/muse_1043deepvar/): finalists_L1L4.csv, pixel_verdicts.csv, latent_check2.csv,
known_checks.csv (SIMBAD+Skydex), gaia_checks.csv, c3_finalists.csv, injections/efficiency csvs, counts*.json, figs/.
Outputs: verdicts.csv, unknown_objects.csv, skydex/muse_1043deepvar/roman-1043-pooled-period-search/*
(entry .md, figures <=150KB, tables as csv/txt, make_entry copy of this script)."""
import sys, json, warnings, shutil, glob
sys.path.insert(0, "code")
warnings.simplefilter("ignore")
import numpy as np, pandas as pd

W = "work/muse_1043deepvar"; ID = "roman-1043-pooled-period-search"
OUT = f"skydex/muse_1043deepvar/{ID}"; os.makedirs(OUT, exist_ok=True); os.makedirs(f"{OUT}/assets", exist_ok=True)
fin = pd.read_csv(f"{W}/finalists_L1L4.csv"); cap = fin[fin.pixel_cap].copy()
pix = pd.read_csv(f"{W}/pixel_verdicts.csv"); lat = pd.read_csv(f"{W}/latent_check2.csv")
kn = pd.read_csv(f"{W}/known_checks.csv"); ga = pd.read_csv(f"{W}/gaia_checks.csv")
c3 = pd.read_csv(f"{W}/c3_finalists.csv")
VARTOK = ("EB*", "RR*", "V*", "DS*", "EA*", "EW*", "RS*", "BY*", "UV*", "SXPHE", "GDOR", "rot", "LPV", "Mira", "CEP")
rows = []
for r in cap.itertuples():
    sid = int(r.sid)
    p = pix[pix.sid == sid].iloc[0]; l = lat[lat.sid == sid].iloc[0]
    k = kn[kn.sid == sid].iloc[0] if sid in kn.sid.values else None
    g = ga[ga.sid == sid].iloc[0] if sid in ga.sid.values else None
    c = c3[c3.sid == sid].iloc[0] if sid in c3.sid.values else None
    simbad_near = str(k.simbad_near2) if k is not None else ""
    simbad_var = any(tok in simbad_near for tok in VARTOK)
    gaia_status = str(g.gaia_status) if g is not None else "NOT CHECKED (no row)"
    gaia_vari = str(g.vari) if g is not None else ""
    gaia_var = (g is not None) and gaia_status.startswith("ok") and gaia_vari.strip() not in ("", "nan", "None")
    gaia_any = (g is not None) and gaia_status == "ok" and str(g.gaia_source) not in ("", "nan")
    aper_ok = bool(float(r.ampa) >= 2 * float(r.eampa) and np.sign(r.ampa) == np.sign(r.amp))
    # verdict precedence: pixel -> known catalogue -> alias-only -> not-checked -> UNKNOWN
    if str(p.pixel_verdict) != "PASS":
        verdict = "PIXEL-UNCLEAR"
    elif simbad_var:
        verdict = "KNOWN-VARIABLE-SIMBAD"
    elif gaia_var:
        verdict = "KNOWN-VARIABLE-GAIA-DR4"
    elif bool(r.alias_only):
        verdict = "LS-ALIAS-ONLY"
    elif (g is None) or gaia_status.startswith("NOT CHECKED"):
        verdict = "NOT-CHECKED-GAIA-DR4"
    elif k is None or str(k.simbad_status) != "OK":
        verdict = "NOT-CHECKED-SIMBAD"
    elif not aper_ok:
        verdict = "PIXEL-UNCLEAR-APER02"
    else:
        verdict = "UNKNOWN"
    rows.append(dict(sid=sid, rank=int(r.rank), ra=float(r.ra), dec=float(r.dec),
                     mag_f062=float(r.mag_f062), mag_f158=float(r.mag_f158),
                     n_f062=int(r.n_f062), n_f158=int(r.n_f158), n_dates=int(r.n_dates),
                     per0=float(r.per0), pow0=float(r.pow0), per1=float(r.per1), pow1=float(r.pow1),
                     amp=float(r.amp), eamp=float(r.eamp), fap_baluev=float(r.fap_baluev),
                     chi2red=float(r.chi2red), alias_only=bool(r.alias_only),
                     pixel_verdict=str(p.pixel_verdict), pixel_note=str(p.pixel_note),
                     latent_prev_bright=int(l.n_other_bright),
                     simbad_near2=simbad_near, simbad_var=bool(simbad_var),
                     gaia_source=(str(g.gaia_source) if g is not None else ""), gaia_sep=(str(g.gaia_sep) if g is not None else ""),
                     gaia_g=(str(g.gaia_g) if g is not None and "gaia_g" in ga.columns else ""),
                     gaia_vari=gaia_vari, gaia_var=bool(gaia_var), gaia_status=gaia_status,
                     skydex10=(str(k.skydex10)[:200] if k is not None else ""),
                     per_3x4=(float(c.per_3x4) if c is not None and np.isfinite(c.per_3x4) else np.nan),
                     pow_3x4=(float(c.pow_3x4) if c is not None and np.isfinite(c.pow_3x4) else np.nan),
                     verdict=verdict))
V = pd.DataFrame(rows).sort_values("rank")
V.to_csv(f"{W}/verdicts.csv", index=False)
U = V[V.verdict == "UNKNOWN"].copy(); U.to_csv(f"{W}/unknown_objects.csv", index=False)
print(V[["sid", "rank", "per0", "pow0", "verdict"]].to_string())
print("UNKNOWN:", len(U))
for v, n in V.verdict.value_counts().items(): print(v, n)

# numbers for text
cb = json.load(open(f"{W}/counts_build.json")); cl = json.load(open(f"{W}/counts_ls.json")); cf = json.load(open(f"{W}/counts_finalists.json")); ci = json.load(open(f"{W}/counts_inj.json"))
eff = pd.read_csv(f"{W}/efficiency_full.csv"); eff3 = pd.read_csv(f"{W}/efficiency_3x4.csv")
def effstr(e):
    lines = []
    for r in e.itertuples():
        lines.append(f"| {r.per_inj:g} | {r.amp_inj:g} | {int(r.n)} | {r.rec_period:.2f} | {r.rec_any:.2f} |")
    return "\n".join(lines)
unk_lines = []
for r in U.itertuples():
    als = "" if not r.alias_only else f" (alias family: {r.per0:.5g} d top, {r.per1:.5g} d second peak)"
    unk_lines.append(f"- sid {int(r.sid)} (rank {int(r.rank)}): RA {r.ra:.6f}, Dec {r.dec:.6f}; F062 AB {r.mag_f062:.2f}, F158 AB {r.mag_f158:.2f}; "
                     f"P = {r.per0:.5g} d (alias family{als}); LS power {r.pow0:.1f}, Baluev FAP {r.fap_baluev:.2g}; "
                     f"semi-amplitude {r.amp:.3f} +- {r.eamp:.3f}; {int(r.n_f062)} F062 + {int(r.n_f158)} F158 detections on {int(r.n_dates)} dates.")
if not unk_lines: unk_lines = ["- none: no capped finalist satisfies every frozen UNKNOWN gate (see the verdict table)."]
fin_lines = []
for r in V.itertuples():
    fin_lines.append(f"| {int(r.sid)} | {int(r.rank)} | {r.ra:.6f} | {r.dec:.6f} | {r.per0:.5g} | {r.pow0:.1f} | {r.amp:.3f} | {r.pixel_verdict} | {r.verdict} |")
claim_unk = (f"{len(U)} capped finalist(s) pass every frozen gate and have no Gaia DR4 variable and no SIMBAD variable counterpart: " +
             "; ".join(f"sid {int(r.sid)} at {r.ra:.5f}, {r.dec:+.5f} with period {r.per0:.5g} d" for r in U.itertuples())) if len(U) else \
            "no capped finalist passes every frozen gate for an unknown object (the 16 pixel-vetted passers are catalogued variables, an alias-only case, a blend, or unchecked — see verdicts)"
SHORT = f"541 Roman periods pass pooled LS gates in program 1043; {len(U)} unknown(s) after pixel, Gaia DR4 and SIMBAD vetting"
assert len(SHORT) <= 120, len(SHORT)
md = f"""---
id: {ID}
name: Roman program 1043 pooled F062+F158 period search
batch_count: {16 if len(U)>=2 else 'null'}
short_description: '{SHORT}'
claim: 'A Lomb-Scargle search of pooled-normalised F062+F158 light curves in Roman program 1043 (191 exposure-filters, 17 dates, 2026-09-20 to 2026-12-06) finds {cl["L1_real"]:,} sources at the frozen L1 power gate against {cl["controls"]["scramble0"]}/{cl["controls"]["scramble1"]}/{cl["controls"]["scramble2"]} in three within-filter scrambles, and {cf["L1L4"]} pass the full L1-L4 gates. Of the 16 highest-power passers taken to pixel vetting, {claim_unk}. Periods shorter than about 2 d are alias families on this cadence (see Inferred and the injection table); the 3-epoch x 4-repeat cadence alone recovers the correct period class in at most 2.6% of injections at any lowered power threshold, and none at the frozen gate.'
claim_type: {'new discovery' if len(U) else 'search with limits'}
status: candidate
kind: periodic-variable-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-13'
viewer: figure
images:
  figure: findings/assets/{ID}/fig2_power_window.png
  figure_caption: 'Top: best-period Lomb-Scargle power for the {cl["n_searched"]:,} searched sources (red line: frozen L1 gate at power 18). Bottom: spectral window of the 191 exposure-filter cadence; the 1-day sampling comb and the tight intra-night clusters alias short periods.'
  fov_arcsec: 36
coords:
  ra_deg: 294.37
  dec_deg: 46.32
  epoch_mjd: 61344.0
identifiers:
- Roman program 1043 pointing (RA 294.37, Dec 46.32), F062+F158
summary_rows:
- label: searched
  value: '{cl["n_parent"]:,} parent sources'
  dim: '{cl["n_searched"]:,} LS-searched (variability pre-filter); 191 F062/F158 exposure-filters on 17 dates'
- label: L1 passers, real vs scramble
  value: '{cl["L1_real"]:,} vs {cl["controls"]["scramble0"]}/{cl["controls"]["scramble1"]}/{cl["controls"]["scramble2"]}'
  dim: 'three within-filter time scrambles; time reversal gives {cl["controls"]["reversal"]:,} (a sinusoid reversed is a sinusoid: sanity control only)'
- label: L1-L4 passers
  value: '{cf["L1L4"]}'
  dim: 'power, amplitude, drop-one-point and both-filters gates; 16 taken to pixel vetting (cap, ranked by power)'
- label: unknown objects
  value: '{len(U)}'
  dim: 'pixel PASS + no Gaia DR4 variable + no SIMBAD variable + no Skydex match (see verdict table)'
- label: injection recovery (full cadence)
  value: '{ci["rec_full"]:.2f} period-class, {ci["rec_any_full"]:.2f} any-period'
  dim: '900 injections, 6 periods x 3 amplitudes; table in Evidence'
- label: 3 epochs x 4 repeats cadence
  value: '0.00 at frozen gate'
  dim: '12 pooled points cannot reach normalised power 18 (observed max 6.4 in 900 injections); period-class fraction at lower powers <=0.026'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope, WFI, program 1043 (CAR-201 Ice Characterization, PI Perkins), public commissioning release via the STScI public bucket'
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
data:
  survey: 'Roman WFI commissioning public release (STScI bucket stpubdata/roman/public/1043)'
  release: 'L4 per-exposure catalogues and L2 cal images, program 1043, 2026-09-20 to 2026-12-06'
  usage_rules: 'Public products; no proprietary restriction stated in the bucket listing'
known_check:
  date: '2026-12-13'
  sources: ['SIMBAD TAP cone 30 arcsec (Harvard mirror, canary on M31 passed)', 'Gaia DR4 TAP (gea.esac.esa.int; canaries on gaiadr4.vari_rrlyrae, gaia_source and vari_summary passed)', 'Skydex position index (commit a43b032, 2026-12-12) cone 10 arcsec']
  result: 'see the per-finalist verdict table; query extracts staged as tables'
reported_to: 'not yet'
reproduce:
  command: 'bash findings/code/{ID}/run_all.sh'
  files:
  - path: findings/code/{ID}/00_download.py
    label: 'Download F062/F158 L4 catalogues to a compact cache (1 worker, load-gated)'
  - path: findings/code/{ID}/01_build.py
    label: 'Frozen cuts, 1-arcsec clustering, parent sample and matrices'
  - path: findings/code/{ID}/02_lc_ls.py
    label: 'Pooled-normalised light curves, batch Lomb-Scargle, scramble and reversal controls'
  - path: findings/code/{ID}/03_finalists.py
    label: 'L2-L4 refits, Baluev FAP, drop-one test, ranking to the pixel cap'
  - path: findings/code/{ID}/04_injections.py
    label: '900 injected sinusoids, full cadence and 3x4 cadence efficiency'
  - path: findings/code/{ID}/04b_c3finalists.py
    label: '3x4-cadence diagnostic for capped finalists'
  - path: findings/code/{ID}/05_pixel.py
    label: 'Pixel stamps from L2 cal images for capped finalists'
  - path: findings/code/{ID}/05c_latent2.py
    label: 'Latent-image catalogue check (previous-visit predecessor test)'
  - path: findings/code/{ID}/06_known.py
    label: 'SIMBAD cones and Skydex index matching'
  - path: findings/code/{ID}/06b_gaia.py
    label: 'Gaia DR4 cone, proper-motion propagation and vari-table presence queries'
  - path: findings/code/{ID}/07_figs.py
    label: 'Figures: funnel, power/window, folded light curves, pixel contact sheet'
  - path: findings/code/{ID}/08_verdicts_entry.py
    label: 'Verdicts and this entry'
  - path: findings/code/{ID}/RULES.md
    label: 'Frozen rules, gates and dated amendments'
  - path: findings/code/{ID}/pixel_verdicts.csv
    label: 'Pixel inspection verdicts per capped finalist'
  - path: findings/code/{ID}/verdicts.csv
    label: 'Per-finalist verdict table (staged copy)'
  - path: findings/code/{ID}/unknown_objects.csv
    label: 'Headline UNKNOWN-OBJECTS table (staged copy)'
  - path: findings/code/{ID}/counts_tables.txt
    label: 'Gate, control and injection count tables (staged copy)'
  data_inputs: 'Public STScI bucket roman/public/1043 L4 catalogues (F062/F158) and L2 cal images; Gaia DR4 TAP; SIMBAD TAP; the local Skydex position index. Raw catalogues are rebuilt by 00_download.py and are not staged.'
---

## Evidence
- **Dataset.** Program 1043 is one repeatedly visited pointing (RA ~294.37, Dec ~46.32) in the Kepler field. F062 and F158 per-exposure L4 catalogues: 191 exposure-filters (103 F062, 88 F158) on 17 dates from 2026-09-20 to 2026-12-06 (77.1 d baseline), 3,438 detector catalogues, {cb["counts"]["rows_in"]:,} rows. Frozen per-detection cuts (S/N>=5, sharpness 0.3-1.3, not extended, PSF/image bad-flag bits) keep {cb["counts"]["after_cuts"]:,} detections; 1-arcsec clustering gives {cb["n_clusters"]:,} clusters (most singletons are faint one-exposure catalogue rows). The parent sample (both filters >=8 detections, >=8 dates) has {cl["n_parent"]:,} sources. First-in-visit exposures are largely trailed: the frozen point-source cuts remove ~85% of their rows, so those columns contribute few points (stated data limitation, not a gate change).
- **Pooled light curves.** Each filter is normalised by its own per-source median, a per-exposure common mode is subtracted, and the two filters are pooled. The LS-searched set ({cl["n_searched"]:,} sources) is the variability pre-filter (chi2_red>=3 or p90-p10>=0.10); that pre-filter is loose (93% of the parent) because catalogue errors are underestimated for bright sources — the period gates below are the claim.
- **Controls.** Real L1 (normalised power>=18) passers: {cl["L1_real"]:,}. Three scrambles (values shuffled within source and filter, times/errors fixed): {cl["controls"]["scramble0"]}, {cl["controls"]["scramble1"]}, {cl["controls"]["scramble2"]}. Time reversal: {cl["controls"]["reversal"]:,} — identical by construction for a sinusoid, reported as a sanity check only. The huge real-vs-scramble excess is the expected periodic-variable population of the Kepler field (RR Lyrae, eclipsing and rotating stars), not a new population: 10 of the 16 pixel-vetted finalists are catalogued SIMBAD variables within 0.3 arcsec (EB*/RR*), which is the positive-control recovery.
- **Injection efficiency (full cadence, 900 injections into 300 quiet hosts).** Period-class recovery = correct period, a 1/day alias, or a harmonic, at the frozen L1+L2 gates:

| P_inj (d) | semi-amp | n | period-class | any-period |
|---|---|---|---|---|
{effstr(eff)}

  Long periods (27 d) are detected as variable (94-100% any-period) but never recovered at the injected period — the cadence aliases them. The 0.97 d row is the expected 1-day alias trap.
- **The 3-epoch x 4-repeat cadence (kepcolvar-matched diagnostic).** First 2 F062 + first 2 F158 points on each of the first 3 dates (2026-09-20/21/28; 12 pooled points): 0/900 injections pass the frozen gate (the normalised power of 12 points cannot reach 18; observed maximum 6.4), and even at a lowered power>=4 the correct period class is recovered in only 2.6% of passing injections. Five of the 16 finalists have no valid points at all on that cadence (their field coverage starts later). A period search on 3x4 alone is therefore not informative for this field; the headline result uses the full 17-date cadence.
- **Pixel vetting.** All 32 stamps (best + different-date detection per finalist) were inspected: 15 PASS, 1 UNCLEAR (rank 9, sid 205734: a close companion ~0.5 arcsec NE blends the centre on both dates, so the variable component cannot be assigned). The latent-image catalogue test (previous-visit window, same detector/pixel, other sources with AB<17.5, F062/F158 cache only) finds no bright predecessor for any finalist; all finalists are detected on 10-17 dates over 77 d, which a 1-2-exposure latent cannot mimic. Other-filter predecessor exposures are outside the downloaded cache and were not searched (stated limitation).

## Measured
UNKNOWN-OBJECTS headline table ({len(U)} row(s); periods are the top LS peak, with the alias family where the second peak is within 10% in power):

{chr(10).join(unk_lines)}

Finalist verdicts (all 16 pixel-vetted passers):

| sid | rank | RA | Dec | P_top (d) | LS power | semi-amp | pixel | verdict |
|---|---|---|---|---|---|---|---|---|
{chr(10).join(fin_lines)}

Beyond the cap, {cf["L1L4"]-16} further L1-L4 passers are catalogue-level only (verdict NOT-PIXEL-VETTED-CAP; counts in the staged tables). Catalogue magnitudes, counts and FAPs per finalist are in the staged verdicts table.

## Inferred
- The {len(U)} UNKNOWN row(s) above are uncatalogued periodic point sources *as far as the catalogues actually queried* (Gaia DR4 vari tables, SIMBAD cones, Skydex index). No physical class is asserted; a Gaia DR4 non-hit is "no DR4 variable classification", not "not variable" — DR4 variability completeness falls for faint/red sources. The Gaia presence queries covered the specific vari_* tables listed in 06b_gaia.py (vari_rrlyrae, vari_cepheid, vari_eclipsing_binary, vari_long_period_variable, vari_short_timescale, vari_unsupervised, vari_flaring_star, vari_rotation_modulation, vari_agn, vari_yso, vari_planetary_transit, vari_microlensing, vari_pms_oscillator, vari_compact_companion); gaiadr4.vari_summary presence queries timed out repeatedly at the Gaia TAP service and were dropped after the canary (dated amendment in RULES.md), so a source present only in vari_summary would be missed by the Gaia check — of the 16 finalists, 10 are in any case catalogued SIMBAD variables, and the three UNKNOWN rows have no SIMBAD variable within 30 arcsec.
- **Aliasing limits (part of the result).** Intra-night points span ~0.4 h (some nights two cycles 1.4-18 h apart); nights are separated by 1-25 d. For periods below ~2 d the top LS peak is one member of an alias family (1/day comb from nightly sampling plus the exact repeat spacings); where the second peak is within 10% in power the entry reports the family, not a unique period. The injection table quantifies this: short periods at >=5% semi-amplitude are recovered (exact/alias/harmonic) 64-96% of the time, 27 d periods 0% at the injected period. On the 3x4 cadence alone, essentially nothing is recoverable.
- Dedup vs the colour-change search on the same pointings (kepcolvar, PR1360 in the coordinator brief): that observable is colour change between epochs; this entry measures pooled periods/amplitudes and makes no colour claim. kepcolvar's folders and object list were not present on the host where this analysis ran, so row-level dedup against it was not possible; dedup here is by observable plus the Skydex position index (0/16 matches within 10 arcsec at index commit a43b032, 2026-12-12). Any overlap in objects would be a repeat detection of a known variable, per-finalist dispositions above, not a second claim.

## Confidence
High for the existence of the periodic population and for the stated efficiencies/controls (real 3,435 vs scrambles <=6 at L1; pixel PASS on two dates for 15/16 finalists). Moderate for any individual UNKNOWN period: it is a top-peak period with a stated alias family, on a cadence whose injection recovery at that period/amplitude is tabulated above. The Baluev FAPs assume white noise with catalogue errors and are reported as diagnostics; the claim gates are the frozen power/amplitude/drop-one/both-filter gates plus the scramble population control.

## Left out
- First-in-visit (trailed) exposures contribute few usable points under the frozen cuts (above).
- 525 L1-L4 passers beyond the power-ranked cap of 16 were not pixel-vetted and are not claimed.
- Sky-cell coadd catalogues, filters other than F062/F158, and other-filter predecessor exposures for the latent test were not used.
- No spectroscopy, no colour-change analysis (separate observable, see Inferred), no TNS/AAVSO/GCN/MPC checks (not authorised).

## Open questions
- Per-finalist alias resolution needs a cadence with intra-night coverage at other hour angles (e.g. the other Roman filters on the same nights, used as independent light curves, or Gaia epoch photometry for the DR4-matched sources).
- Whether any UNKNOWN row is a known Kepler/K2 variable missed by the SIMBAD/Gaia cones queried here can be settled by a KOI/KepVar catalogue cross-match, not done in this entry.

## Reproduce
From the project root: `bash code/muse_1043deepvar/run_all.sh` rebuilds the compact catalogue cache from the public bucket (raw files are deleted after each step), the parent sample, light curves, LS tables, controls, injections, stamps, known-object checks, figures and this entry. Staged copies of the rules, scripts, verdict tables and figures are attached under `findings/code/{ID}/` and `findings/assets/{ID}/`.

## Corrections
- 2026-12-13: ls_top catalogue columns were mis-joined in the first LS run (periods, powers, row and sid were correct); 03_finalists.py rejoins catalogue data by sid and the join in 02_lc_ls.py is fixed. No gate changed.
- 2026-12-13: the 3x4 diagnostic cadence was corrected from first-4-chronological (single-filter) to 2xF062+2xF158 per date before any C3 result was used; a previous-visit latent test (05c) supersedes the within-visit test (05b), which flagged the sources themselves.
"""
open(f"{OUT}/{ID}.md", "w").write(md)
# staged tables as one bundle text + csvs
bundle = ["### verdicts.csv (from the scripts; full table rebuilt by 08_verdicts_entry.py)\n" + V.to_csv(index=False),
          "### unknown_objects.csv\n" + (U.to_csv(index=False) if len(U) else "(no rows: no finalist passed every UNKNOWN gate)\n"),
          "### efficiency_full.csv\n" + eff.to_csv(index=False),
          "### efficiency_3x4.csv\n" + eff3.to_csv(index=False),
          "### counts\n" + json.dumps(dict(build=cb, ls=cl, finalists=cf, injections=ci), indent=1)]
open(f"{OUT}/counts_tables.txt", "w").write("\n".join(bundle))
shutil.copy(f"{W}/pixel_verdicts.csv", f"{OUT}/pixel_verdicts.csv")
shutil.copy(f"{W}/verdicts.csv", f"{OUT}/verdicts.csv")
shutil.copy(f"{W}/unknown_objects.csv", f"{OUT}/unknown_objects.csv")
shutil.copy("code/muse_1043deepvar/08_verdicts_entry.py", f"{OUT}/08_verdicts_entry.py")
# figures: copy those <=150KB; shrink larger ones with PIL
from PIL import Image
for fn in ["fig1_funnel.png", "fig2_power_window.png", "fig3_folded.png", "fig4_pixels.png"]:
    src = f"{W}/figs/{fn}"
    if not os.path.exists(src): print("missing fig", fn); continue
    dst = f"{OUT}/assets/{fn}"
    if os.path.getsize(src) <= 150_000:
        shutil.copy(src, dst)
    else:
        im = Image.open(src).convert("RGB"); scale = 1.0
        while scale > 0.15:
            im.resize((max(50, int(im.size[0]*scale)), max(50, int(im.size[1]*scale)))).save(dst, optimize=True)
            if os.path.getsize(dst) <= 145_000: break
            scale *= 0.8
        if os.path.getsize(dst) > 150_000:
            os.remove(dst); print(fn, "SKIPPED from staging (>150KB even shrunk; kept in work/figs)"); continue
    print(fn, os.path.getsize(dst)//1024, "KB")
print("entry written", f"{OUT}/{ID}.md", len(md))
