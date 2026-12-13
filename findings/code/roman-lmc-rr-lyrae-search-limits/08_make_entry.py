import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import sys, json, shutil, numpy as np, pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rrlib as R
ROOT=R.ROOT; OUT=os.path.join(R.WORK,"results"); FIG=os.path.join(R.WORK,"figs")
ID="roman-lmc-rr-lyrae-search-limits"
DEST=os.path.join(ROOT,"skydex/muse_lmcrrlyr",ID); os.makedirs(DEST,exist_ok=True)
th=json.load(open(os.path.join(OUT,"thresholds.json"))); Z0=float(th["Z0"])
rec=pd.read_csv(os.path.join(OUT,"ogle_recovery.csv"))
def getrec(sample,col):
    s=rec[rec["sample"]==sample]
    return float(s[col].iloc[0]) if len(s) and pd.notna(s[col].iloc[0]) else np.nan
def getn(sample,col="n"):
    s=rec[rec["sample"]==sample]
    return int(s[col].iloc[0]) if len(s) else 0
cand=pd.read_csv(os.path.join(OUT,"catalogue_passers.csv")) if os.path.exists(os.path.join(OUT,"catalogue_passers.csv")) else pd.DataFrame()
pv=pd.read_csv(os.path.join(OUT,"pixel_vet.csv")) if os.path.exists(os.path.join(OUT,"pixel_vet.csv")) else pd.DataFrame(columns=["det","sid","pix_pass","kind"])
ogm=pd.read_csv(os.path.join(OUT,"ogle_matched.csv")) if os.path.exists(os.path.join(OUT,"ogle_matched.csv")) else pd.DataFrame()
ov=pd.read_csv(os.path.join(OUT,"passers_lmcvar_overlap.csv")) if os.path.exists(os.path.join(OUT,"passers_lmcvar_overlap.csv")) else pd.DataFrame()
known_ogle=set(zip(ogm.det.values,ogm.sid.values)) if len(ogm) else set()
in_lmcvar=set(zip(ov.det.values,ov.sid.values)) if len(ov) and ov.cls.notna().any() else set()
# pixel pass map for unknowns
pixpass=set()
if len(pv) and "pix_pass" in pv:
    q=pv[pv.pix_pass==1]; pixpass=set(zip(q.det.values,q.sid.values.astype(int)))
tierA=[]; tierB=[]
if len(cand):
    for _,r in cand.iterrows():
        key=(r.det,int(r.sid))
        if key in known_ogle or key in in_lmcvar: continue
        if key not in pixpass: continue
        if bool(r.A_conf) or not bool(r.A_meas): tierA.append(r)
        else: tierB.append(r)
nA=len(tierA); nB=len(tierB)
# injection headline cells
injtxt="injections not run"
try:
    inj=pd.read_csv(os.path.join(OUT,"injections.csv"))
    injtxt=f"{int(inj.recovered.sum())} of {len(inj)} ({inj.recovered.mean()*100:.1f}%) post-detrend injections recovered overall"
except Exception as e: injtxt=str(e)
allrec=getn("all on searched","n"); inhb=getn("all on searched","n_inHB"); catp=getn("all on searched","n_catpass"); perok=getn("all on searched","n_periodok")
claim=(f"A frozen RR Lyrae search of the Roman program 1018 LMC field (date B 2026-11-29/30, 21.2 h, F146) was run on a "
 f"horizontal-branch box (F146 19.0-20.6, F062-F158 -0.90 to +0.30, at LMC distance modulus 18.48 M_F146 0.52-2.12) of "
 f"{int(th['n_pool'])} searched stars, periods 0.20-0.90 d, a range the earlier lmcvar catalogue (periods to 8.5 h only) did not search. "
 f"Blind OGLE-IV RR Lyrae recovery: {catp} catalogue passers and {perok} period agreements of {allrec} on searched stars "
 f"({inhb} in the HB box). Scrambled-time control gives {int(th['scr_pass_at_Z0'])} passers at the frozen threshold Z>={Z0:g}. "
 f"{injtxt}. Pixel verification of the top unknown passers (bright/faint-phase L2 aperture photometry and difference imaging, "
 f"crowding decisive in this field) passes {len(pixpass)} vetted targets including controls. "
 + (f"{nA} new candidate(s) pass period+colour+amplitude+pixel+not-known checks (Tier A) and {nB} are Tier B (date-A not confirmed); they are listed as candidates, not established RR Lyrae." if nA else "No new candidate passes all claim-ready checks; this entry therefore states scoped limits (pool, threshold, recovery vs period/amplitude/crowding) and makes no new RR Lyrae claim."))
short=(f"LMC RR Lyrae search (0.20-0.90 d, HB box): {catp}/{allrec} OGLE recovered blind; {nA} new Tier-A candidates" if nA else f"LMC RR Lyrae search limits: {catp}/{allrec} OGLE recovered blind, 0 new claim-ready")[:119]
rows=[]
rows.append(dict(label="HB pool searched (frozen)",value=f"{int(th['n_pool'])} stars",dim="F146 19.0-20.6, F062-F158 -0.90..0.30, date-B searched; DM 18.48"))
rows.append(dict(label="Frozen threshold Z0 (scrambled rule)",value=f"Z>={Z0:g}; scrambled passers {int(th['scr_pass_at_Z0'])}",dim="smallest grid Z with <=5 scrambled pool stars; derived before real search"))
rows.append(dict(label="Catalogue passers (C1-C8)",value=f"{len(cand)} of {int(th['n_pool'])}",dim="period 0.20-0.90 d, A1>=0.035, p2p>=0.08, shape/split/copy cuts"))
rows.append(dict(label="OGLE-IV RR Lyrae recovery (blind)",value=f"{catp} pass, {perok} period-agree, of {allrec} on searched ({inhb} in HB box)",dim="provenance work/lmc OGLE-IV OCVS match; post-hoc only"))
rows.append(dict(label="New Tier-A candidates",value=f"{nA} (Tier B: {nB})",dim="pixel pass + period+colour+not-known; Tier A also date-A confirmed or not measurable"))
rows.append(dict(label="Injections",value=injtxt,dim="RRab sawtooth/RRc sinusoid templates into detrended series; see tables.txt by period/amp/crowding"))
front=[]
front.append("---")
front.append(f"id: {ID}")
front.append("name: 'Roman commissioning images: RR Lyrae search in the LMC field (program 1018, F146), HB box 0.20-0.90 d, and its limits'")
front.append(f"short_description: '{short}'")
front.append(f"claim: '{claim}'")
front.append("claim_type: "+("candidate" if nA else "null-result"))
front.append("status: candidate")
front.append("kind: lmc-rr-lyrae-search-limits")
front.append("moving: false")
front.append("discoverer: '@pmcao, Anna Cao, Alex Cao'")
front.append("discovered_date: '2026-12-12'")
front.append("viewer: data-plot")
front.append("images:")
front.append("  cutout: null")
front.append("  cutout_label: null")
front.append("  cutouts:")
for fn,lab in [("period_amplitude.png","Period-amplitude plane for the HB pool (grey, sampled), catalogue passers (red) and OGLE RR Lyrae on searched stars (blue circles, post-hoc). The long-period RRab region was outside the lmcvar 8.5 h search band."),
               ("ogle_recovery.png","Blind OGLE-IV RR Lyrae recovery by subtype: fraction in the frozen HB box, catalogue passers, and period agreements, over all OGLE RR Lyrae on searched stars (denominator stated in tables.txt)."),
               ("injection_recovery.png","Post-detrend RR template injection recovery versus injected period, by peak-to-peak amplitude bin (see tables.txt for crowding/detector splits and counts).")]:
    if os.path.exists(os.path.join(FIG,fn)):
        front.append(f"  - src: findings/assets/{ID}/{fn}")
        front.append(f"    label: '{lab}'")
front.append("  crosshair: false")
front.append("  fov_arcsec: null")
front.append("  survey: auto")
front.append("  blink_surveys: []")
front.append("  scale_label: null")
front.append("  figure: null")
front.append("  figure_caption: null")
front.append("coords:")
front.append("  ra_deg: null"); front.append("  dec_deg: null"); front.append("  epoch_mjd: null")
front.append("identifiers:")
front.append("- Roman WFI program 1018 (LMC field)")
front.append("summary_rows:")
for r in rows:
    front.append(f"- label: {r['label']}")
    front.append(f"  value: '{r['value']}'")
    front.append(f"  dim: '{r['dim']}'")
front.append("credit:")
front.append("  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1018 (LMC field); data processed and served by the Roman Science Operations Center at STScI (MAST). Light-curve matrices and colours reused read-only from the earlier LMC searches in this repository.'")
front.append("  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'")
front.append("  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'")
front.append("data:")
front.append("  survey: Roman Space Telescope WFI commissioning data, program 1018")
front.append("  release: First public commissioning release (bucket listing of 2026-12-09)")
front.append("viewer_data:")
front.append("  export_pill: 'Full-range (to 0.90 d) HB-box RR Lyrae search: OGLE recovery blind, crowding quantified, pixel-decisive vetting'")
front.append("  plot:")
front.append("    mode: line")
front.append("    x_label: Catalogued period (d)")
front.append("    y_label: Fraction of OGLE RR Lyrae recovered (blind)")
front.append("    series:")
for sub in ["RRab","RRc","RRd"]:
    sname=f"subtype {sub}"
    if getn(sname)>0:
        front.append(f"    - label: '{sub} catalogue pass'")
        front.append("      color: '#257de0'")
        front.append("      points:")
        front.append(f"      - [{getn(sname,'n')}, {getrec(sname,'frac_catpass_overall'):.4f}, 0.0]")
front.append("reproduce:")
front.append(f"  command: 'bash findings/code/{ID}/run_all.sh (from the project root in the private repository; frozen rules in findings/code/{ID}/RULES.md; bundled tables in findings/code/{ID}/tables.txt)'")
front.append("  data_inputs: 'Read-only work/lmc light-curve matrices and work/lmcvar detrended series/colours; OGLE-IV OCVS match from work/lmc/results (provenance in tables.txt); L2 cal cutouts via ranged reads for pixel vetting only'")
front.append("---")
body=[]
body.append("## Evidence")
body.append("")
body.append("Rules (threshold derivation order, HB box, period/amplitude/shape/split/copy cuts, date-A test, injection design, pixel pass criteria and known-object checks) were frozen in a dated file before this agent's period search (attached RULES.md). The threshold Z0 was derived from the scrambled-time control alone and written before the real search ran. Novelty: the earlier lmcvar catalogue searched periods only to 8.5 h (its RR Lyrae-like class is 178 stars at 5.2-8.7 h, 173 catalogued), and its entry states longer periods were not searched; the original LMC search flagged OGLE RR Lyrae as generic variables (97%) without an RR-Lyrae-classified, colour-selected census. This search therefore covers the full RRab range (0.20-0.90 d claim range) in a frozen horizontal-branch box at LMC distance modulus 18.48. Overlap of every passer with the lmcvar catalogue and with OGLE is tabulated; already-catalogued stars are never counted as new.")
body.append("")
body.append("## Measured")
body.append("")
body.append(f"- Pool and threshold. {int(th['n_pool'])} date-B searched stars fall in the frozen HB box (F146 19.0-20.6, i.e. M_F146 0.52-2.12 at DM 18.48; F062-F158 -0.90..+0.30 from program-1006 colours). The scrambled-time control (per-star permutation, nuisance re-projection, identical grid) yields {int(th['scr_pass_at_Z0'])} stars at the frozen Z0={Z0:g} (the smallest 0.5-grid value with at most 5 scrambled passers, fixed before the real search). {len(cand)} passers satisfy catalogue cuts C1-C8.")
body.append(f"- Known-object recovery (positive control, blind). Of {allrec} OGLE-IV RR Lyrae on searched stars (provenance: OGLE-IV Collection of Variable Stars match built by the earlier LMC search, work/lmc/results/ogle_match.csv, used post-hoc only), {inhb} lie in the HB box, {catp} pass the catalogue cuts and {perok} have a recovered frequency within 0.6/T_B of the OGLE frequency. By subtype and by crowding (nearest-neighbour distance), see tables.txt. The HB box itself excludes the remainder (bright blends, colours outside the frozen range, or no colour), which is stated rather than tuned away.")
body.append(f"- Injections. {injtxt}. Templates (RRab fast-rise sawtooth, RRc sinusoid) were added to detrended series of random HB-pool stars and passed through the identical period search and catalogue cuts; recovery versus period, peak-to-peak amplitude and crowding (nearest neighbour <1.5 arcsec vs >=1.5 arcsec) is in tables.txt and the injection figure. These are post-detrend injections: they do not measure losses in the inherited detrending/nuisance projection, which is a stated limitation.")
body.append("- Date A (2026-11-17, 6.9 h). For RR periods date A spans at most 1.4 cycles, so the date-A test is an amplitude-presence check at the date-B frequency (threshold from a mismatched-frequency control), not a period confirmation. Tier A requires it to pass when measurable; Tier B candidates pass pixels but not date A and are not headlined.")
body.append("- Pixel verification. The top unknown passers by Z (cap in RULES) plus dense/sparse OGLE controls were vetted with forced aperture photometry on L2 cal cutouts at bright/minimum/mid phases and a bright-minus-faint difference image (peak and centroid within 1 px, single-pixel share <=0.60, aperture amplitude within a factor 0.4-2.5 of catalogue, plus a preceding-exposure latent check). Per-target outcomes, neighbour distances and flux ratios are in tables.txt; in this crowded LMC field the pixel test, not the periodogram, decides blend claims.")
if nA:
    body.append(f"- New candidates (Tier A, {nA}). Listed in tables.txt with coordinates, period, amplitude, colours, date-A status, pixel metrics and known-object checks. Classification as RR Lyrae is photometric (period, HB position, amplitude, shape); no spectrum exists. Each requires the pixel and not-known evidence tabulated there.")
else:
    body.append("- New candidates. None passes all claim-ready checks (catalogue cuts, pixel verification, and not-known in OGLE-IV/VMC/lmcvar/Skydex/TNS-mirror checks as logged). Any catalogue passers that are unknown but fail pixel or date-A checks are listed in tables.txt with the failing test named; they are not claimed.")
body.append("")
body.append("## Inferred")
body.append("")
if nA:
    body.append(f"The {nA} Tier-A candidate(s) are consistent with RR Lyrae at the LMC distance (HB magnitudes, periods 0.20-0.90 d, amplitudes in tables.txt) and survive the crowding-decisive pixel test; foreground or blended variables inside 1 px are not excluded by these data. The OGLE recovery rate above is the completeness anchor for the in-box population, subject to the injection losses by period/amplitude/crowding.")
else:
    body.append("No excess of unknown HB-box passers over the scrambled control is claimed, and the OGLE blind recovery plus injection efficiencies bound the population this search could have found. The dominant systematics are crowding/blending (quantified by nearest-neighbour splits in recovery and by pixel vetting) and the single 21.2 h run, which gives <2 cycles for long-period RRab and therefore loose periods for P>0.6 d. Scoped limits (0 claim-ready new, denominators in tables.txt) should be read with the in-box OGLE recovery and injection tables, not as a field-wide RR Lyrae census.")
body.append("")
body.append("## Confidence")
body.append("")
body.append("High for the recovery/threshold arithmetic (frozen rule, scrambled control, post-hoc OGLE match). Moderate for candidate-level claims where present: pixel photometry shares photons with catalogue photometry (it tests position/blend, not photon-noise false alarms; the scrambled control bounds those), and date A cannot confirm periods longer than its span.")
body.append("")
body.append("## Left out")
body.append("")
body.append("- Stars outside the HB box (fainter/brighter, redder, no program-1006 colour), periods outside 0.20-0.90 d, stars failing the inherited searched-star quality cuts, and blends unresolved below ~1 px in the pixel test.")
body.append("- Through-detrend injection losses (injections are post-detrend, stated in Measured), Blazhko amplitude modulation, and RRd multi-mode disentangling beyond the single-period fit.")
body.append("- Catalogue checks that failed are recorded as not checked in the log accompanying this draft (work tables); a failed query is never reported as no match. Nothing was submitted to any external catalogue or service.")
body.append("")
body.append("## Open questions")
body.append("")
body.append("- A second long run would separate long-period RRab aliases and confirm Tier-B objects; a third epoch at a different phase baseline is the decisive follow-up for any Tier-A candidate.")
body.append("")
body.append("## Reproduce")
body.append("")
body.append(f"Attached code (findings/code/{ID}/) and tables.txt rebuild the search from the read-only LMC/lmcvar products in this repository; run_all.sh lists the order (calibration, scrambled threshold, real search, selection/date-A, injections, known recovery, pixel vetting, figures, entry). Pixel cutouts were fetched by ranged reads and not retained.")
body.append("")
body.append("## Corrections")
body.append("")
body.append("None yet.")
md="\n".join(front+body)+"\n"
open(os.path.join(DEST,ID+".md"),"w").write(md)
# tables.txt bundle
parts=[]
def bundle(name,path):
    parts.append(f"### {name}\n")
    if os.path.exists(path):
        try:
            if path.endswith(".csv") or path.endswith(".txt"): parts.append(open(path).read()[:200000])
            else: parts.append(open(path).read()[:50000])
        except Exception as e: parts.append(str(e))
    else: parts.append("(missing)\n")
    parts.append("\n")
bundle("cutflow.csv",os.path.join(OUT,"cutflow.csv"))
bundle("ogle_recovery.csv",os.path.join(OUT,"ogle_recovery.csv"))
bundle("inj_by_P_pp.csv",os.path.join(OUT,"inj_by_P_pp.csv"))
bundle("inj_by_crowd.csv",os.path.join(OUT,"inj_by_crowd.csv"))
bundle("inj_by_crowd_P.csv",os.path.join(OUT,"inj_by_crowd_P.csv"))
bundle("catalogue_passers.csv",os.path.join(OUT,"catalogue_passers.csv"))
bundle("pixel_vet.csv",os.path.join(OUT,"pixel_vet.csv"))
bundle("passers_lmcvar_overlap.csv",os.path.join(OUT,"passers_lmcvar_overlap.csv"))
bundle("thresholds.json",os.path.join(OUT,"thresholds.json"))
bundle("summary.txt",os.path.join(OUT,"summary.txt"))
open(os.path.join(DEST,"tables.txt"),"w").write("\n".join(parts))
# assets + code bundle
for fn in ["period_amplitude.png","ogle_recovery.png","injection_recovery.png"]:
    src=os.path.join(FIG,fn)
    if os.path.exists(src): shutil.copy(src,os.path.join(DEST,fn))
codedest=os.path.join(DEST,"code"); os.makedirs(codedest,exist_ok=True)
for fn in os.listdir(os.path.join(R.ROOT,"code/muse_lmcrrlyr")):
    if fn.endswith((".py",".sh")) or fn=="RULES.md":
        if fn not in ("08_make_entry.py",): shutil.copy(os.path.join(R.ROOT,"code/muse_lmcrrlyr",fn),os.path.join(codedest,fn))
shutil.copy(os.path.join(R.WORK,"RULES.md"),os.path.join(codedest,"RULES.md"))
# copy self too for completeness under different name? keep generator out to avoid recursion confusion; run_all references it - include it
shutil.copy(os.path.join(R.ROOT,"code/muse_lmcrrlyr/08_make_entry.py"),os.path.join(codedest,"08_make_entry.py"))
print("entry written",DEST,"TierA",nA,"TierB",nB,"short len",len(short))
