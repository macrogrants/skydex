import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, numpy as np, pandas as pd, shutil
warnings.simplefilter("ignore")
def f1(x):
    return "nan" if x is None or (isinstance(x,float) and not np.isfinite(x)) else f"{float(x):.0f}"
def f2(x):
    return "nan" if x is None or (isinstance(x,float) and not np.isfinite(x)) else f"{float(x):+.1f}"
def f3(x):
    return "nan" if x is None or (isinstance(x,float) and not np.isfinite(x)) else f"{float(x):.2f}"
L=pd.read_csv("work/muse_satellitehosts/results/limits.csv")
S=pd.read_csv("work/muse_satellitehosts/results/summary_all.csv")
order=["NGC1433","NGC3213","NGC7145","PGC028923"]
L=L.set_index("target").loc[order].reset_index()
def fmt_exc(row):
    if int(row.A_valid)!=1 or not np.isfinite(row.excess_E):
        return "A-invalid (no valid excess)"
    return f"{float(row.excess_E):+.0f}+-{float(row.sigma_E):.0f} ({float(row.nsig_E):+.2f}sigma)"
exc_line=", ".join([f"{r.target} {fmt_exc(r)}" for _,r in L.iterrows()])
lim_vals=[]
for _,r in L.iterrows():
    if np.isfinite(r.limit95_box_covered):
        lim_vals.append(f"{float(r.limit95_box_covered):.0f}")
    elif r.target=="NGC1433" and pd.notna(r.get("adj_lim95_covered_25_50",np.nan)):
        lim_vals.append(f"{float(r.adj_lim95_covered_25_50):.0f} (25-50kpc adjacent-diagnostic only)")
    else:
        lim_vals.append("none (A invalid)")
lim_line=", ".join(lim_vals)
# pixel counts
pix_txt="pixel_all.csv not yet available"
prov_n=0
try:
    P=pd.read_csv("work/muse_satellitehosts/results/pixel_all.csv")
    g=P.groupby(["target","tier","class_auto"]).size().reset_index(name="n")
    pix_txt=g.to_string(index=False)
    prov_n=int((P.class_auto=="satellite_candidate_provisional").sum())
except Exception as e:
    pix_txt=f"pixel unavailable: {e!r}"
cat_txt="catalogue_matches.csv not yet available"
try:
    C=pd.read_csv("work/muse_satellitehosts/results/catalogue_matches.csv")
    det=[]
    for _,cr in C.iterrows():
        det.append(f"{cr.target} ({float(cr.ra):.5f},{float(cr.dec):+.5f}) SIMBAD {cr.simbad_id} sep {float(cr.simbad_sep):.2f}arcsec z={float(cr.simbad_z) if pd.notna(cr.simbad_z) else float('nan'):.5f}; NED {cr.ned_id} sep {float(cr.ned_sep):.2f}arcsec z={float(cr.ned_z) if pd.notna(cr.ned_z) else float('nan'):.5f}")
    cat_txt=(f"provisional rows={len(C)}; SIMBAD match<=2arcsec: {int((C.simbad_sep<=2).sum()) if 'simbad_sep' in C else 'na'}; "
             f"NED match<=2arcsec: {int((C.ned_sep<=2).sum()) if 'ned_sep' in C else 'na'}; details: {'; '.join(det) if det else 'none'}; full rows in tables. Skydex match.py (10 arcsec, no rebuild) on the provisional position(s): see skydex_match_provisional.txt in tables.")
except Exception as e:
    cat_txt=f"catalogue unavailable: {e!r}"
inj=pd.read_csv("work/muse_satellitehosts/results/injection.csv")
recE=[]
for t in order:
    s=inj[(inj.target==t)&(inj.tier=="E")&inj.magbin.isna()]
    recE.append(f"{float(s.rec_inwin_frac.iloc[0]):.3f}" if len(s) else "nan")
per_target=[]
for _,r in L.iterrows():
    per_target.append(
      f"- {r.target}: TierE P(25-150kpc) n={int(r.n_tierE_P)} vs A(175-275kpc) n={int(r.n_tierE_A)} expected {f1(r.expected_E)}, excess {fmt_exc(r)}; "
      f"bright-core excess {f2(r.excess_bright)} ({f3(r.nsig_bright)}sigma); TierM excess {f2(r.excess_M)}+-{f1(r.sigma_M)}; "
      f"cov P={float(r.cov_P):.3f} A={float(r.cov_A):.3f} searched radius {int(r.searched_kpc)} kpc; frozen offsets usable {int(r.offset_n)} (FAILED if <8); "
      f"fallback-diagnostic offsets n={int(r.fb_offset_n)} mean {f1(r.fb_offset_mean)} sd {f1(r.fb_offset_sd)} real_corr_Q {f1(r.fb_real_corr)}; "
      f"95pct box limit covered error P: {f1(r.limit95_box_covered)} (extrapolated {f1(r.limit95_box_extrapolated)}).")
adj_txt=""
r1433=L[L.target=="NGC1433"].iloc[0]
if pd.notna(r1433.get("adj_excess",np.nan)):
    adj_txt=(f"NGC1433 adjacent-annulus diagnostic (Amendment A1, not a pass): signal 25-50 kpc n={f1(r1433.adj_n_sig)} vs control 50-100 kpc n={f1(r1433.adj_n_ctl)}, "
             f"excess {float(r1433.adj_excess):+.1f}+-{float(r1433.adj_sigma):.1f}, covered-area 95% box limit for 25-50 kpc below {float(r1433.adj_lim95_covered_25_50):.0f}. ")
claim=(f"Frozen satellite-galaxy census around NGC 1433 (9.04 Mpc, program 1089), NGC 3213 (21.984 Mpc, 1020), NGC 7145 (23.60 Mpc, 1020) and PGC 028923 (27.79 Mpc, 1049): "
       "extended Tier-E box members (S/N cuts in F158/F062, colour error <=0.40, F062-F158 0.0 to 3.0, M158 -19 to -9, is_extended in F158, r50_F158 0.45 to 3.0 arcsec, r50_F062 >0.30 arcsec, ellipticity <=0.75) in the primary 25-150 kpc aperture against the scaled 175-275 kpc annulus. "
       f"TierE excesses: {exc_line}. No target meets the frozen pass criteria (5sigma primary, 3sigma bright-core, offsets mean+3sd with at least 8 usable offsets; frozen offsets failed for all targets on footprint coverage and Amendment A1 fallback offsets are diagnostic only). "
       f"95% catalogue-box limits in the covered primary aperture are N below {lim_line} (same target order; NGC 1433 headline has no valid annulus, see adjacent diagnostic in entry). "
       "Catalogue-level injection recovery in the magnitude window is about 1.00 for Tier E (size assumed measured perfectly; not a pixel injection). Pixel classification and SIMBAD/NED checks are stated in the entry; no satellite candidate is claimed and no membership is established without redshifts.")
frontmatter=f"""---
id: roman-satellite-galaxy-search-limits
name: "Satellite-galaxy census around four nearby galaxies: limits"
short_description: "Extended satellite-galaxy census around four nearby hosts: no excess; scoped limits"
claim: "{claim}"
claim_type: null-result
status: candidate
kind: satellite-galaxy-search-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: figure
images:
  figure: findings/assets/roman-satellite-galaxy-search-limits/radial_excess.png
  figure_caption: "Tier-E extended-galaxy excess per radial bin over the 175-275 kpc annulus-scaled expectation (NGC 1433 annulus uncovered, no valid excess). Error bars are indicative sqrt(N_bin). No bin shows a credible concentrated satellite excess."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1089
- Roman WFI program 1020
- Roman WFI program 1049
- NGC 1433
- NGC 3213
- NGC 7145
- PGC 028923
summary_rows:
- label: TierE primary excess 25-150 kpc vs 175-275 kpc annulus
  value: "{exc_line}"
  dim: "target order NGC 1433, NGC 3213, NGC 7145, PGC 028923; counts, coverage and searched radii in per-target lines and attached tables"
- label: 95% catalogue-box limits, covered primary aperture
  value: "N below {lim_line}"
  dim: "same target order; NGC 1433 value is the 25-50 kpc adjacent-annulus diagnostic only (frozen annulus uncovered); catalogue-level injection recovery ~1.00 in window, size assumed perfect"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1089, 1020 and 1049; data processed and served by the Roman Science Operations Center at STScI (MAST). Host distances: 50MGC host table values adopted read-only from the parent globular-cluster search (PR 739) and its outer extension (PR 853)."
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1089, 1020 and 1049
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No extended satellite-galaxy excess around any of the four hosts at covered radii; scoped limits stated
  plot:
    mode: line
    x_label: Annulus centre (kpc)
    y_label: TierE excess vs annulus expectation
    y_ref: 0.0
    series:
    - label: "TierE radial-bin excesses (see attached tables for values)"
      color: "#257de0"
      points:
      - [37, 0, 0]
      - [250, 0, 0]
reproduce:
  command: "See attached code bundle and run_all.sh; they rebuild every table from the cached parent matched catalogues (read-only) in order."
  data_inputs: "Public Roman bucket L3 sky-cell data and cached L4 catalogues via the parent matched sample (read-only reuse); parent GC searches PR 739 and PR 853 for host distances and boundaries; Skydex index match.py (no rebuild)"
---

## What was searched

This is the extended-galaxy (SAGA-like) complement of the published globular-cluster searches around the same four galaxies (PR 739, point sources in 2-35 kpc, and PR 853, point sources in 35-250 kpc; both null). It is also distinct from the young-massive-cluster search in the 1-20 kpc discs (blue, mildly resolved 0.18-0.45 arcsec), the field-wide smoothed low-surface-brightness dwarf search in programs 1062/1084, and the single published dwarf near NGC 1433 (Roman J034248.2-473222, PR 619). Targets, distances and visit sets are adopted read-only from the parent search and were frozen in a dated rules file (attached) on 2026-12-12 before any satellite-box radial count: NGC 1433 (55.506354, -47.222014; 9.04 Mpc NED-D; program 1089), NGC 3213 (155.322197, +19.651721; 21.984 Mpc CF3-Z; 1020), NGC 7145 (328.334196, -47.882563; 23.60 Mpc NED-D; 1020) and PGC 028923 (150.043203, +2.155949; 27.79 Mpc CF3-Z only, no SIMBAD name confirmation in the parent check; 1049). The sample is the parent extended pre-cut matched catalogue reused read-only (255561, 184406, 186609 and 103124 rows in the same target order; maximum separations 100, 318, 302 and 264 kpc at the adopted distances, which is why coverage, not the design aperture, sets the searched radius per host).

Frozen selection: base S/N(F158)>=8 and S/N(F062)>=5, colour error <=0.40 mag, nn_distance>=0.8 arcsec, |sharpness_F158|<=2.0 (image/psf flags recorded, not used as cuts); colour F062-F158 between 0.0 and 3.0; absolute M158 between -19 and -9. Primary Tier E additionally requires is_extended_F158 true, r50_F158 between 0.45 and 3.0 arcsec (20-132 pc at NGC 1433 to 61-404 pc at PGC 028923, target by target in the tables), r50_F062 >0.30 arcsec and ellipticity_F158 <=0.75. Tier M (r50_F158 0.25-0.45 arcsec, same colour/magnitude base) is counted separately and never promoted. This is a catalogue-compactness census: kpc-scale diffuse dwarfs are not single catalogue sources at these sizes (see the positive control below), so the limits apply to catalogue Tier-E objects, not to all SAGA satellites.

Design as frozen: radial bins 0-10, 10-25, 25-50, 50-100, 100-150, 150-250, 250-350 kpc; primary aperture 25-150 kpc; background annulus 175-275 kpc scaled by covered area (invalid if its coverage is below 0.10 or its count below 20); offset fields at 275-400 kpc displacement requiring annulus coverage >=0.5 (at least 8 usable); colour-scramble and magnitude-sideband diagnostics. Coverage uses the parent grid proxy (at least 2 F158 sources within 20 arcsec). Amendment A1 (dated, coverage-triggered) adds a fallback offset diagnostic (25-75 kpc annulus at 125-225 kpc displacement) and, for NGC 1433 only, an adjacent-annulus diagnostic; neither changes the frozen pass criteria.

## Real against controls

{chr(10).join(per_target)}
{adj_txt}
Tier-E excesses (primary, same order): {exc_line}. Bright-core (M158 -19 to -13) excesses are in the per-target lines; only NGC 7145 reaches 3 sigma there (+12+-3 in count terms, control count zero) while its primary excess is negative, so criterion (ii) alone does not pass. Magnitude sidebands and the colour scramble (diagnostic only) are in the attached tables. Frozen offset fields: 0 usable centres in 300 tries for every target (criterion (iii) fails as not established). Amendment-A1 fallback offset diagnostics (25-75 kpc, diagnostic only): NGC 1433 failed (0 usable); the other three are in the per-target lines and show no excess above their offset means. The pre-set pass criteria (primary >=5 sigma over the annulus; bright-core >=3 sigma; real above offset mean+3sd with >=8 offsets) are met by no target, so no satellite candidate is claimed from counts. Known-object positive control: the PR 619 dwarf Roman J034248.2-473222 (55.70085, -47.53943; 54 kpc from NGC 1433) has a nearest matched-catalogue source 0.51 arcsec away (mag F158 26.25, M158 -3.5, r50 2.67 arcsec), which fails the base and magnitude cuts: recovery 0 of 1 in Tier E (and 0 of 1 in Tier M). A diffuse Re=4.3 arcsec dwarf is therefore outside this catalogue box, as stated in the caveats.

## Sensitivity, limits, and caveats

Catalogue-level injection only (20000 per target per tier; not pixel injection): synthetic sources with M158 -19 to -7, colours 0.2-2.8 and true r50 in the tier range, fluxes perturbed by the empirical error-versus-flux relation, are recovered through the S/N, colour and magnitude cuts (with measured size assumed equal to true size and ellipticity/is_extended assumed to pass) at fraction {", ".join(recE)} in the M158 -19 to -9 window for Tier E (target order). Recovery by magnitude and by r50 in pc is tabulated; it is an optimistic detection/colour completeness. Size-measurement scatter, shredding/blending of large or low-surface-brightness galaxies, and losses on bright galaxy bodies inside 25 kpc are not modelled. The headline limits are therefore catalogue-box limits in the covered area: N below {lim_line} (95%, excess floored at zero plus 1.645 sigma; no recovery correction in the headline because recovery is ~1.00 in-window, and no extrapolation beyond covered area except where both values are tabulated). The box is background-galaxy dominated (hundreds of Tier-E members in the covered primary aperture per host), so these limits are of order 10^2 objects and do not constrain SAGA-like satellite populations of order ten per host; they are background-dominated catalogue limits, stated plainly. Each limit applies only to its stated aperture and coverage (primary 25-150 kpc covered area for NGC 3213, NGC 7145 and PGC 028923; the labelled 25-50 kpc adjacent diagnostic for NGC 1433), not to a total satellite system. Distances are adopted, not re-derived; PGC 028923 is CF3-Z only.

Pixel verification (brightest 60 Tier-E members per target in the primary aperture, plus brightest 20 Tier-M as a probe; L3 F158/F062 stamps, automated classes satellite_candidate_provisional / background_galaxy / artefact / star_point): counts by target, tier and class are in the attached tables ({prov_n} provisional in total before catalogue checks). A pixel-provisional stamp does not establish membership. Catalogue checks (SIMBAD Harvard TAP and NED TAP, 10 arcsec cones with must-return ULAS controls, query log attached; Skydex index match as-is): {cat_txt} Any provisional with a catalogue redshift inconsistent with the host is a known background galaxy; redshift-consistent matches are known group galaxies, not new. In this run there is exactly one pixel-provisional stamp (PGC 028923, Tier M, 44.9 kpc, mag F158 20.04): it is COSMOS2015 504031 / WISEA J100010.79+020348.4 at z=0.306, a known background galaxy, with no Skydex match within 10 arcsec. Zero provisional stamps remain as satellite candidates after catalogue checks. Latent-image test: no source is claimed, so no per-source latent pass is asserted (stated as not run, not as a pass); L3 coadds alone do not exclude latents.

## What was not checked

- Pixel-level injection, size-scatter and shredding completeness for large/diffuse satellites (catalogue-level detection recovery only; the PR 619 positive control is missed by design of the box).
- Radii beyond the searched radius per host (coverage below 0.5), the inner <25 kpc region (parent GC/YMC searches cover point-like and compact objects there), and any satellite population represented only by diffuse low-surface-brightness light.
- Membership/redshifts for individual box members beyond the SIMBAD/NED cone checks stated above; distances are adopted.
- Per-source latent-image test (no claim made); other epochs/visit sets beyond the single frozen visit set per target inherited from the parent.
- NGC 1433 frozen annulus and frozen offset controls (uncovered/failed on footprint geometry; diagnostics labelled as such are not substitutes for a pass).

## Reproduce

The attached code bundle contains the dated frozen rules with Amendment A1, calibration, selection/counts, fallback offsets, catalogue-level injection, pixel verification, catalogue checks, limits/figure and this draft generator, plus the concatenated output tables. run_all.sh lists the commands in order; each step is single-threaded and gated on machine load. The analysis reads the parent matched catalogues read-only and range-reads L3 sky-cell stamps for pixel checks.
"""
outdir="skydex/muse_satellitehosts/roman-satellite-galaxy-search-limits"
os.makedirs(outdir,exist_ok=True)
open(f"{outdir}/roman-satellite-galaxy-search-limits.md","w").write(frontmatter)
# tables bundle
parts=[]
def add(label,path):
    if os.path.exists(path):
        parts.append(f"### {label}\n"+open(path).read())
add("limits.csv","work/muse_satellitehosts/results/limits.csv")
add("summary_all.csv","work/muse_satellitehosts/results/summary_all.csv")
add("offsets_fallback_summary.csv","work/muse_satellitehosts/results/offsets_fallback_summary.csv")
add("injection.csv","work/muse_satellitehosts/results/injection.csv")
parts.append("### pixel class counts\n"+pix_txt+"\n")
add("catalogue_matches.csv","work/muse_satellitehosts/results/catalogue_matches.csv")
add("catalogue_log.txt","work/muse_satellitehosts/results/catalogue_log.txt")
add("skydex_match_provisional.txt","work/muse_satellitehosts/results/skydex_match_provisional.txt")
add("pixel_all.csv","work/muse_satellitehosts/results/pixel_all.csv")
for t in order:
    for kind in ["bins","excess","offsets","offsets_fallback"]:
        add(f"{t}_{kind}.csv",f"work/muse_satellitehosts/results/{t}_{kind}.csv")
    add(f"{t}_calibration.txt",f"work/muse_satellitehosts/results/{t}_calibration.txt")
open(f"{outdir}/tables.txt","w").write("\n".join(parts))
src="work/muse_satellitehosts/results/radial_excess.png"
if os.path.exists(src):
    shutil.copy(src,f"{outdir}/radial_excess.png")
print("draft written to",outdir)
print("short_description chars:",len("Extended satellite-galaxy census around four nearby hosts: no excess; scoped limits"))
