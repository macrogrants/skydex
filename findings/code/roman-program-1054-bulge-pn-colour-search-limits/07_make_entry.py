import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Generate Skydex draft entry from measured outputs. Verdict branch follows the
# frozen claim rule (RULES sec.5); expected branch is scoped no-go limits.
import numpy as np, pandas as pd, collections, json
ROOT="the project root"; W=f"{ROOT}/work/muse_bulgepn"
S="skydex/muse_bulgepn/roman-program-1054-bulge-pn-colour-search-limits"
os.makedirs(S,exist_ok=True)
def rd(n):
    try: return pd.read_csv(f"{W}/{n}")
    except Exception: return pd.DataFrame()
C=rd("control_counts.csv"); R=rd("recovery_counts.csv"); ST=rd("simbad_matched_staged.csv")
PX=rd("pixel_checks.csv"); D=rd("disposition.csv"); LOC=rd("locus_percentiles.csv")
summ=json.load(open(f"{W}/select_summary.json")) if os.path.exists(f"{W}/select_summary.json") else {}
def cc(sub,k):
    r=C[(C.subfield==sub)&(C.control==k)]; return float(r.n.iloc[0]) if len(r) else np.nan
def rec(sub,ot):
    r=R[(R.subfield==sub)&(R.otype==ot)]; return r.iloc[0] if len(r) else None
def staged(r):
    if r is None: return "n/a"
    return f"{int(r.n_pass_box)}/{int(r.n_matched_loose)} loose-matched ({int(r.n_pass_box)}/{int(r.n_in_boxsample)} in box sample)"
# distinct PN across subfields (an object can appear in >1 subfield)
pn_distinct="n/a"; pn_any="n/a"
if len(ST):
    p=ST[ST.otype=="PN"]; g=p.groupby("main_id").agg(m=("matched_loose","max"),ps=("pass_box","max"))
    pn_distinct=f"{int(g.ps.sum())}/{int(g.m.sum())}"; pn_any=f"{int(g.m.sum())}/{p.main_id.nunique()}"
pix_txt=f"{int(PX.pixel_pass.sum())}/{len(PX)}" if len(PX) else "0/0"
lat_txt=f"{int(PX.latent_pass.sum())}/{len(PX)}" if len(PX) and "latent_pass" in PX.columns else "n/a"
disp_counts=collections.Counter(D.disposition) if len(D) else collections.Counter()
disp_txt="; ".join(f"{k} {v}" for k,v in sorted(disp_counts.items())) or "n/a"
# claim rule per subfield
excess_info={}
for sub in ("P1","P2","P3"):
    real=cc(sub,"real"); m15=np.nanmean([cc(sub,"shift_+0.15"),cc(sub,"shift_-0.15")])
    sig=(real-m15)/np.sqrt(m15) if m15>0 else 0.0
    ratio=real/m15 if m15>0 else 0.0
    unmatched_pix=int(((D.subfield==sub)&(D.disposition=="unmatched pixel-pass (not promoted)")).sum()) if len(D) else 0
    excess_info[sub]=dict(real=real,mean15=m15,sig=sig,ratio=ratio,unmatched_pix=unmatched_pix,
                          passes=bool(sig>=3 and ratio>=1.5 and unmatched_pix>0))
claim_subs=[s for s,v in excess_info.items() if v["passes"]]
print("excess",excess_info,"claim_subs",claim_subs,flush=True)
def n0(x): return f"{x:.0f}" if np.isfinite(x) else "n/a"
subtxt="; ".join([f"{s}: loose {summ.get(s,{}).get(chr(108)+chr(111)+chr(111)+chr(115)+chr(101),chr(63))}, parent {n0(cc(s,chr(112)+chr(97)+chr(114)+chr(101)+chr(110)+chr(116)+chr(95)+chr(110)))}, real box rows {int(cc(s,chr(114)+chr(101)+chr(97)+chr(108)))}, shifts +0.30/+0.15/-0.15/-0.30 = {n0(cc(s,chr(115)+chr(104)+chr(105)+chr(102)+chr(116)+chr(95)+chr(43)+chr(48)+chr(46)+chr(51)+chr(48)))}/{n0(cc(s,chr(115)+chr(104)+chr(105)+chr(102)+chr(116)+chr(95)+chr(43)+chr(48)+chr(46)+chr(49)+chr(53)))}/{n0(cc(s,chr(115)+chr(104)+chr(105)+chr(102)+chr(116)+chr(95)+chr(45)+chr(48)+chr(46)+chr(49)+chr(53)))}/{n0(cc(s,chr(115)+chr(104)+chr(105)+chr(102)+chr(116)+chr(95)+chr(45)+chr(48)+chr(46)+chr(51)+chr(48)))}, shuffle {cc(s,chr(115)+chr(104)+chr(117)+chr(102)+chr(102)+chr(108)+chr(101)+chr(95)+chr(109)+chr(101)+chr(97)+chr(110)):.0f}+/-{cc(s,chr(115)+chr(104)+chr(117)+chr(102)+chr(102)+chr(108)+chr(101)+chr(95)+chr(115)+chr(100)):.0f}, PN {staged(rec(s,chr(80)+chr(78)))}" for s in ("P1","P2","P3")])
tot_loose=sum(summ.get(s,{}).get("loose",0) for s in ("P1","P2","P3")); tot_par=sum(summ.get(s,{}).get("parent",0) for s in ("P1","P2","P3"))
claim_type="null-result" if not claim_subs else "candidate"
if not claim_subs:
    claim=(f"A catalogue-colour search for planetary-nebula (PN) candidates in the Roman bulge field of view "
     f"(program 1054; on-disk multi-filter subfields only: Oct-12 F106/F129/F158 trio, F062/F184 pairs and F087/F213 pairs) "
     f"finds no subfield passing the frozen excess rule: {subtxt}. "
     f"Known-PN recovery through the identical frozen boxes (headline): distinct SIMBAD PN pass in any subfield {pn_distinct} "
     f"(loose-matched in any subfield {pn_any} of the 160 PN in the footprint box sample; per-subfield staged denominators in the tables). "
     f"Contaminant staged pass counts (HII/Be*/Em*) are likewise zero in every subfield (loose-matched denominators in the attached recovery table), "
     f"so the boxes isolate neither PNe nor contaminants; the passers are blue-tail locus sources. Pixel verification: {pix_txt} pass (frozen cap 48 deduped passers, round-robin); "
     f"adapted latent check {lat_txt}. Disposition of {len(D)} deduped passers: {disp_txt}. "
     f"Roman WFI has no narrowband filter, and bulge extinction (Av of order several to >10 mag a few degrees from the Galactic "
     f"centre, shifting F106-F158 by ~0.14 mag and F062-F184 by ~0.58 mag per unit Av) moves true bulge-distance PNe redward "
     f"through the reddened stellar locus; the same broad-colour signature is produced by HII regions, Be/Em* stars, WR stars and "
     f"crowded-field blends. With known-PN recovery at these levels and shifted-box counts bracketing the real counts in every subfield, "
     f"broad-band colours cannot isolate bulge PNe in this release; no new PN candidate is claimed.")
else:
    claim=(f"A catalogue-colour search for planetary-nebula (PN) candidates in the Roman bulge field (program 1054, on-disk "
     f"subfields) passes the frozen excess rule in subfields {chr(44).join(claim_subs)}: {subtxt}. "
     f"Distinct SIMBAD PN pass in any subfield {pn_distinct}. Pixel verification {pix_txt} pass. Unmatched pixel-pass passers in "
     f"claiming subfields are candidates only (not confirmed PNe); see disposition table for per-source checks.")
sd="1054 bulge PN colour search: known-PN recovery near zero in frozen boxes; no candidates"
assert len(sd)<=120, len(sd)
md=f"""---
id: roman-program-1054-bulge-pn-colour-search-limits
name: "Roman program 1054 bulge field: planetary-nebula colour search in multi-filter subfields, and its limits"
short_description: "{sd}"
claim: "{claim}"
claim_type: {claim_type}
status: candidate
kind: bulge-pn-colour-search-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-program-1054-bulge-pn-colour-search-limits/colour_mag.webp
    label: "Attached figure colour_mag.webp"
  - src: findings/assets/roman-program-1054-bulge-pn-colour-search-limits/funnel_controls.webp
    label: "Attached figure funnel_controls.webp"
  - src: findings/assets/roman-program-1054-bulge-pn-colour-search-limits/recovery_staged.webp
    label: "Attached figure recovery_staged.webp"
  - src: findings/assets/roman-program-1054-bulge-pn-colour-search-limits/pixel_montage.webp
    label: "Attached figure pixel_montage.webp (L2 reference-filter cutouts for top pixel-checked passers; red cross = catalogue position)"
  crosshair: false
  fov_arcsec: 6.1
  survey: auto
  figure: findings/assets/roman-program-1054-bulge-pn-colour-search-limits/funnel_controls.webp
  figure_caption: "Frozen-box counts per subfield: real passers against shifted-box and shuffled controls (log scale)"
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1054
summary_rows:
- label: Searched (loose / parent rows)
  value: "{tot_loose:,} / {tot_par:,}"
  dim: "On-disk co-pointed subfields P1 Oct-12 trio (7 det pointings), P2 F062/F184 (954 pairs), P3 F087/F213 (756 pairs); other Oct-12 exposures not on disk and excluded"
- label: Real box rows vs controls
  value: "see claim"
  dim: "Per-subfield real, shifted (+/-0.15/+/-0.30 mag) and shuffle x20 counts in tables"
- label: Known-PN recovery (headline)
  value: "distinct PN pass any subfield {pn_distinct}"
  dim: "SIMBAD PN in footprint box (160); staged denominators per subfield in tables; HII/Be*/Em* contaminant rates identical box"
- label: Pixel verification
  value: "{pix_txt}"
  dim: "L2 cal cutouts in all subfield filters (cap 48 deduped); adapted latent check {lat_txt}"
- label: Known-object checks
  value: "see tables"
  dim: "SIMBAD box-sample disposition per deduped passer with +60 arcsec shifted control; Skydex index on pixel subset; unmatched means unmatched in that box sample"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1054 (bulge time-series field); data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard TAP)."
data:
  survey: Roman Space Telescope WFI commissioning data, program 1054
  release: First public commissioning release
notes: |
  Attached: dated frozen rules (2026-12-13) including the step-zero audit of which 1054 filters/co-pointings exist on disk, PN model colours over an Av grid, control and staged-recovery tables, per-passer disposition and pixel table (tables_bundle.txt), scripts, and figures. Distinct from muse_lmcpn (PR 946, LMC PNe via program-1006 colours, recovery 0/12) and from the 1054 variable-recovery census (PR 908); the on-disk subfields overlap muse_wdbulge (WD CMD search, different class/box).
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the matched subfield samples from the on-disk 1054 catalogues, the frozen-box controls and recovery, pixel verification and tables."
  data_inputs: "Program 1054 on-disk per-detector catalogues (work/bulge/cat, read-only), SIMBAD Harvard TAP box query 2026-12-13, ranged L2 cal cutouts for pixel-checked passers only"
---
"""
body=f"""# Roman program 1054 bulge field: planetary-nebula colour search and its limits

## What was searched
{claim}

## Step-zero finding (scope, stated plainly)
Program 1054 is not single-filter. Per-date exposure counts include F106/F129/F158 on 2026-10-12 (84 each), F062/F184 on Oct 7-8 and Oct 19-20, and F087/F213 on Sep 15/16/30. Only part of that is on disk: F062/F184 pairs are complete on disk (954 detector pointings, index-poly matched <2 arcsec, same detector, median time gap 0.10 d), F087/F213 pairs are complete (756 pointings, median gap 0.05 d), but the Oct-12 trio exists on disk for only 7 detector pointings per filter (visit segment 1018); the other 77 exposures per filter were not downloaded (recorded limit, no bulk downloads). F146 catalogues on disk are scattered (112 detector files, no complete co-pointed subset) and are not used. Crowding is extreme: single-exposure F184 wfi01 has 80,334 catalogue sources and median nearest-neighbour distance is 0.74-1.78 arcsec depending on filter. Pooled counts over overlapping mosaic pointings are catalogue-row counts (the same sky source can appear in several pointings); passers are deduped to distinct positions (<1 arcsec) for pixel verification and disposition.

## Extinction degeneracy (why a bulge PN box is expected to fail, stated before counting)
Roman WFI has no narrowband filter. PN lines fall in broad bands ([OIII]/H-alpha in F062, [SIII] in F087, HeI/Pa-gamma in F106, Pa-beta in F129, Br-gamma in F213), diluted across 200-400 nm widths. Model colours (hot 30-150 kK central star + lines + free-free + dust; frozen grid in the tables) are very blue unreddened (e.g. T=50 kK lines-mod: F106-F158=-0.68, F062-F184=-1.90 at Av=0), but reddening adds about 0.14 mag per unit Av to F106-F158, 0.58 to F062-F184 and 0.30 to F087-F213. At Av=4 the same model is at -0.14/+0.38/-0.13; at Av=10 at +0.66/+3.81/+1.67. Bulge sightlines a few degrees from the Galactic centre have Av of order several to >10 mag with strong small-scale variation, so an absolute blue box selects only foreground/low-extinction PNe (Av<~3 for the F106 cut, Av<~2 for F062-F184), while bulge-distance PNe are shifted redward through the reddened stellar locus. The identical broad-colour signature is produced by HII regions, Be/Em* emission stars, WR stars, YSOs, compact galaxies and blends.

## Frozen selection and controls
Thresholds were frozen in a dated rules file (attached) after the step-zero audit and model colours, and before any survivor was counted: P1 F106-F158<=-0.40 and F129-F158<=-0.15; P2 F062-F184<=-0.90; P3 F087-F213<=-0.90; parent S/N>=10 in reference and primary-blue filters (P1 F129>=8), sharpness_ref in [0.2,1.6] (no extended cut), 17.5<=m_ref<=25, nearest neighbour >=0.8 arcsec, 0.3 arcsec matching. Controls with identical cuts: thresholds shifted by +/-0.15 and +/-0.30 mag, 20 magnitude-bin shuffles (seed 20261213), locus fractions, and SIMBAD HII/Be*/Em* staged pass rates through the identical boxes. Per-subfield numbers: {subtxt}. For the single-colour subfields P2/P3 the frozen within-magnitude-bin shuffle is permutation-invariant and reproduces the real count exactly (dated Amendment A1 in the attached rules); the shifted boxes are the operative controls there. For P1 the two-colour shuffle (4.6+-1.5) lies below the real count (20) because F106-F158 and F129-F158 are correlated along the locus, but the +-0.15 shifted mean (18.5) brackets the real count, so the claim rule fails in P1 as in the other subfields.

## Known-object recovery (headline deliverable)
Distinct SIMBAD PN passing in any subfield: {pn_distinct} (loose-matched in any subfield {pn_any} of the 160 PN in the SIMBAD footprint box sample; the remainder are not separated even at the loose S/N>=3 catalogue stage in these subfields, or have no counterpart within 1 arcsec in this crowded field). Per-subfield staged denominators (in box sample -> loose-matched <1 arcsec -> in parent -> pass box) and the measured colours/magnitudes of loose-matched known PNe are in the attached tables; several matched positions land on neighbouring sources, which is itself part of the crowding failure. Contaminant pass counts for HII, Be* and Em* through the identical boxes are tabulated alongside; they are zero in every subfield just as the PN counts are, so colour alone isolates neither class.

## Pixel verification, latent check, and disposition
Pixel verification (frozen cap 48 deduped passers, round-robin across subfields by colour significance; L2 cal ranged cutouts in every subfield filter: peak S/N>=5 in central 7x7 px within 3 px of centre): {pix_txt} pass. Adapted latent (persistence) check: {lat_txt} pass — for each filter exposure, the preceding on-disk exposure on the same detector was searched within 6 px in catalogue pixel coordinates and 1.2e-4 of the brightest predecessor flux required to be <20% of the passer flux; the full same-detector predecessor L2 pixel read was not run and is recorded as not checked. Disposition of all {len(D)} deduped passers: {disp_txt}. Skydex index (match.py, 10 arcsec) was run on the pixel-checked subset and a +60 arcsec Dec-shifted SIMBAD control was computed; rows are in the tables. Unmatched pixel-passers are reported as such and never promoted to PN on colours alone.

## Boundaries and not checked
Distinct from muse_lmcpn (PR 946: LMC PNe via program-1006 eight-filter colours, known-PN full recovery 0/12, real 125 vs shuffle 2983+-46 — this is the bulge/1054 field with different subfields and far heavier extinction), from the 1054 OGLE/VSX variable-recovery census (PR 908, time-series variables, not PN colours), and from muse_wdbulge (WD CMD locus on overlapping on-disk subfields, different class and box). Not checked / limits: the 77 Oct-12 exposures per filter not on disk (P1 is 7 pointings only); no F146 colour; no narrowband; Gaia/DESI/NED per-passer checks not run (disposition is against the SIMBAD box sample PN/HII/Be*/Em* only, stated per source); full predecessor-pixel L2 latent read not run. A passer is a candidate proxy, not a confirmed PN.

## Reproduce
The attached code bundle contains the step-zero audit and PN model-colour grid, the SIMBAD box query (NGC 6543 must-return control passed), the on-disk matched-subfield builder, the frozen-box selection with shifted/shuffle controls and staged recovery, pixel verification with the adapted latent check, disposition, figures, entry generator and tables bundle. run_all.sh lists the commands in order; every number in the entry is in the attached tables bundle.
"""
open(f"{S}/roman-program-1054-bulge-pn-colour-search-limits.md","w").write(md+body)
print("entry written, claim_type",claim_type,"short_description chars:",len(sd))
