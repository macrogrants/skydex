import os, shutil
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Build Skydex draft entry + tables bundle for muse_lmcwr from result CSVs.
import pandas as pd
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcwr"
ID="roman-lmc-wolf-rayet-colour-census-limits"
OUT=f"{ROOT}/skydex/muse_lmcwr/{ID}"; os.makedirs(OUT,exist_ok=True)
ctl=pd.read_csv(f"{W}/control_counts.csv").set_index("tier")
mag=pd.read_csv(f"{W}/counts_by_mag.csv")
rec=pd.read_csv(f"{W}/recovery_counts.csv")
cont=pd.read_csv(f"{W}/contaminant_rates.csv")
disp=pd.read_csv(f"{W}/disposition.csv")
U=ctl.loc["U"]; S=ctl.loc["S"]
def maglines(tier):
    g=mag[mag.tier==tier]; out=[]
    for _,r in g.iterrows():
        out.append(f"- m_F158 {r.lo:.1f}-{r.hi:.1f}: parent {int(r.n_parent)}, blue {int(r.n_blue)}, box {int(r.n_box)}, both-unsat {r.frac_both_unsat:.3f}")
    return "\n".join(out)
def displines():
    out=[]
    for _,r in disp.iterrows():
        out.append(f"- ({r.ra:.5f},{r.dec:+.5f}) det1018 {r.det} sid {int(r.sid)} mF158 {r.m_f158:.2f} pixel_pass={r.pixel_pass} coverage={r.coverage} local={r.local_id} {r.local_otype} TAP={r.tap_ids} -> {r.disposition}")
    return "\n".join(out)
short="LMC WR colour census (1006 colours): 10 unsaturated box passers, shuffle 1326; bright WR tier saturated"
assert len(short)<=120, len(short)
claim=(f"A saturation-audited Wolf-Rayet colour census was measured in the Roman LMC field (program 1018, F146 only; colours from program 1006 visit 01001001 idx 047), with rules frozen on 2026-12-13 before any WR box was counted. "
f"The step-zero audit re-measures the lmcrgb saturation window: in common-valid stars the both-epoch unsaturated fraction is 0.000 in every 0.5-mag bin at F158 13.5-17.5, 0.035 at 17.5-18.0 and 0.929 at 18.0-18.5, while known WR stars are bright, so the WR regime is saturated. "
f"The unsaturated tail tier (Tier U: valid both dates, all-filter S/N cuts, sharpness 0.30-1.30, not extended, neighbour at least 1.2 arcsec, both-epoch saturated fraction at most 0.2, F158 18.0-23.0) contains {int(U.n_parent)} isolated sources, of which {int(U.n_box)} fall in the frozen WR box (F062-F158 at most -0.50, F087-F158 at most -0.30, F106-F158 at most -0.20, F158-F213 at least -0.40, F158-F184 at least -0.20, each IR colour at least 3 sigma above threshold). "
f"That count is far below its controls: shuffle x20 gives {U.shuffle_mean:.0f} +/- {U.shuffle_sd:.0f}, the -0.15 shift gives {int(U.shift_m015)} and the mirror gives {int(U.n_mirror)}, so there is no excess over the smooth locus tail and no unsaturated WR candidate is claimed. "
f"The saturated-inclusive diagnostic tier (Tier S, F158 13.0-23.0, no saturation cut) contains {int(S.n_parent)} sources and {int(S.n_box)} in the box, the bright bins being saturated in essentially every exposure; those counts are diagnostic only and no star is claimed from them. "
f"Positive control: SIMBAD WR* within 2 degrees (107 rows) matches the primary catalogue 0 times within 1 arcsec, and the single footprint WR star (HD 35517, WC4) has no clean catalogue colours in either matched flow (recovery 0 of 1 finite), so the box sensitivity to real WR stars is unmeasurable in these catalogues and colours alone never prove WR status. "
f"All 10 Tier U passers were pixel-checked where the 1006 pointing covers them and dispositioned against SIMBAD and the Skydex index; dispositions are in Evidence. This entry is a scoped census/limits measurement, distinct from the faint Be-proxy search in the same field (PR929).")
tmpl=open(f"{W}/entry_template.md").read() if os.path.exists(f"{W}/entry_template.md") else None
# template is written below as literal with tokens __X__
TEMPLATE = """---
id: __ID__
name: "Roman commissioning LMC field (1018/1006): Wolf-Rayet colour census and saturation limits"
short_description: "__SHORT__"
claim: "__CLAIM__"
claim_type: null-result
status: candidate
kind: lmc-wolf-rayet-colour-census-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  figure: findings/assets/__ID__/colour_colour.png
  figure_caption: "Tier U parent colour-colour plane (F062-F158 vs F158-F213, 120000-source sample): red rectangle is the frozen WR box projection, red dots are the 10 Tier U passers, crosses are known Be*/Em* controls matched in this field."
  cutouts:
  - src: findings/assets/__ID__/saturation_counts.png
    label: "Tier S parent counts per 0.5-mag bin (bars, log), WR-box counts (red) and measured both-unsaturated fraction (green, right axis). Below F158 18 the unsaturated fraction is ~0."
  - src: findings/assets/__ID__/funnel_controls.png
    label: "Real box count vs frozen controls (IR shifts, photospheric mirror, x20 shuffle with error bars) per tier, log scale. Real is far below shuffle and the -0.15 shift."
  - src: findings/assets/__ID__/pixel_montage.png
    label: "L2 cutouts (1006 pointing) in F158 (left) and F213 (right) for pixel-covered Tier U passers; red cross = catalogue position. Passers without 1006/047 coverage have no panel."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
- Roman WFI program 1006
summary_rows:
- label: "Matched sample (step-zero audit)"
  value: "1861129 date-B rows; 815526 common; 745251 common-valid; Tier U parent __NPU__; Tier S parent __NPS__"
  dim: "1018 is F146-only (865 exposures); colours are program-1006 (visit 01001001 idx 047) joined on date-B sid as in lmcrgb/lmcmira; per-star 1018 saturation fractions are the saturation proxy (1006 saturation not directly flagged)"
- label: "Saturation (measured)"
  value: "Both-unsaturated fraction 0.000 at F158 13.5-17.5, 0.035 at 17.5-18.0, 0.929 at 18.0-18.5, at least 0.99 at 18.5-20.0 (common-valid)"
  dim: "Saturation_by_m158.csv in tables bundle; the bright WR regime sits where this fraction is ~0, hence the two-tier scope"
- label: "Tier U box counts"
  value: "__NU__ of __NPU__ in frozen WR box; shuffle __SHU__; shift-0.15 __SHM015U__; mirror __NMIU__"
  dim: "Box: F062-F158<=-0.50, F087-F158<=-0.30, F106-F158<=-0.20, F158-F213>=-0.40, F158-F184>=-0.20, IR>=3sigma. No excess over controls; no candidate claimed."
- label: "Tier S diagnostic counts"
  value: "__NS__ of __NPS__ in box; bright bins saturated"
  dim: "Saturated-inclusive diagnostic counts only; fluxes unreliable where saturated, no star claimed or named from this tier"
- label: "WR positive control"
  value: "SIMBAD WR* r=2deg cone 107 rows; matched <1as: primary flow 0, lmcbe flow 1 (HD 35517, no finite colours); colour-finite recovery 0 of 1"
  dim: "SIMBAD otype for WR stars is WR*; the invalid value WR used by earlier cones is corrected here (BAT99 109 must-return control)"
- label: "Pixel + catalogue disposition (Tier U)"
  value: "__DISP_SUM__"
  dim: "All 10 Tier U passers pixel-checked where 1006/047 covers them (cap 60 not binding); per-passer SIMBAD/Skydex disposition in Evidence and tables"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1018 and 1006; data processed and served by the Roman Science Operations Center at STScI (MAST). Epoch colours and saturation fractions are from earlier LMC/LMC-variable products in this repository, used read-only."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Measurement only: saturation-audited WR colour census/limits; no new WR object claimed"
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order: step-zero audit, frozen-rule census with controls and WR positive control, pixel verification, catalogue disposition, figures and this entry, all from read-only earlier LMC products."
  data_inputs: "Read-only lmcmira/lmcrgb matched_all (1018 epoch means with per-star saturation fractions joined to 1006 eight-filter colours on date-B sid), read-only lmcbe 1006/047 sample and chosen pointing (positive-control footprint test and pixel coverage), SIMBAD TAP cones (NGC 6543 and BAT99 109 must-return controls), Skydex index match.py."
---

## Evidence

__EVIDENCE__
"""
evidence = f"""Program 1018 has 865 exposures, all F146 (217 on 2026-11-17 and 648 on 2026-11-29/30; 101345 L4 catalogues in F146 and none in any other filter), centred near (80.35,-69.56), so it provides no colour on its own. Colours come from program 1006 pointing visit 01001001 idx 047 as in the earlier Be-colour and RGB-census work in this field, joined on the date-B catalogue sid. Step zero (00_stepzero.py) was run before any WR box was counted: 1861129 date-B rows, 815526 positional common rows, 745251 common-valid. Saturation was measured per F158 bin rather than assumed: the both-epoch unsaturated fraction (each epoch saturated fraction at most 0.2, from the earlier long-trend products, read-only) is 0.000 in every bin from 13.5 to 17.5, 0.035 at 17.5-18.0, 0.929 at 18.0-18.5 and at least 0.99 at 18.5-20.0. Wolf-Rayet stars are bright blue sources with free-free wind excess, i.e. they live mostly below F158 18 where that fraction is ~0, which is why the scope is an unsaturated tail plus a saturated-inclusive diagnostic tier with no per-star claims in the saturated regime. The first step-zero run used the invalid SIMBAD otype WR (rejected by SIMBAD TAP); the BAT99 109 must-return control (WR*, WN5h) exposed this, the query was corrected to WR* and rerun before freezing - the same invalid value had been used in the earlier lmcbe/lmcpn cones, whose WR contaminant rates should be read with that caveat.

Rules were frozen in a dated file on 2026-12-13 before counting. Model colours (Planck f_nu at Roman pivots plus a nu^0.6 free-free wind component and an 800K dust variant) give pure hot photospheres F158-F213 -0.59..-0.65 and F158-F184 -0.30..-0.33, while wind fractions of 1-3x the photosphere at F158 move them to -0.28..-0.40 and about -0.15..-0.21 respectively; the frozen thresholds -0.40/-0.20 sit between the photosphere and wind models and were not tuned on field counts. Two post-freeze debug amendments are recorded in the rules file: a shuffle-permutation bug (real counts unchanged on rerun) and a pixel-detector mapping fix (1018 and 1006 detector numbers differ for the same sky position; criteria unchanged).

## Measured

- **Frozen tiers and box.** Tier U (unsaturated tail): {int(U.n_parent)} sources, {int(U.n_box)} in box. Tier S (diagnostic, no saturation cut, F158 13-23): {int(S.n_parent)} sources, {int(S.n_box)} in box. Per-mag Tier U counts:
{maglines("U")}
- Per-mag Tier S counts (diagnostic; bright bins saturated):
{maglines("S")}
- **Controls at the same cuts.** Tier U: real {int(U.n_box)}, shift+0.30 {int(U.shift_p030)}, shift+0.15 {int(U.shift_p015)}, shift-0.15 {int(U.shift_m015)}, shift-0.30 {int(U.shift_m030)}, mirror {int(U.n_mirror)}, shuffle x20 {U.shuffle_mean:.0f} +/- {U.shuffle_sd:.0f}, blue-pass locus beyond IR thresholds {int(U.locus_blue_beyond_ir)} of {int(U.n_blue)} blue-pass. Tier S: real {int(S.n_box)}, shift+0.30 {int(S.shift_p030)}, shift+0.15 {int(S.shift_p015)}, shift-0.15 {int(S.shift_m015)}, shift-0.30 {int(S.shift_m030)}, mirror {int(S.n_mirror)}, shuffle x20 {S.shuffle_mean:.0f} +/- {S.shuffle_sd:.0f}. The real count is far below the shuffle and the -0.15 shift in both tiers: the box selects a smooth locus tail with no excess, exactly as in the faint Be-proxy search (PR929) whose shuffle was 21301 +/- 126 against 1667 real. This census is distinct from that entry: PR929 used a faint unsaturated parent (F158>=17.5) with looser blue cuts as a Be-disk proxy, while this entry extends to the bright saturated WR regime as diagnostic counts plus a stricter-blue unsaturated tail, and tests WR stars directly as the positive control.
- **Positive control (known WR stars).** SIMBAD otype WR*, cone r=2.0 deg at (80.3867,-69.5657): 107 rows. HD 35517 (WC4+O, sep 0.218 deg from cone centre) is the only WR* within 0.45 deg; the next nearest are 0.45-0.52 deg away, outside the 1018 footprint. Matched within 1 arcsec: primary matched catalogue 0 of 107 (nearest row 7.5 arcsec from HD 35517 - the star is absent/fragmented in the 1018 search-star list); lmcbe 1006/047 sample inside the 1018 hull 1 of 107 (HD 35517 at 0.51 arcsec, whose nearest-row fluxes are fragmented with no F158/F213 flux and a wild F184 flux). Colour-finite recovery is therefore 0 of 1 and full-tier recovery 0 of 1 in both flows: saturation destroys the catalogue colours of the one footprint WR star, so box sensitivity to real WR stars is unmeasurable here rather than measured to be zero for a clean sample. Contaminant pass-through through the colour-only box (matched <1 arcsec, cone 0.45 deg): Be* 0/1 finite, Em* 6/15 finite, PN 1/12 finite, HII 0/2 finite - bright emission stars do occupy this box where their colours survive.
- **Pixel verification and disposition (Tier U, all 10; frozen cap 60 not binding).** L2 cutouts in F062/F146/F158/F184/F213 from the 1006 pointing, on the covering detector determined by sky position; five passers have no 1006/047 coverage (nearest sample row 33-194 arcsec away) and are recorded as pixel NOT CHECKED for coverage reasons, not as failures of the star. Adapted latent check (catalogued at SN>=5 in the earliest filter exposure on the covering detector) passes for the covered passers; the full same-detector predecessor-pixel latent test was NOT run. Per-passer disposition:
{displines()}
No passer is promoted to a WR candidate: the control counts already show no box excess, one covered passer has wild colours (F158-F184 +1.14, a likely mismatch/blend), and colours alone cannot prove WR status in any case.

## Inferred

The defensible result is a set of limits, not a WR sample. In the unsaturated window F158 18-23 the frozen WR box contains {int(U.n_box)} isolated catalogue sources ({int(U.n_box)}/{int(U.n_parent)}), two orders of magnitude below the matched-shuffle expectation, so the unsaturated tail contains no measurable WR population in these catalogues - consistent with real WR stars being bright and saturated. In the saturated tier the same box contains {int(S.n_box)} catalogue sources, of which the F158<18 subset is diagnostic only (both-unsaturated fraction ~0, fluxes unreliable, one footprint WR star fragmented in both matched flows). A reader must not convert either count into an LMC WR population without the stated saturation, coverage (five Tier U passers lack 1006/047 pixel coverage; the colour sample itself is the 1018 footprint), and box-degeneracy caveats, and must not read the lmcbe/lmcpn WR contaminant rates at face value (invalid SIMBAD otype in their cones).

## Confidence

High confidence in the audit numbers (direct counts: saturation fractions per mag bin, cut flow, real-vs-control counts, shuffle distribution) and in the zero colour-finite WR recovery (0 of 1 footprint WR star in two independent matched flows, with the fragmentation shown in the tables). Moderate confidence in the model-based threshold placement (Planck+wind grid spans the stated ranges; empirical Em* controls sit inside the box at 40% colour-pass). Low confidence in any purity reading of the 10 unsaturated passers, by design: controls exceed real counts by two orders of magnitude. Poisson errors on the smallest bins are available from the counts themselves; no other uncertainty is claimed.

## Left out

- Any per-star WR claim, including for the three bright saturated Tier S box sources and for HD 35517 itself (known WC4 star; its Roman catalogue colours are fragmented/saturated and no wing photometry was performed).
- The full same-detector predecessor-pixel latent test (adapted earliest-exposure catalogue check only, stated above); DESI/NED/Gaia per-passer queries beyond SIMBAD cones + Skydex index (not run).
- Sources failing common-valid, the isolated-source parent cuts (neighbour >=1.2 arcsec, sharpness, extension, per-filter S/N), or lacking 1006/047 pixel coverage: counted in the cut flow, not in tier denominators. The parent is an isolated-source subset of the field, so tier counts are not whole-field totals.
- F158 above 23.0 and any box variation after freezing (the per-mag tables let a reader apply other slices descriptively).
- Grism route: program-1028 LMC grism geometry failed frozen validation in earlier work (PR759); no dispersed-light data are used here.
"""
disp_sum = "; ".join(f"{k}:{v}" for k,v in disp.disposition.value_counts().to_dict().items())
vals=dict(__ID__=ID,__SHORT__=short,__CLAIM__=claim.replace(chr(34),""),
  __NPU__=str(int(U.n_parent)),__NPS__=str(int(S.n_parent)),__NU__=str(int(U.n_box)),__NS__=str(int(S.n_box)),
  __SHU__=f"{U.shuffle_mean:.0f}+/-{U.shuffle_sd:.0f}",__SHM015U__=str(int(U.shift_m015)),__NMIU__=str(int(U.n_mirror)),
  __DISP_SUM__=disp_sum.replace(chr(34),""),__EVIDENCE__=evidence)
txt=TEMPLATE
for k,v in vals.items(): txt=txt.replace(k,v)
md=txt
open(f"{OUT}/{ID}.md","w").write(md)
for f in ["colour_colour.png","saturation_counts.png","funnel_controls.png","pixel_montage.png"]:
    src=f"{W}/fig/{f}"
    if os.path.exists(src): shutil.copy(src,f"{OUT}/{f}")
# tables bundle
parts=[]
for fn in ["control_counts.csv","counts_by_mag.csv","recovery_counts.csv","contaminant_rates.csv","disposition.csv","disposition_S_aggregate.csv","pixel_checks.csv","passers_U.csv","passers_S.csv","saturation_by_m158.csv","model_colours.csv","wr_control_lmcbeflow.csv","simbad_wr_cone2.csv","skydex_matches.txt"]:
    p=f"{W}/{fn}"
    if os.path.exists(p): parts.append(f"### {fn}\n"+open(p).read())
open(f"{OUT}/tables.txt","w").write("\n".join(parts))
print("wrote entry",ID,"short len",len(short),flush=True)
print("disposition summary",disp_sum,flush=True)
