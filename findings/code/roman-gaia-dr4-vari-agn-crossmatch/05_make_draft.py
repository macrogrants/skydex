import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import glob, shutil
import pandas as pd, numpy as np
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); ID="roman-gaia-dr4-vari-agn-crossmatch"
CODE=os.path.join(ROOT,"code/muse_gaiadr4agnvar"); WORK=os.path.join(ROOT,"work/muse_gaiadr4agnvar")
SKY=os.path.join(ROOT,"skydex/muse_gaiadr4agnvar"); ATT=os.path.join(SKY,"attach"); os.makedirs(ATT,exist_ok=True)
def rd(p,default=""):
    try:
        with open(p) as f: return f.read()
    except Exception: return default
summary=rd(os.path.join(WORK,"summary.txt"),"summary.txt MISSING")
knownlog=rd(os.path.join(WORK,"known_log.txt"),"known_log.txt MISSING")
taplog=rd(os.path.join(WORK,"raw/tap_log.txt"),"tap_log MISSING")
A=pd.read_csv(os.path.join(WORK,"matched_all.csv"),dtype={"source_id":str}) if os.path.exists(os.path.join(WORK,"matched_all.csv")) else pd.DataFrame()
U=pd.read_csv(os.path.join(WORK,"unknowns_pre_simbad.csv"),dtype={"source_id":str}) if os.path.exists(os.path.join(WORK,"unknowns_pre_simbad.csv")) else pd.DataFrame()
K=pd.read_csv(os.path.join(WORK,"known_unknowns.csv"),dtype={"source_id":str}) if os.path.exists(os.path.join(WORK,"known_unknowns.csv")) else pd.DataFrame()
# merge disposition onto unknowns
if len(U) and len(K):
    U=U.merge(K[["source_id","field","simbad","simbad_sep","ned","ned_sep","disposition"]],on=["source_id","field"],how="left")
    U.to_csv(os.path.join(WORK,"unknowns_final.csv"),index=False)
# tables bundle
parts=[]
parts.append("### summary.txt\n"+summary)
parts.append("### known_log.txt\n"+knownlog)
parts.append("### raw/tap_log.txt\n"+taplog)
for fn in ("unknowns_final.csv","unknowns_pre_simbad.csv","matched_all.csv"):
    p=os.path.join(WORK,fn)
    if os.path.exists(p):
        parts.append("### %s (rows=%d bytes=%d)\n%s"%(fn,sum(1 for _ in open(p)),os.path.getsize(p),rd(p)))
# query cache manifest: every raw file name + rows
man=["### query cache manifest (work/muse_gaiadr4agnvar/raw/)"]
for p in sorted(glob.glob(os.path.join(WORK,"raw","*"))):
    sz=os.path.getsize(p); nr=""
    if p.endswith(".csv"):
        try: nr=" rows=%d"%(sum(1 for _ in open(p))-1)
        except Exception: pass
    man.append("%s bytes=%d%s"%(os.path.basename(p),sz,nr))
parts.append("\n".join(man))
with open(os.path.join(ATT,"tables_bundle.txt"),"w") as f: f.write("\n".join(parts)+"\n")
# attach code + rules + figs
for fn in sorted(os.listdir(CODE)):
    if fn.endswith(".py") or fn=="run_all.sh": shutil.copy(os.path.join(CODE,fn),os.path.join(ATT,fn))
shutil.copy(os.path.join(WORK,"RULES.md"),os.path.join(ATT,"RULES.md"))
for fn in sorted(os.listdir(os.path.join(WORK,"figs"))):
    if fn.endswith(".png"): shutil.copy(os.path.join(WORK,"figs",fn),os.path.join(ATT,fn))
staged=sorted(os.listdir(ATT))
def unk_lines():
    if not len(U): return "No UNKNOWN rows under the frozen definition (see summary.txt)."
    out=[]
    for _,r in U.iterrows():
        out.append("- %s %s prog=%s Gaia %s sep=%.2f\" phot_g=%s qso_var=%s nonqso_var=%s strong=%s probQ=%s Roman ra=%.6f dec=%+0.6f m158=%s c106_158=%s ext158=%s ndet158=%s epoch_var=%s SIMBAD=%s NED=%s DISPOSITION=%s"%(
            r.field,r.source_id,r.prog,r.source_id,float(r.sep_arcsec),("NA" if pd.isna(r.get("phot_g")) else "%.2f"%r.phot_g),
            ("NA" if pd.isna(r.get("qso_variability")) else "%.3f"%r.qso_variability),("NA" if pd.isna(r.get("non_qso_variability")) else "%.3f"%r.non_qso_variability),
            r.get("tier_strong",""),("NA" if pd.isna(r.get("prob_quasar")) else "%.3f"%r.prob_quasar),
            float(r.roman_ra),float(r.roman_dec),("NA" if pd.isna(r.get("m_f158")) else "%.2f"%r.m_f158),
            ("NA" if pd.isna(r.get("c106_158")) else "%.2f"%r.c106_158),("NA" if pd.isna(r.get("ext_f158")) else "%.2f"%r.ext_f158),
            ("NA" if pd.isna(r.get("ndet_f158")) else "%g"%r.ndet_f158),r.get("epoch_var_note",""),
            r.get("simbad","NOT CHECKED"),r.get("ned","NOT CHECKED"),r.get("disposition","NOT CHECKED")))
    return "\n".join(out)
n_unk=len(U); n_cand=int((U.disposition=="UNCATALOGUED-CANDIDATE").sum()) if len(U) and "disposition" in U else 0
files_yaml=[]
for fn in staged:
    if fn.endswith(".png"): path="findings/assets/%s/%s"%(ID,fn)
    else: path="findings/code/%s/%s"%(ID,fn)
    files_yaml.append('    - path: %s\n      label: "staged file %s"'%(path,fn))
entry_f=[]
entry_f.append("---")
entry_f.append('id: %s'%ID)
entry_f.append('name: "Gaia DR4 vari_agn variable-AGN sources cross-matched to Roman footprints (1049/1062/1084 + 1018 LMC cone)"')
entry_f.append('short_description: "DR4 vari_agn x Roman: recovery vs qsolocus/agnexpoch/dualagn + dispositioned unknown-objects table"')
entry_f.append("claim: 'Catalogue cross-identification only; no AGN is claimed by this search beyond DR4 gaiadr4.vari_agn table membership plus the frozen tiers in RULES.md (2026-12-13, before counts). vari_agn sources in the frozen boxes/cones (1084 PFAC 262-266/+72.5-73.7, 1049 COSMOS 149-153/+1.5-3.0, 1062 EDFS 57.5-60.5/-49.8--48.2, 1018 LMC cone 80.2826/-69.4822 r=0.65deg) are PM-propagated to 2026.8 and matched at 1.0 arcsec (1-2 arcsec ring separate) to on-disk Roman masters (highz masters 1062/1084, redcompact sample_1049, LMC ref catalogues 1018), with +60 arcsec shifted controls and a planted 20-point test per field. UNKNOWN-OBJECTS = (vari_agn_membership_score>=0.5 OR qso_variability>non_qso_variability) tier with a Roman counterpart outside qsolocus (PR931), agnexpoch and dualagn-pixel (PR1027) selections (Amendment A3), each dispositioned by fresh Harvard-SIMBAD/NED 10 arcsec cones (canaries logged). Headline counts, tiers, recoveries and every unknown verdict are in the attached tables_bundle.txt; figures fig_sky.png, fig_varscatter.png and fig_cmd.png are attached. Staged files: entry %s.md plus attach/ copies listed under reproduce.files (all code, RULES.md, tables_bundle.txt incl. the query-cache manifest naming every raw TAP cache, and the three PNG figures).'"%ID)
entry_f.append("claim_type: measurement")
entry_f.append("status: candidate")
entry_f.append("kind: gaia-dr4-vari-agn-crossmatch")
entry_f.append("moving: false")
entry_f.append('discoverer: "@pmcao, Anna Cao, Alex Cao"')
entry_f.append('discovered_date: "2026-12-13"')
entry_f.append("batch_count: 10")
entry_f.append("coords:")
entry_f.append("  ra_deg: null"); entry_f.append("  dec_deg: null"); entry_f.append("  epoch_mjd: null")
entry_f.append("credit:")
entry_f.append('  observed_by: "Nancy Grace Roman Space Telescope WFI commissioning programs 1084/1049/1062/1018 (parent products); ESA Gaia DR4 TAP (gaiadr4.vari_agn, gaiadr4.qso_candidates), read-only sequential queries"')
entry_f.append('  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"')
entry_f.append('  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"')
entry_f.append("data:")
entry_f.append("  survey: Roman commissioning + Gaia DR4")
entry_f.append("  release: First public Roman commissioning release; Gaia DR4 (2026-12)")
entry_f.append("images:")
entry_f.append("  cutouts: []")
entry_f.append("  figure: findings/assets/%s/fig_sky.png"%ID)
entry_f.append('  figure_caption: "Per-field sky positions of DR4 vari_agn sources: Roman-matched vs unmatched, UNKNOWNs ringed in red (see tables_bundle.txt for counts and shifted controls)."')
entry_f.append("reproduce:")
entry_f.append('  command: "sh findings/code/%s/run_all.sh"'%ID)
entry_f.append("  files:")
entry_f.extend(files_yaml)
entry_f.append('  data_inputs: "ESA Gaia DR4 TAP sequential read-only (UA sky-gaiadr4agnvar/1.0); on-disk Roman masters and parent catalogues read-only (qsolocus passers, agnexpoch targets/epochmeans, dualagn pixel members, activeast verdicts); Harvard SIMBAD and NED TAP cones for unknowns; Skydex match.py (no rebuild)"')
entry_f.append("viewer: figure")
entry_f.append("---")
entry_f.append("")
entry_f.append("## Headline: unknown-objects verdicts")
entry_f.append("")
entry_f.append("UNKNOWN-OBJECTS under the frozen definition as amended A3 (T_STRONG membership>=0.5 OR T_QSODOM + Roman match <=1 arcsec + outside qsolocus/agnexpoch/dualagn-pixel; QSODOM-only sub-tier n=1 in summary.txt): n=%d, of which UNCATED dispositioned UNCATALOGUED-CANDIDATE=%d (see per-row dispositions; KNOWN-* rows are catalogue cross-ids, not unknowns)."%(n_unk,n_cand))
entry_f.append("")
entry_f.append(unk_lines())
entry_f.append("")
entry_f.append("## Recovery, controls, tiers (counts frozen in RULES.md 2026-12-13)")
entry_f.append("")
entry_f.append("```")
entry_f.append(summary.strip())
entry_f.append("```")
entry_f.append("")
entry_f.append("## Disposition log (SIMBAD/NED canaries and cones)")
entry_f.append("")
entry_f.append("```")
entry_f.append(knownlog.strip()[:6000])
entry_f.append("```")
entry_f.append("")
entry_f.append("## Not checked / failed")
entry_f.append("")
entry_f.append("- Per-field TAP tiles that timed out are recorded in raw/tap_log.txt (in tables_bundle.txt) as NOT CHECKED for that tile; fields with no cache contribute no counts.")
entry_f.append("- Roman epoch variability is reported only where a ready per-epoch product exists (agnexpoch 1062); otherwise NOT CHECKED (see epoch_var_note per row). No pixel/latent test is run: no single-epoch claim is made and masters are multi-exposure stacks.")
entry_f.append("- activeast is the published-mover comae sample on disk (not variable AGN); it is checked and expected null. The variable-AGN deep-field product checked here is agnexpoch (1062).")
entry_f.append("- No redshift is measured; catalogue redshifts in disposition strings are provenance only.")
entry_f.append("")
with open(os.path.join(SKY,ID+".md"),"w") as f: f.write("\n".join(entry_f)+"\n")
print("entry written unknowns=%d uncatalogued=%d staged=%d"%(n_unk,n_cand,len(staged)))
for fn in staged: print(" ",fn,os.path.getsize(os.path.join(ATT,fn)))
