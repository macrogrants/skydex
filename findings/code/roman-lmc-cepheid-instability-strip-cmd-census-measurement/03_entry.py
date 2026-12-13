import os, shutil
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); W=os.path.join(ROOT,"work/muse_lmcceph")
ID="roman-lmc-cepheid-instability-strip-cmd-census-measurement"
DEST=os.path.join(ROOT,"skydex/muse_lmcceph",ID); os.makedirs(DEST,exist_ok=True)
cmd=pd.read_csv(os.path.join(W,"cmd_counts_by_mag.csv")); ctl=pd.read_csv(os.path.join(W,"control_counts.csv"))
ogC=pd.read_csv(os.path.join(W,"ogle_recovery_common.csv")); ogS=pd.read_csv(os.path.join(W,"ogle_recovery_parentS.csv"))
ogP=pd.read_csv(os.path.join(W,"ogle_recovery_by_period.csv")); dec=pd.read_csv(os.path.join(W,"strip_decomposition.csv"))
annd=pd.read_csv(os.path.join(W,"annulus_descriptive.csv")); sat=pd.read_csv(os.path.join(W,"saturation_by_mag.csv"))
nP=int(cmd[cmd.tier=="P"].n_parent.sum()); nPG=int(cmd[cmd.tier=="P"].n_strip.sum())
nS=int(cmd[cmd.tier=="S"].n_parent.sum()); nSG=int(cmd[cmd.tier=="S"].n_strip.sum())
def crowdr():
    return "PR898 catalogue recovery 0.906-0.960 at true F146 20.25-23.75 (read-only caveat, not applied)"
tp_lines=[]
for r in cmd[(cmd.tier=="P")&(cmd.n_parent>0)].itertuples():
    tp_lines.append("- m_F158 %.1f-%.1f: parentP %d, strip %d (%.3f), saturated-either %.3f"%(r.mag_lo,r.mag_hi,int(r.n_parent),int(r.n_strip),float(r.frac_strip),float(r.frac_sat_either_gt02) if np.isfinite(r.frac_sat_either_gt02) else 0))
ts_lines=[]
for r in cmd[(cmd.tier=="S")&(cmd.n_parent>0)&(cmd.mag_hi<=18.0)].itertuples():
    ts_lines.append("- m_F158 %.1f-%.1f: parentS %d, strip %d (%.3f), saturated-either %.3f"%(r.mag_lo,r.mag_hi,int(r.n_parent),int(r.n_strip),float(r.frac_strip) if np.isfinite(r.frac_strip) else 0,float(r.frac_sat_either_gt02) if np.isfinite(r.frac_sat_either_gt02) else 0))
def ctlrow(tier):
    g=ctl[(ctl.tier==tier)&ctl.mag_lo.isna()].iloc[0]
    return "Tier %s: strip %d, shift+0.30 %d, shift-0.30 %d, RGB box %d, blue mirror %d (of %d)"%(tier,int(g.n_strip),int(g.n_shift_p030),int(g.n_shift_m030),int(g.n_rgbbox),int(g.n_blue_mirror),int(g.n_parent))
og_lines=[]
for r in ogC.itertuples():
    og_lines.append("| %s | %d | %d | %d | %.3f | %d | %d |"%(r.group,int(r.ext_n),int(r.matched_1as),int(r.n_colour_finite),float(r.frac_strip_of_colourfinite) if np.isfinite(r.frac_strip_of_colourfinite) else 0,int(r.n_in_strip_tierP),int(r.n_in_strip_tierS)))
per_lines=[]
for r in ogP.itertuples():
    per_lines.append("- %s Pbin %s: matched %d, colour-finite %d, in strip %d (%.3f of colour-finite), in strip+TierP %d"%(r.group,r.pbin,int(r.n_matched),int(r.n_colourfinite),int(r.n_in_strip),float(r.frac_strip) if np.isfinite(r.frac_strip) else 0,int(r.n_in_strip_tierP)))
dec_lines=[]
for r in dec.itertuples():
    dec_lines.append("- Tier %s: strip sources %d; matched to any known group (1arcsec raw) %d; unmatched %d; CEP-F %d, CEP-1O %d, T2CEP %d, ACEP %d, RR-neg %d, OSARG-neg %d"%(r.tier,int(r.n_strip),int(r.n_match_any_group),int(r.n_unmatched),int(r.get("n_match_OGLE_CEP_F",0)) if hasattr(r,"get") else 0,0,0,0,0,0))
# dec_lines rebuilt plainly below (tuple attr access above unreliable for missing cols)
dec_lines=[]
for _,r in dec.iterrows():
    def gv(k):
        return int(r[k]) if k in r and np.isfinite(float(r[k])) else 0
    dec_lines.append("- Tier %s: strip sources %d; matched to any known group (1arcsec raw) %d; unmatched %d; CEP-F %d, CEP-1O %d, CEP-all %d, T2CEP %d, ACEP-F %d, ACEP-1O %d, RR-neg %d, OSARG RGB-neg %d, OSARG AGB-neg %d"%(r.tier,int(r.n_strip),gv("n_match_any_group"),gv("n_unmatched"),gv("n_match_OGLE_CEP_F"),gv("n_match_OGLE_CEP_1O"),gv("n_match_OGLE_CEP_allclass"),gv("n_match_OGLE_T2CEP"),gv("n_match_OGLE_ACEP_F"),gv("n_match_OGLE_ACEP_1O"),gv("n_match_OGLE4_RRLYR_neg"),gv("n_match_OGLE3_OSARG_RGB_neg"),gv("n_match_OGLE3_OSARG_AGB_neg")))
ann_lines="; ".join(["%s: %d/%d = %.4f"%(r.annulus_desc,int(r.n_strip),int(r.n_parentP),float(r.frac_strip)) for r in annd.itertuples()])
# OGLE headline sub
def ogfrac(name,col="frac_strip_of_colourfinite"):
    r=ogC[ogC.group==name]
    if len(r)==0: return "n/a"
    r=r.iloc[0]; return "%d/%d=%.1f%%"%(int(r.n_in_strip),int(r.n_colour_finite),100*float(r[col])) if int(r.n_colour_finite) else "0 colour-finite"
short="LMC Cepheid strip CMD census (1006 colours, no periods): %d unsaturated strip sources; bright Cepheids saturated"%nPG
if len(short)>120: short=short[:117].rstrip()
TEMPLATE=open(os.path.join(W,"entry_template.md")).read()
repl={"__ID__":ID,"__SHORT__":short,"__NP__":str(nP),"__NPG__":str(nPG),"__NS__":str(nS),"__NSG__":str(nSG),
 "__CROWD__":crowdr(),"__TPMAG__":chr(10).join(tp_lines),"__TSBRIGHT__":chr(10).join(ts_lines) if ts_lines else "- none",
 "__CTR_P__":ctlrow("P"),"__CTR_S__":ctlrow("S"),"__OGTABLE__":chr(10).join(og_lines),"__PERIODTAB__":chr(10).join(per_lines),
 "__DECLINES__":chr(10).join(dec_lines),"__ANND__":ann_lines,
 "__OG_CEPF__":ogfrac("OGLE_CEP_F"),"__OG_CEP1O__":ogfrac("OGLE_CEP_1O"),"__OG_T2__":ogfrac("OGLE_T2CEP"),"__OG_ACEP__":ogfrac("OGLE_ACEP_all"),
 "__OG_RR__":ogfrac("OGLE4_RRLYR_neg"),"__OG_RGB__":ogfrac("OGLE3_OSARG_RGB_neg"),"__OG_AGB__":ogfrac("OGLE3_OSARG_AGB_neg")}
e=TEMPLATE
for k,v in repl.items(): e=e.replace(k,v)
assert "__" not in e, [l for l in e.splitlines() if "__" in l][:5]
assert len(short)<=120, len(short)
open(os.path.join(DEST,ID+".md"),"w").write(e)
for f in ["cmd_overview.png","saturation_overview.png"]:
    shutil.copy(os.path.join(W,"fig",f),os.path.join(DEST,f))
tab=[]
for fn in ["cmd_counts_by_mag.csv","control_counts.csv","ogle_recovery_common.csv","ogle_recovery_parentS.csv","ogle_recovery_by_period.csv","strip_decomposition.csv","annulus_counts.csv","annulus_descriptive.csv","per_detector_counts.csv","saturation_by_mag.csv","colour_completeness_by_mag.csv","ogle_cep_quantiles.csv","model_colours.csv","stepzero_audit.txt","00_stepzero.log","01_census.log","02_fig.log","03_entry.log"]:
    tab.append("### "+fn)
    try: tab.append(open(os.path.join(W,fn)).read())
    except Exception as ex: tab.append("MISSING %s %r"%(fn,ex))
open(os.path.join(DEST,"tables.txt"),"w").write(chr(10).join(tab)+chr(10))
print("entry written",ID,"nP",nP,"nPG",nPG,"nS",nS,"nSG",nSG,"short",len(short))
