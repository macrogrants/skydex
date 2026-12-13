import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# DR4 x Roman LMC matching per frozen RULES.md (2026-12-13T05:14Z). Catalogue-level only.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from matplotlib.path import Path
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4varlmc"); RAW=os.path.join(W,"raw"); RES=os.path.join(W,"results")
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def wilson(k,n):
    if n==0: return (np.nan,np.nan)
    z=1.959964; ph=k/n; d=1+z*z/n; c=(ph+z*z/(2*n))/d; h=z*np.sqrt(ph*(1-ph)/n+z*z/(4*n*n))/d
    return (max(0.0,c-h),min(1.0,c+h))
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
def load(name):
    f=os.path.join(RAW,name+".csv")
    if not os.path.exists(f): p("MISSING (not queried/failed): "+name); return None
    df=pd.read_csv(f)
    nd=int(df.source_id.duplicated().sum()) if "source_id" in df.columns else 0
    df=df.drop_duplicates("source_id",keep="first")
    p("%s rows=%d dedup_dropped=%d"%(name,len(df),nd)); return df
summ=load("dr4_vari_summary"); clas=load("dr4_classifier")
tabs={}
for nm,key in [("dr4_vari_rrlyrae","rrlyrae"),("dr4_vari_cepheid","cepheid"),("dr4_vari_eclipsing_binary","eclipsing_binary"),("dr4_vari_short_timescale","short_timescale"),("dr4_vari_long_period_variable","long_period_variable"),("dr4_vari_rotation_modulation","rotation_modulation")]:
    tabs[key]=load(nm)
# union base astrometry: prefer vari_summary, fill from any table
frames=[]
if summ is not None: frames.append(summ)
for k,df in tabs.items():
    if df is not None: frames.append(df[[c for c in ["source_id","ra","dec","ref_epoch","pmra","pmdec","phot_g_mean_mag","bp_rp","ruwe"] if c in df.columns]])
base=pd.concat(frames,ignore_index=True).groupby("source_id").first().reset_index()
p("union DR4 sources=%d"%len(base))
for k,df in tabs.items():
    s=set(df.source_id.astype(str)) if df is not None else set()
    base["in_"+k]=base.source_id.astype(str).isin(s)
if summ is not None:
    sm=summ.set_index("source_id")
    for c in ["range_mag_g_fov","trimmed_range_mag_g_fov","median_mag_g_fov","num_selected_g_fov"]+[c for c in summ.columns if c.startswith("in_vari_")]:
        base[c]=base.source_id.map(sm[c]) if c in sm.columns else np.nan
if clas is not None:
    cm=clas.set_index("source_id")
    base["classifier"]=base.source_id.map(cm["classifier_best_class_name"]) if "classifier_best_class_name" in cm.columns else np.nan
    base["classifier_prob"]=base.source_id.map(cm["classifier_best_class_prob"]) if "classifier_best_class_prob" in cm.columns else np.nan
# periods precedence frozen
def getmap(df,col):
    if df is None or col not in df.columns: return {}
    return dict(zip(df.source_id.astype(str),pd.to_numeric(df[col],errors="coerce")))
def per_from(key,cols):
    out={}
    for c,inv in cols:
        m=getmap(tabs.get(key),c)
        for sid,v in m.items():
            if sid not in out and np.isfinite(v) and v!=0: out[sid]=v
    return out
per_rr={}; 
for sid in [str(x) for x in base.source_id]:
    pass
rrpf=getmap(tabs.get("rrlyrae"),"pf"); rrp1=getmap(tabs.get("rrlyrae"),"p1_o")
cepf=getmap(tabs.get("cepheid"),"pf"); cepp1=getmap(tabs.get("cepheid"),"p1_o")
ecf=getmap(tabs.get("eclipsing_binary"),"frequency"); stf=getmap(tabs.get("short_timescale"),"frequency")
lpm=getmap(tabs.get("long_period_variable"),"model_phot_frequency"); rotp=getmap(tabs.get("rotation_modulation"),"best_rotation_period")
period=[]; psrc=[]
for sid0 in base.source_id:
    sid=str(sid0); val=np.nan; src=""
    for v,s in [(rrpf.get(sid,np.nan),"rr_pf"),(rrp1.get(sid,np.nan),"rr_p1o"),(cepf.get(sid,np.nan),"cep_pf"),(cepp1.get(sid,np.nan),"cep_p1o")]:
        if np.isfinite(v) and v!=0: val=v; src=s; break
    if not np.isfinite(val):
        for v,s in [(ecf.get(sid,np.nan),"ecl_1/f"),(stf.get(sid,np.nan),"short_1/f"),(lpm.get(sid,np.nan),"lpv_1/f")]:
            if np.isfinite(v) and v!=0: val=1.0/v; src=s; break
    if not np.isfinite(val):
        v=rotp.get(sid,np.nan)
        if np.isfinite(v) and v!=0: val=v; src="rot"
    period.append(val); psrc.append(src)
base["period_d"]=period; base["period_src"]=psrc
if tabs.get("rrlyrae") is not None and "best_classification" in tabs["rrlyrae"].columns:
    m=dict(zip(tabs["rrlyrae"].source_id.astype(str),tabs["rrlyrae"].best_classification.astype(str)))
    base["rr_best_classification"]=base.source_id.astype(str).map(m)
if tabs.get("cepheid") is not None:
    for c in ["type_best_classification","mode_best_classification"]:
        if c in tabs["cepheid"].columns:
            m=dict(zip(tabs["cepheid"].source_id.astype(str),tabs["cepheid"][c].astype(str)))
            base[c]=base.source_id.astype(str).map(m)
# propagation per-row ref_epoch to 2026.91
pmok=np.isfinite(base.ra.values)&np.isfinite(base.dec.values)&np.isfinite(base.pmra.values)&np.isfinite(base.pmdec.values)
ref=np.where(np.isfinite(base.ref_epoch.values) if "ref_epoch" in base else False, base.ref_epoch.values, 2016.0)
p("pmok=%d/%d ref_epoch unique(first counts)=%s"%(pmok.sum(),len(base),pd.Series(ref).value_counts().head(8).to_dict()))
dt=2026.91-ref; cosd=np.cos(np.radians(base.dec.values))
ra_p=base.ra.values+np.where(pmok, base.pmra.values*dt/3600000.0/np.where(cosd==0,np.nan,cosd), 0.0)
dec_p=base.dec.values+np.where(pmok, base.pmdec.values*dt/3600000.0, 0.0)
base["ra_prop"]=np.where(pmok,ra_p,base.ra.values); base["dec_prop"]=np.where(pmok,dec_p,base.dec.values)
base["pmok"]=pmok; base["ref_epoch_used"]=ref
# footprint hull
cen=open(os.path.join(RES,"footprint_centre.txt")).read().split(); ra0,dec0=float(cen[0]),float(cen[1]); cos0=np.cos(np.radians(dec0))
hull=np.load(os.path.join(RES,"footprint_hull_proj.npy")); path=Path(hull)
proj=np.c_[(base.ra_prop.values-ra0)*cos0, base.dec_prop.values-dec0]
base["in_hull"]=path.contains_points(proj)&np.isfinite(base.ra_prop.values)
p("in_hull=%d of %d (pmok %d)"%(int(base.in_hull.sum()),len(base),int((base.in_hull&pmok).sum())))
# Roman
df=pd.read_parquet(os.path.join(ROOT,"work/muse_lmcrgb/matched_all.parquet"))
common=df["common"].values.astype(bool); valid=common&(df.n1.values>=150)&(df.n2.values>=450)
finite=np.isfinite(df.m_f106.values)&np.isfinite(df.m_f129.values)&np.isfinite(df.m_f158.values)
sn10=(df.sn_f106.values>=10)&(df.sn_f129.values>=10)&(df.sn_f158.values>=10)
sharpok=(df.sharp.values>=0.35)&(df.sharp.values<=1.10)
parentS=valid&finite&sn10&sharpok; satok=(df.sat1.values<=0.2)&(df.sat2.values<=0.2)
parentP=parentS&satok&(df.m_f158.values>=18.0)&(df.m_f158.values<=23.0)
hb=(df.mean1018.values>=19.0)&(df.mean1018.values<=20.6)&(df.c062_158.values>=-0.90)&(df.c062_158.values<=0.30)
strip=(df.c106_158.values>=-0.45)&(df.c106_158.values<=0.10)&(df.c129_158.values>=-0.28)&(df.c129_158.values<=0.06)
for nm,m in [("common",common),("valid",valid),("parentS",parentS),("parentP",parentP),("hb",hb),("strip",strip)]:
    df["f_"+nm]=m
tree_all=cKDTree(unit(df.ra.values,df.dec.values))
CHORD03=2*np.sin(np.radians(0.3/3600)/2); CHORD1=2*np.sin(np.radians(1.0/3600)/2)
def match_all(ra,dec):
    d,j=tree_all.query(unit(ra,dec),distance_upper_bound=CHORD1)
    return d,j
d,j=match_all(base.ra_prop.values,base.dec_prop.values)
sep_as=d*206265.0
base["sep_any_as"]=sep_as; base["roman_idx"]=j
m03=np.isfinite(sep_as)&(sep_as<=0.3)
p("matched any-row <=0.3as=%d <=1as=%d"%(int(m03.sum()),int(np.isfinite(sep_as).sum())))
def flagof(col):
    v=df[col].values; out=np.zeros(len(base),bool); out[m03]=v[j[m03]]; return out
for nm in ["common","valid","parentS","parentP"]:
    base["roman_"+nm]=flagof("f_"+nm)
base["roman_hb"]=flagof("f_hb"); base["roman_strip"]=flagof("f_strip")
cols_r=["det","ra","dec","mean1018","m_f158","m_f106","m_f129","m_f062","c106_158","c129_158","c062_158","sat1","sat2","sn_f158","sharp","ext","n1","n2","nn"]
for c in cols_r:
    v=df[c].values if c in df.columns else np.full(len(df),np.nan)
    jsafe=np.where(np.isfinite(sep_as),j,0)
    base["roman_"+c]=np.where(m03,v[jsafe],np.nan)
jsafe=np.where(np.isfinite(sep_as),j,0)
base["roman_bothsat_le02"]=np.where(m03,(df.sat1.values[jsafe]<=0.2)&(df.sat2.values[jsafe]<=0.2),False)
# nearest common-valid distance for unmatched-in-hull (footprint context)
tree_val=cKDTree(unit(df.ra.values[valid],df.dec.values[valid]))
dv,jv=tree_val.query(unit(base.ra_prop.values,base.dec_prop.values))
base["dist_nearest_valid_as"]=dv*206265.0
# OGLE/VMC/etc disposition: ext_all within 2as of propagated pos; also raw-pos 2as diagnostic kept via sep_ext
ext=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/ext/ext_all.parquet"))
tree_ext=cKDTree(unit(ext.ra.values,ext.dec.values))
CH2=2*np.sin(np.radians(2.0/3600)/2)
de,je=tree_ext.query(unit(base.ra_prop.values,base.dec_prop.values),distance_upper_bound=CH2)
base["sep_ext2_as"]=de*206265.0
jes=np.where(np.isfinite(de),je,0)
base["ext_cat"]=np.where(np.isfinite(de),ext.cat.values[jes],"")
base["ext_vtype"]=np.where(np.isfinite(de),ext.vtype.values[jes],"")
base["ext_name"]=np.where(np.isfinite(de),ext["name"].astype(str).values[jes],"")
g3=pd.read_csv(os.path.join(ROOT,"work/lmcvar/ext/gaia_vari.csv"))
dr3ids=set(g3.source_id.astype(str)); base["in_dr3vari"]=base.source_id.astype(str).isin(dr3ids)
p("ext2as matches=%d in_dr3vari=%d"%(int(np.isfinite(de).sum()),int(base.in_dr3vari.sum())))
base.to_csv(os.path.join(RES,"dr4_master.csv"),index=False)
# counts by table (in footprint+pm denominators)
rows=[]
for k in ["rrlyrae","cepheid","eclipsing_binary","short_timescale","long_period_variable","rotation_modulation"]:
    sub=base[base["in_"+k]] if "in_"+k in base else base.iloc[0:0]
    rows.append(dict(table=k,n_cone=len(sub),n_pmok=int(sub.pmok.sum()),n_hull=int(sub.in_hull.sum()),n_hull_pmok=int((sub.in_hull&sub.pmok).sum()),n_matched03=int((sub.in_hull&sub.pmok&m03[sub.index.values if False else slice(None)]).sum()) if False else int((sub.in_hull&sub.pmok&(sub.sep_any_as<=0.3)).sum())))
pd.DataFrame(rows).to_csv(os.path.join(RES,"counts_by_table.csv"),index=False)
p(pd.DataFrame(rows).to_string())
def recovery(mask_table, boxcol, label, period_bins=None):
    sub=base[mask_table&base.in_hull&base.pmok].copy()
    matched=sub[sub.sep_any_as<=0.3]
    inbox=matched[matched[boxcol]]
    lo,hi=wilson(len(inbox),len(matched)) if len(matched) else (np.nan,np.nan)
    lo2,hi2=wilson(len(inbox),len(sub)) if len(sub) else (np.nan,np.nan)
    r=dict(label=label,n_table_cone=int(mask_table.sum()),n_footprint_pmok=len(sub),n_matched03=len(matched),
           n_matched_parentS=int(matched.roman_parentS.sum()) if len(matched) else 0,
           n_matched_parentP=int(matched.roman_parentP.sum()) if len(matched) else 0,
           n_inbox=int(len(inbox)),frac_inbox_of_matched=float(len(inbox)/len(matched)) if len(matched) else np.nan,
           wilson_lo=lo,wilson_hi=hi,frac_inbox_of_footprint=float(len(inbox)/len(sub)) if len(sub) else np.nan,
           wilson2_lo=lo2,wilson2_hi=hi2,
           med_roman_f158=float(np.nanmedian(matched.roman_m_f158)) if len(matched) else np.nan,
           frac_bothsat_le02=float(np.mean(matched.roman_bothsat_le02)) if len(matched) else np.nan,
           med_sep_as=float(np.nanmedian(matched.sep_any_as)) if len(matched) else np.nan)
    p("RECOVERY %s"%str(r))
    strat=[]
    if len(sub):
        for lab,bins in [("G",[(0,18),(18,19),(19,20),(20,99)]),("period_d",period_bins or [])]:
            col="phot_g_mean_mag" if lab=="G" else "period_d"
            for a,b in bins:
                s2=sub[(sub[col]>=a)&(sub[col]<b)]; m2=s2[s2.sep_any_as<=0.3]; i2=m2[m2[boxcol]]
                strat.append(dict(label=label,stratum=lab,lo=a,hi=b,n=len(s2),n_matched=len(m2),n_inbox=len(i2)))
    return r,strat
rr_mask=base["in_rrlyrae"].values.astype(bool) if "in_rrlyrae" in base else np.zeros(len(base),bool)
cep_mask=base["in_cepheid"].values.astype(bool) if "in_cepheid" in base else np.zeros(len(base),bool)
r_rr,s_rr=recovery(rr_mask,"roman_hb","RR_HBbox",[(0,0.3),(0.3,0.45),(0.45,0.6),(0.6,0.9),(0.9,1e9)])
r_cepP,s_cepP=recovery(cep_mask,"roman_strip","CEP_strip_parentPcontext",[(0,1),(1,3),(3,10),(10,1e9)])
# CEP tier split explicit
sub=base[cep_mask&base.in_hull&base.pmok]; matched=sub[sub.sep_any_as<=0.3]
cep_tier=dict(n_matched=len(matched),n_strip=int(matched.roman_strip.sum()),
  n_strip_parentP=int((matched.roman_strip&matched.roman_parentP).sum()),
  n_strip_parentS_notP=int((matched.roman_strip&matched.roman_parentS&~matched.roman_parentP).sum()),
  n_strip_not_parentS=int((matched.roman_strip&~matched.roman_parentS).sum()))
p("CEP_TIER %s"%str(cep_tier))
pd.DataFrame([r_rr,r_cepP]).to_csv(os.path.join(RES,"recovery_summary.csv"),index=False)
pd.DataFrame([dict(**cep_tier)]).to_csv(os.path.join(RES,"cep_tier_split.csv"),index=False)
pd.DataFrame(s_rr+s_cepP).to_csv(os.path.join(RES,"recovery_strata.csv"),index=False)
# classifier counts in hull
cc=base[base.in_hull&base.pmok].groupby(base["classifier"].fillna("(missing)")).size().reset_index(name="n").sort_values("n",ascending=False)
cc.to_csv(os.path.join(RES,"classifier_counts_hull.csv"),index=False); p("CLASSIFIER hull:\n"+cc.to_string())
# flagged summary-table counts for non-queried vari tables (in_vari_* flags present in summary)
flagrows=[]
for c in [c for c in base.columns if c.startswith("in_vari_")]:
    v=base[c].astype(str).str.lower().isin(["true","1","1.0","t"])
    flagrows.append(dict(flag=c,n_cone=int(v.sum()),n_hull_pmok=int((v&base.in_hull&base.pmok).sum())))
pd.DataFrame(flagrows).to_csv(os.path.join(RES,"summary_flag_counts.csv"),index=False); p(pd.DataFrame(flagrows).to_string())
# Candidates N1-N4 (pre-SIMBAD)
def candidate_mask(df_sub, sepcol, inbox_any, extsep, dr3):
    anytable=np.zeros(len(df_sub),bool)
    for k in ["rrlyrae","cepheid","eclipsing_binary","short_timescale","long_period_variable","rotation_modulation"]:
        if "in_"+k in df_sub: anytable|=df_sub["in_"+k].values.astype(bool)
    matched=df_sub[sepcol].values<=0.3
    outside=matched&(~inbox_any)
    return df_sub.in_hull.values&df_sub.pmok.values&anytable&(~dr3)&(extsep>2.0)&((~matched)|outside)
inbox_any=base.roman_hb.values.astype(bool)|base.roman_strip.values.astype(bool)
cmask=candidate_mask(base,"sep_any_as",inbox_any,base.sep_ext2_as.values,base.in_dr3vari.values)
cand=base[cmask].copy()
cand["cand_subcase"]=np.where(cand.sep_any_as.values<=0.3,"matched_outside_boxes","no_roman_03as")
# N4 catalogue-real for matched: common-valid counterpart, sharp range, ext False; unmatched pass N4-context (recorded)
def n4_ok(row):
    if row.sep_any_as>0.3: return True
    return bool(row.roman_valid) and (0.35<=row.roman_sharp<=1.10) and (str(row.roman_ext).lower() in ("false","0","0.0"))
cand["n4_catalogue_ok"]=cand.apply(n4_ok,axis=1)
p("candidates pre-SIMBAD N1-N3=%d N4pass=%d (matched subcase all: %s)"%(len(cand),int(cand.n4_catalogue_ok.sum()),cand.cand_subcase.value_counts().to_dict() if len(cand) else {}))
cand.to_csv(os.path.join(RES,"candidates_pre_simbad.csv"),index=False)
# Controls: +10as RA, +10as Dec shifts (after propagation)
ctlrows=[]
for lab,dra_as,ddec_as in [("shiftRA+10",10.0,0.0),("shiftDec+10",0.0,10.0)]:
    ra_s=base.ra_prop.values+dra_as/3600.0/cos0; dec_s=base.dec_prop.values+ddec_as/3600.0
    ds,js=tree_all.query(unit(ra_s,dec_s),distance_upper_bound=CHORD1); seps=ds*206265.0; mm=np.isfinite(seps)&(seps<=0.3)
    inb=np.zeros(len(base),bool)
    if mm.sum():
        inb[mm]=(hb[js[mm]]|strip[js[mm]])
    des,jes=tree_ext.query(unit(ra_s,dec_s),distance_upper_bound=CH2); sepe=des*206265.0
    hull_s=path.contains_points(np.c_[(ra_s-ra0)*cos0,dec_s-dec0])
    tmp=base.copy(); tmp["in_hull"]=hull_s
    cm=candidate_mask(tmp.assign(sep_any_as=seps,roman_hb=inb,roman_strip=inb), "sep_any_as", inb, sepe, base.in_dr3vari.values)
    # candidate_mask uses roman_hb/strip cols only via inbox_any arg; matched outside = not inb
    ctlrows.append(dict(control=lab,n_pmok=int(pmok.sum()),n_matched03=int(mm.sum()),frac_matched=float(mm.sum()/max(pmok.sum(),1)),
                        n_matched_hull=int((mm&hull_s).sum()),n_in_anybox=int(inb.sum()),n_candidate_analogue=int(cm.sum())))
    p("CONTROL %s matched03=%d candidate_analogue=%d"%(lab,int(mm.sum()),int(cm.sum())))
pd.DataFrame(ctlrows).to_csv(os.path.join(RES,"controls.csv"),index=False)
# real candidate-analogue counts per table overlap already in cand csv
open(os.path.join(W,"03_match.log.txt"),"w").write(chr(10).join(L)+chr(10))
print("DONE03 match")
