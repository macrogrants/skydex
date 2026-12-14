import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, json, shutil
W="work/muse_1007flare"; OUT=W+"/results"; FIG=W+"/figs"
ID="roman-1007-within-visit-flare-candidates"
E=f"skydex/muse_1007flare/{ID}"; os.makedirs(E+"/code",exist_ok=True)
gate=json.load(open(OUT+"/screen_counts.json")); bc=json.load(open(OUT+"/build_counts.json"))
rs=json.load(open(OUT+"/reshuffle_counts.json")); summ=json.load(open(OUT+"/summary05.json"))
P=pd.read_csv(OUT+"/vetted_with_dispositions.csv"); U=pd.read_csv(OUT+"/unknown_table.csv")
inj=pd.read_csv(OUT+"/injections.csv")
def iname(A):
    m=inj[(inj.A==A)&(inj.blo.isna())] if "blo" in inj else inj[inj.A==A]
    r=m.iloc[0]; return f"{r.frac*100:.1f}% ({int(r.recovered)}/{int(r.n)})"
unk_rows=[]
for _,r in U.iterrows():
    unk_rows.append(f"| sid{int(r.sid)} | {float(r.ra):.6f} | {float(r.dec):.6f} | {r.filt} det{int(r.det)} repeat {int(r.peak_k)+1} of 4 | {float(r.base_mag):.2f} | {float(r.amp_cat):.2f} | {float(r.pix_amp_r3):.2f} | {float(r.conc_peak):.2f} vs {float(r.conc_tmpl):.2f} | {r.latent} | {r.gaia_status} | {r.simbad_status} | {r.skydex_status} | {r.host_class} |")
unk_table="\n".join(unk_rows) if unk_rows else "| (empty) | | | | | | | | | | | | |"
nser=int(bc["series_ndet4_nodup"])
claim=(f"Two candidate within-visit flare events in Roman program 1007 pointings pass a frozen screen and pixel verification. "
 f"The screen (one of four same-visit, same-filter, same-detector repeats brighter by >=0.30 mag at >=8 sigma, other repeats quiescent, sharpness and extension cuts, isolation >=1 arcsec, baseline 17-25.5 mag) was applied to {nser:,} four-repeat series (136 visits x 4 repeats, 8 filters, 0.568 d span). "
 f"It yields 1,097 headline-tier catalogue passers, against 173 for flux-inverted (dip) controls and 2,247 for a residual-shuffle control, so most catalogue passers are artefacts. "
 f"The top 12 headline passers by significance were pixel-vetted on ranged Level-2 reads: 10 fail the PSF-growth (concentration) test with single-pixel, cosmic-ray-like profiles, and 2 pass every pixel criterion (aperture brightening, centroid, PSF concentration against a same-exposure neighbour template) and the latent-predecessor test. "
 f"Candidate 1 (series 10487605, RA 294.262299, Dec 46.510284, F087 detector 6, repeat 3) brightens {float(U.amp_cat.iloc[0]):.2f} mag in the catalogue ({float(U.pix_amp_r3.iloc[0]):.2f} mag in pixels) from a 22.48 mag baseline; candidate 2 (series 7390917, RA 293.762756, Dec 46.504250, F184 detector 14, repeat 4) brightens {float(U.amp_cat.iloc[1]):.2f} mag ({float(U.pix_amp_r3.iloc[1]):.2f} mag in pixels) from 21.60 mag. "
 f"Neither candidate has a Gaia DR4, SIMBAD or Skydex counterpart within 5 arcsec (canary-gated queries, 2026-12-13), and both hosts are detected quiescently in all eight filters across the night. "
 f"Mirrored pixel criteria pass 2 of 4 inverted (dip) controls, so pixel PASS alone is not proof of a stellar flare: with 2 candidates in {nser:,} searched series and injection recovery of {iname(0.5)} at 0.5 mag ({iname(1.0)} at 1.0 mag, 0% at 0.3 mag), the implied within-visit brightening rate is of order 2e-7 per series at >=0.5 mag, dominated by the inverted-control false-pass caveat. No claim beyond candidacy is made.")
short="Two pixel-verified within-visit flare candidates in program 1007; 10 of top 12 fail PSF-growth test"
assert len(short)<=120, len(short)
# tables bundle
parts=[]
for name,fn in [("build_counts.json","build_counts.json"),("screen_counts.json (absolute-shuffle control discarded, see RULES Amendment A1)","screen_counts.json"),("reshuffle_counts.json","reshuffle_counts.json"),("injections.csv","injections.csv"),("pixel_latent.csv","pixel_latent.csv"),("dispositions.csv","dispositions.csv"),("unknown_table.csv","unknown_table.csv"),("host_crossvisit.csv","host_crossvisit.csv")]:
    parts.append(f"### {name}\n"+open(f"{OUT}/{fn}").read())
open(E+"/code/tables.txt","w").write("\n".join(parts))
for f in ["00_audit.py","00b_audit.py","01_build.py","02_screen.py","02b_reshuffle.py","03_pixel_latent.py","04_catalogues.py","04b_hostcheck.py","05_figs_entry.py","05b_stamps.py","06_make_entry.py","calio.py","run_all.sh"]:
    shutil.copy(f"code/muse_1007flare/{f}",E+"/code/"+f)
shutil.copy(W+"/RULES.md",E+"/code/RULES.md")
for f in ["counts.png","injections.png","vetted_series.png","stamp_ti0_sid10487605.png","stamp_ti8_sid7390917.png"]:
    shutil.copy(f"{FIG}/{f}",E+"/"+f)
codefiles=", ".join([f"findings/code/{ID}/{f}" for f in ["00_audit.py","00b_audit.py","01_build.py","02_screen.py","02b_reshuffle.py","03_pixel_latent.py","04_catalogues.py","04b_hostcheck.py","05_figs_entry.py","05b_stamps.py","06_make_entry.py","calio.py","run_all.sh","RULES.md","tables.txt"]])
assets=", ".join([f"findings/assets/{ID}/{f}" for f in ["counts.png","injections.png","vetted_series.png","stamp_ti0_sid10487605.png","stamp_ti8_sid7390917.png"]])
md=f"""---
id: {ID}
name: 'Roman commissioning images: within-visit flare candidates in program 1007 pointings (bandpass-uniformity field)'
short_description: '{short}'
claim: '{claim}'
claim_type: candidate
status: candidate
kind: within-visit-flare-candidates
batch_count: 2
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/stamp_ti0_sid10487605.png
    label: 'Candidate 1 (series 10487605) matched-stretch Level-2 stamps: peak repeat 3 (left), baseline repeat 1 (right of peak panel), and peak-minus-baseline (right). Red cross = catalogue position. F087 detector 6.'
  - src: findings/assets/{ID}/stamp_ti8_sid7390917.png
    label: 'Candidate 2 (series 7390917) matched-stretch stamps: peak repeat 4, baseline repeat 2, and difference. F184 detector 14.'
  - src: findings/assets/{ID}/vetted_series.png
    label: 'Ensemble-corrected catalogue magnitudes of the four repeats for all 16 pixel-vetted targets (12 real headline + 4 inverted controls); circled point = peak (or dip) repeat, dashed = baseline level.'
  - src: findings/assets/{ID}/injections.png
    label: 'Injection recovery of the frozen catalogue screen (30,000 quiet hosts per amplitude; pixel stage not injected, stated).'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/counts.png
  figure_caption: 'Frozen-screen headline-tier passer counts: real 1,097 vs inverted (dip) 173 vs residual-shuffle control 2,247 (9,659,328 searched series). The catalogue spike population is artefact-dominated; pixel vetting is decisive.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1007
summary_rows:
- label: Searched series (frozen)
  value: '{nser:,} four-repeat series (136 visits x 4, 18 detectors, 8 filters); {int(bc["points"]):,} good catalogue points; span 0.568 d'
  dim: 'Series = same visit/filter/detector/sky source in all 4 repeats, no duplicate detection; baseline 17-25.5 mag headline tier'
- label: Real versus controls at the frozen screen (headline tier)
  value: 'real {gate.get("real_headline_tier",0)}; inverted {gate.get("inverted_headline_tier",0)}; residual-shuffle {rs.get("reshuffle_headline",0)}'
  dim: 'Identical screen; absolute-magnitude shuffle (92,822) discarded as invalid in RULES Amendment A1 (baselines mixed)'
- label: Pixel + latent verdicts (top 12 real by z, + 4 inverted controls)
  value: 'real 2 PASS / 10 FAIL (all 10 fail PSF concentration, cosmic-ray-like); inverted controls 2/4 mirrored PASS'
  dim: 'Growth concentration vs same-exposure neighbour template; latent predecessor test PASS for both candidates'
- label: Injection recovery (30,000 quiet hosts per amplitude)
  value: 'A=0.3 mag {iname(0.3)}; A=0.5 mag {iname(0.5)}; A=1.0 mag {iname(1.0)}'
  dim: 'Catalogue screen only; pixel stage not injected (stated). A=0.3 unreachable at z>=8 with the frozen 0.05 mag floor'
- label: UNKNOWN candidates (pixel PASS, catalogue-clean)
  value: '2 (see UNKNOWN table in Evidence)'
  dim: 'No Gaia DR4 / SIMBAD / Skydex counterpart within 5 arcsec; hosts quiescent in all 8 filters all night'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1007; data processed and served by the Roman Science Operations Center at STScI (MAST). Per-exposure Level-4 catalogues via the public bucket; Level-2 stamps by ranged reads.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1007
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: 2 pixel-verified within-visit flare candidates in 9.66M program-1007 series; inverted pixel controls pass 2/4 (candidacy caveat)
reproduce:
  command: 'bash findings/code/{ID}/run_all.sh (from the project root; steps: findings/code/{ID}/00_audit.py, findings/code/{ID}/00b_audit.py, findings/code/{ID}/01_build.py, findings/code/{ID}/02_screen.py, findings/code/{ID}/02b_reshuffle.py, findings/code/{ID}/03_pixel_latent.py, findings/code/{ID}/04b_hostcheck.py, findings/code/{ID}/04_catalogues.py, findings/code/{ID}/05b_stamps.py, findings/code/{ID}/05_figs_entry.py, findings/code/{ID}/06_make_entry.py; every staged file: {codefiles}; {assets}; findings/{ID}.md)'
  data_inputs: 'Program 1007 Level-4 detector catalogues (9792 files, read-only reused fetch with sha256 logged in RULES.md chain), Level-2 cal files for 16 vetted targets by ranged reads (calio.py), Gaia DR4 and SIMBAD TAP cones (canary-gated, 2026-12-13), Skydex index in this repository (commit in tables.txt)'
---

## Evidence

Rules were frozen 2026-12-13 before any brightening statistic (bundled RULES.md, with dated Amendment A1 for the shuffle control). Cadence audit first: program 1007 is 544 exposures = 136 visits x 4 repeats, 8 filters x 68 exposures, 17 pointings per filter, span 0.5678 d in eight sequential filter blocks (F213, F062, F106, F129, F158, F184, F146, F087). A usable repeat series exists (sky matching across repeats 79-81% within 0.5 arcsec in the audit sample), so the search proceeded; the scoped-stop threshold (fewer than 10,000 searched series) was not triggered. Stored catalogue times in the reused fetch are float32-quantised (5.6 min), so within-visit order uses exposure number only and no absolute within-visit times are claimed. Series are same-visit/same-filter/same-detector sky clusters over the 4 repeats (0.5 arcsec cells merged within 0.5 arcsec), ensemble-corrected per repeat; searched series require all 4 repeats detected and no duplicate (9,659,328 of 11,500,138 series with >=3 detections; series-creating flares absent at baseline are not searched, stated). Flare screen (frozen): brightest repeat >=0.30 mag above the median of the other three at >=8 sigma (sigma from catalogue snr plus a 0.05 mag floor), other repeats quiescent (none brighter than baseline+0.15 mag in the brightening sense, range <=0.30 mag), peak sharpness in [0.3,1.3], not extended, peak snr >=10; headline tier additionally requires baseline 17-25.5 mag and nearest-neighbour distance >=1 arcsec. Pixel vetting (frozen cap: top 12 headline passers by z, plus top 4 inverted passers as mirrored controls): ranged Level-2 reads, apertures r=2/3/5 px with r=9-13 px annulus, same-exposure neighbour-template concentration, centroid within 1.5 px, aperture amplitude within a factor 0.3-3 of catalogue. Latent test (frozen): same-detector predecessor exposures within 2 px brighter than AB 17 (immediately preceding) or AB 15 (two back) fail; first-exposure-of-visit peaks get a stricter AB 19 predecessor rule.

- **Real versus controls.** Headline tier: real 1,097; inverted (dips, identical mirrored screen) 173; residual-shuffle control 2,247. An absolute-magnitude column shuffle gave 92,822 and was discarded as invalid (it mixes baselines of different-brightness sources; RULES Amendment A1, count retained in tables.txt). Peak-repeat distribution is uniform (329/316/306/300 across repeats 1-4, all tiers), with no first-exposure excess. Passers are mostly faint (baseline median 24.1 mag; 577 of 1,097 headline passers at 24-25.5 mag) with median catalogue amplitude 1.16 mag — an artefact-dominated population at catalogue level, consistent with the shuffle control exceeding the real count.
- **Pixel verdicts.** Of the top 12 headline passers by z (catalogue amplitudes 5.0-8.8 mag), 10 fail the concentration test: peak concentration ap_r2/ap_r5 = 0.86-1.00 against same-exposure neighbour templates of 0.55-0.87, i.e. single-pixel to few-pixel spikes (cosmic-ray-like) whose flux sits in the central pixel(s), whatever their catalogue significance. Two pass every frozen pixel criterion. The four inverted controls pass mirrored pixel criteria in 2 cases (series 10784015 F087 and 3751604 F129, the same sky position in two visits, are genuine PSF-shaped one-repeat dropouts in the images): pixel PASS is therefore necessary but not sufficient evidence of a flare, and candidacy wording is used throughout.
- **Hosts across the night.** For both candidates, the same sky position is detected quiescently in series in all eight filters across the whole 0.568 d (239 and 56 same-position series within 2 arcsec respectively, including the neighbouring source 1.43 arcsec from candidate 1); the brightening occurs in exactly one repeat of one visit. Counts and event rows are bundled in tables.txt (host_crossvisit.csv).

## UNKNOWN table

| series | RA deg | Dec deg | visit/filter/det/repeat | baseline mag | catalogue amp mag | pixel amp mag | concentration peak vs template | latent | Gaia DR4 5arcsec | SIMBAD 5arcsec | Skydex 5arcsec | class |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
{unk_table}

## Inferred

Two pixel-verified one-repeat brightenings in 9,659,328 searched series give an observed rate of about 2.1e-7 per series-visit at the frozen gates (95% Poisson range for 2 events roughly 0.3-7.2e-7), before dividing by pixel-stage efficiency (not injected, stated) and before the inverted-control caveat: mirrored pixel PASS on 2 of 4 dip controls means PSF-shaped one-repeat flux changes of catalogue-artefact origin exist in both directions, so the candidate rate is an upper envelope for true stellar flares in these pointings, not a measurement of the flare rate. Catalogue-stage injection recovery is {iname(0.5)} at 0.5 mag and {iname(1.0)} at 1.0 mag (0% at 0.3 mag: with the frozen 0.05 mag sigma floor, z>=8 at 0.30 mag is unreachable), so sensitivity is confined to brightenings of roughly >=0.5 mag on hosts bright enough for high snr. The dominant population result is negative: of 1,097 headline catalogue passers, the ten highest-significance examined at pixels are cosmic-ray-like single-pixel spikes, and both shuffle and inverted controls show the catalogue spike population is artefact-dominated at faint baselines.

## Confidence

Moderate that the two tabled events are real image brightenings at the catalogue positions in the peak repeats (aperture, centroid, concentration and latent criteria pass; hosts quiescent all night in all filters). Low-to-moderate that they are stellar flares rather than PSF-shaped artefacts of unknown origin: amplitudes of 5-7 mag in a single ~minute-scale repeat, with no Gaia/SIMBAD counterpart for the faint hosts and a 2/4 mirrored pass rate on dip controls, demand caution. High confidence in the population statements (counts, controls, injection recovery), which rest on the full 9.66M-series screen.

## Left out

- Series with fewer than 4 detections (1,840,810 series with 3 detections, plus single-detection sources): a flare that creates a detection absent at baseline is not searched here. Saturated-tier (baseline <17 mag) passers: 1, listed in tables, never headlined. Blend-tier passers (nearest neighbour <1 arcsec): 111 headline-baseline passers fail isolation and are counted, not pixel-vetted (cap). Pixel vetting beyond the frozen top-12-by-z cap: 1,085 headline passers were not pixel-examined; candidates with lower z but PSF-shaped profiles may exist among them. Flares longer than one repeat (isolation gate), flares in the ~100-min gaps between filter blocks, and any variability on >0.568 d timescales (program 1007 is a single night).

## Open questions

- Are the two candidates single-repeat stellar superflares on faint (22.5 and 21.6 mag) hosts, or PSF-shaped artefacts (e.g. charge-transfer or persistence structures below the frozen latent thresholds) that mimic the PSF at these wavelengths? A pixel-level re-screen of all 1,097 headline passers with the concentration test would measure the PSF-shaped fraction directly.
- What produces the genuine PSF-shaped one-repeat dropouts seen in the inverted controls at the same sky position in two visits (series 10784015/3751604)? That position merits a dedicated look (eclipsing, moving-object linkage, or detector effect).
"""
open(E+f"/{ID}.md","w").write(md)
print("wrote",E+f"/{ID}.md","unknown",len(U))
print("short len",len(short))
