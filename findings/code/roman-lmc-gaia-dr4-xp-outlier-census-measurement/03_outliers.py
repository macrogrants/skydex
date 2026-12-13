import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# XP locus/outliers/Roman/ext per frozen RULES 2026-12-13T06:28Z. Catalogue-level; fresh SIMBAD in 04.
import glob
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from matplotlib.path import Path
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4lmcxp"); RAW=os.path.join(W,"raw"); RES=os.path.join(W,"results")
os.makedirs(RES,exist_ok=True)
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
def load_cone(prefix):
    single=os.path.join(RAW,prefix+".csv")
    tiles=sorted(glob.glob(os.path.join(RAW,prefix+"_tile_*.csv")))
    if tiles:
        frames=[pd.read_csv(f) for f in tiles]
        df=pd.concat(frames,ignore_index=True); p("%s tiles=%d rows=%d"%(prefix,len(tiles),len(df)))
        ntile_ok=len(tiles)
    elif os.path.exists(single):
        df=pd.read_csv(single); p("%s single rows=%d"%(prefix,len(df))); ntile_ok=1
    else:
        p("%s MISSING (no cache)"%prefix); return None,0
    nd=int(df.source_id.duplicated().sum())
    df=df.drop_duplicates("source_id",keep="first").reset_index(drop=True)
    p("%s dedup dropped=%d final=%d"%(prefix,nd,len(df)))
    return df,ntile_ok
def propagate(df):
    ref=np.where(np.isfinite(pd.to_numeric(df.ref_epoch,errors="coerce").values),pd.to_numeric(df.ref_epoch,errors="coerce").values,np.nan)
    ref_med=float(np.nanmedian(ref)) if np.isfinite(ref).any() else 2017.5
    ref=np.where(np.isfinite(ref),ref,ref_med)
    pmok=np.isfinite(df.ra.values)&np.isfinite(df.dec.values)&np.isfinite(df.pmra.values)&np.isfinite(df.pmdec.values)
    dt=2026.91-ref; cosd=np.cos(np.radians(df.dec.values))
    ra_p=df.ra.values+np.where(pmok,df.pmra.values*dt/3600000.0/np.where(cosd==0,np.nan,cosd),0.0)
    dec_p=df.dec.values+np.where(pmok,df.pmdec.values*dt/3600000.0,0.0)
    return ra_p,dec_p,pmok,ref,ref_med
def robust(x):
    med=float(np.median(x)); s=float(1.4826*np.median(np.abs(x-med))); return med,s
main,nt_main=load_cone("xp_main_cone"); ctrl,nt_ctrl=load_cone("xp_control_cone")
rows=[]
def addrow(section,**kw):
    d=dict(section=section); d.update(kw); rows.append(d)
if main is None:
    p("MAIN CONE MISSING stop"); open(os.path.join(W,"03_outliers.log.txt"),"w").write(chr(10).join(L)+chr(10)); raise SystemExit(2)
cen=open(os.path.join(RES,"footprint_centre.txt")).read().split(); ra0,dec0=float(cen[0]),float(cen[1]); cos0=np.cos(np.radians(dec0))
hull=np.load(os.path.join(RES,"footprint_hull_proj.npy")); path=Path(hull)
addrow("cone_cache",main_files=int(nt_main),control_files=int(nt_ctrl),main_rows=int(len(main)),control_rows=(0 if ctrl is None else int(len(ctrl))))
for lab,df in [("main",main),("control",ctrl)]:
    if df is None: continue
    ra_p,dec_p,pmok,ref,ref_med=propagate(df)
    df["ra_prop"]=ra_p; df["dec_prop"]=dec_p; df["pmok"]=pmok; df["ref_epoch_used"]=ref
    proj=np.c_[(ra_p-ra0)*cos0,dec_p-dec0]
    df["in_hull"]=path.contains_points(proj)&np.isfinite(ra_p)
    if lab=="main": main=df
    else: ctrl=df
    addrow(lab+"_cone",n=len(df),pmok=int(pmok.sum()),in_hull=int(df.in_hull.sum()),ref_median=ref_med)
def bxpmask(df,in_hull_only=True):
    m=np.isfinite(df.teff_gspphot.values)&np.isfinite(df.logg_gspphot.values)&np.isfinite(df.bp_rp.values)&np.isfinite(df.phot_g_mean_mag.values)
    m=m&np.isfinite(df.bp_n_transits.values)&np.isfinite(df.rp_n_transits.values)&(df.bp_n_transits.values>=3)&(df.rp_n_transits.values>=3)
    if in_hull_only: m=m&df.in_hull.values
    return m
B=bxpmask(main,True)
addrow("Bxp",n_main=int(len(main)),n_inhull=int(main.in_hull.sum()),n_Bxp=int(B.sum()))
p("Bxp n=%d of main %d inhull %d"%(int(B.sum()),len(main),int(main.in_hull.sum())))
# locus bins from Bxp
bin_edges=np.arange(-1.0,4.5001,0.25)
bp=main.bp_rp.values; logt=np.log10(np.where(main.teff_gspphot.values>0,main.teff_gspphot.values,np.nan))
bin_idx=np.clip(np.digitize(bp,bin_edges)-1,0,len(bin_edges)-2)
locus={}
locus_rows=[]
for i in range(len(bin_edges)-1):
    sel=B&(bin_idx==i)&np.isfinite(logt)
    n=int(sel.sum())
    if n>=200:
        med,s=robust(logt[sel]); s=max(s,0.03)
        locus[i]=(med,s,n)
        locus_rows.append(dict(bin_lo=bin_edges[i],bin_hi=bin_edges[i+1],n=n,med_logteff=med,scatter=s))
    else:
        locus_rows.append(dict(bin_lo=bin_edges[i],bin_hi=bin_edges[i+1],n=n,med_logteff=np.nan,scatter=np.nan))
pd.DataFrame(locus_rows).to_csv(os.path.join(RES,"locus_bins.csv"),index=False)
# FIT_POOR bulk stats
lb=np.log10(np.where(main.bp_chi_squared.values>0,main.bp_chi_squared.values,np.nan))
lr=np.log10(np.where(main.rp_chi_squared.values>0,main.rp_chi_squared.values,np.nan))
medb,sb=robust(lb[B&np.isfinite(lb)]); sb=max(sb,0.10)
medr,sr=robust(lr[B&np.isfinite(lr)]); sr=max(sr,0.10)
thr_b=medb+4*sb; thr_r=medr+4*sr
addrow("fitpoor_bulk",med_log_bpchi=medb,scat_log_bpchi=sb,thr_log_bpchi=thr_b,med_log_rpchi=medr,scat_log_rpchi=sr,thr_log_rpchi=thr_r,n_Bxp=int(B.sum()))
p("FIT_POOR thr logbp=%.3f med=%.3f s=%.3f ; logrp=%.3f med=%.3f s=%.3f"%(thr_b,medb,sb,thr_r,medr,sr))
def channels(df,Bmask=None,local=False):
    n=len(df)
    bpv=df.bp_rp.values; lt=np.log10(np.where(df.teff_gspphot.values>0,df.teff_gspphot.values,np.nan))
    bidx=np.clip(np.digitize(bpv,bin_edges)-1,0,len(bin_edges)-2)
    # locus z using MAIN locus (control reuses main per frozen rules)
    z=np.full(n,np.nan)
    for i,(med,s,nn) in locus.items():
        sel=(bidx==i)
        z[sel]=np.abs(lt[sel]-med)/s
    ch_emit=np.isfinite(df.ew_espels_halpha_probability.values)&(df.ew_espels_halpha_probability.values>=0.80)
    ch_oa=np.isfinite(df.neuron_oa_dist_percentile_rank.values)&(df.neuron_oa_dist_percentile_rank.values>=99)
    ch_locus=np.isfinite(z)&(z>5)
    lbv=np.log10(np.where(df.bp_chi_squared.values>0,df.bp_chi_squared.values,np.nan))
    lrv=np.log10(np.where(df.rp_chi_squared.values>0,df.rp_chi_squared.values,np.nan))
    ch_fit=np.isfinite(lbv)&np.isfinite(lrv)&(lbv>thr_b)&(lrv>thr_r)
    ch_red=np.isfinite(bpv)&(bpv>=2.75)
    gm=df.classprob_dsc_combmod_galaxy.values if "classprob_dsc_combmod_galaxy" in df else np.full(n,np.nan)
    qm=df.classprob_dsc_combmod_quasar.values if "classprob_dsc_combmod_quasar" in df else np.full(n,np.nan)
    ch_dsc=(np.isfinite(gm)&(gm>=0.80))|(np.isfinite(qm)&(qm>=0.80))
    nch=ch_emit.astype(int)+ch_oa.astype(int)+ch_locus.astype(int)+ch_fit.astype(int)+ch_red.astype(int)+ch_dsc.astype(int)
    return dict(EMIT=ch_emit,OA_OUT=ch_oa,LOCUS_TEFF=ch_locus,FIT_POOR=ch_fit,VERYRED=ch_red,DSC_NONSTAR=ch_dsc),z,nch,lbv,lrv
ch,z,nch,lbv,lrv=channels(main)
qxp=B&np.isfinite(lb)&np.isfinite(lr)&(main.bp_chi_squared.values>0)&(main.rp_chi_squared.values>0)
# (channel-specific fields checked inside channels)
main["locus_z"]=z; main["log_bpchi"]=lbv; main["log_rpchi"]=lrv; main["n_channels"]=nch
for k,v in ch.items(): main["ch_"+k]=v
fin=qxp&(nch>=1)
p("MAIN Qxp=%d finalists=%d"%(int(qxp.sum()),int(fin.sum())))
for k in ch: addrow("channel_main_hull_Qxp",channel=k,n=int((qxp&ch[k]).sum()),rate_per10k_Qxp=(10000*float((qxp&ch[k]).sum())/float(qxp.sum())) if qxp.sum() else np.nan)
addrow("main_finalist_rate",n_Qxp=int(qxp.sum()),n_finalist=int(fin.sum()),rate_per10k_Qxp=(10000*float(fin.sum())/float(qxp.sum())) if qxp.sum() else np.nan)
# context diagnostics
oa98=np.isfinite(main.neuron_oa_dist_percentile_rank.values)&(main.neuron_oa_dist_percentile_rank.values>=98)
fit5=np.isfinite(lbv)&np.isfinite(lrv)&(lbv>medb+5*sb)&(lrv>medr+5*sr)
addrow("context_diagnostic",n_OA_ge98_Qxp=int((qxp&oa98).sum()),n_FIT5sig_Qxp=int((qxp&fit5).sum()))
# z / chi quantiles in Bxp
for lab,arr in [("locus_z_Bxp",z[B]),("log_bpchi_Bxp",lbv[B]),("log_rpchi_Bxp",lrv[B])]:
    a=arr[np.isfinite(arr)]
    if len(a): addrow("quantile_"+lab,q50=float(np.quantile(a,.5)),q90=float(np.quantile(a,.9)),q99=float(np.quantile(a,.99)),q999=float(np.quantile(a,.999)))
# control cone channels (main thresholds; Qxp analogue without hull)
if ctrl is not None:
    cB=bxpmask(ctrl,False)
    clb=np.log10(np.where(ctrl.bp_chi_squared.values>0,ctrl.bp_chi_squared.values,np.nan)); clr=np.log10(np.where(ctrl.rp_chi_squared.values>0,ctrl.rp_chi_squared.values,np.nan))
    cq=cB&np.isfinite(clb)&np.isfinite(clr)&(ctrl.bp_chi_squared.values>0)&(ctrl.rp_chi_squared.values>0)
    cch,cz,cnch,_,_=channels(ctrl)
    cfin=cq&(cnch>=1)
    p("CONTROL Qxp=%d finalists=%d"%(int(cq.sum()),int(cfin.sum())))
    for k in cch: addrow("channel_control_Qxp",channel=k,n=int((cq&cch[k]).sum()),rate_per10k_Qxp=(10000*float((cq&cch[k]).sum())/float(cq.sum())) if cq.sum() else np.nan)
    addrow("control_finalist_rate",n_Qxp=int(cq.sum()),n_finalist=int(cfin.sum()),rate_per10k_Qxp=(10000*float(cfin.sum())/float(cq.sum())) if cq.sum() else np.nan)
# Roman matching in-hull Qxp + finalists, real + shifted
rdf=pd.read_parquet(os.path.join(ROOT,"work/muse_lmcrgb/matched_all.parquet"))
common=rdf["common"].values.astype(bool); valid=common&(rdf.n1.values>=150)&(rdf.n2.values>=450)
finite=np.isfinite(rdf.m_f106.values)&np.isfinite(rdf.m_f129.values)&np.isfinite(rdf.m_f158.values)
sn10=(rdf.sn_f106.values>=10)&(rdf.sn_f129.values>=10)&(rdf.sn_f158.values>=10)
sharpok=(rdf.sharp.values>=0.35)&(rdf.sharp.values<=1.10)
parentS=valid&finite&sn10&sharpok; satok=(rdf.sat1.values<=0.2)&(rdf.sat2.values<=0.2)
parentP=parentS&satok&(rdf.m_f158.values>=18.0)&(rdf.m_f158.values<=23.0)
rdf["parentS"]=parentS; rdf["parentP"]=parentP
tree=cKDTree(unit(rdf.ra.values,rdf.dec.values))
CH03=2*np.sin(np.radians(0.3/3600)/2)
def match03(ra,dec):
    d,j=tree.query(unit(ra,dec),distance_upper_bound=CH03); return d*206265.0,j
sep_r,j_r=match03(main.ra_prop.values,main.dec_prop.values)
sep_raS,_=match03(main.ra_prop.values+10.0/3600.0/np.cos(np.radians(main.dec_prop.values)),main.dec_prop.values)
sep_decS,_=match03(main.ra_prop.values,main.dec_prop.values+10.0/3600.0)
for lab,sep in [("real",sep_r),("shiftRA10as",sep_raS),("shiftDec10as",sep_decS)]:
    addrow("roman_match_"+lab,n_Qxp=int(qxp.sum()),n_le03_Qxp=int((qxp&(sep<=0.3)).sum()),
           frac_Qxp=float((qxp&(sep<=0.3)).sum()/max(qxp.sum(),1)),
           n_finalist_le03=int((fin&(sep<=0.3)).sum()),frac_finalist=float((fin&(sep<=0.3)).sum()/max(fin.sum(),1)))
tree_val=cKDTree(unit(rdf.ra.values[valid],rdf.dec.values[valid]))
dv,_=tree_val.query(unit(main.ra_prop.values,main.dec_prop.values))
main["dist_nearest_valid_as"]=dv*206265.0
main["roman_sep_as"]=sep_r
matched=np.isfinite(sep_r)&(sep_r<=0.3)&main.pmok.values
# blend fractions
def blendfrac(df,pre):
    c=df[pre+"_n_contaminated_transits"].values; b=df[pre+"_n_blended_transits"].values; t=df[pre+"_n_transits"].values
    return (np.nan_to_num(c)+np.nan_to_num(b))/np.where(np.isfinite(t)&(t>0),t,np.nan)
bfb=blendfrac(main,"bp"); bfr=blendfrac(main,"rp")
main["blendfrac_bp"]=bfb; main["blendfrac_rp"]=bfr
# ext_all for finalists
ext=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/ext/ext_all.parquet"))
etree=cKDTree(unit(ext.ra.values,ext.dec.values)); CH2=2*np.sin(np.radians(2.0/3600)/2)
def ext_near(ra,dec):
    d,j=etree.query(unit(ra,dec),distance_upper_bound=CH2); return d*206265.0,j
fidx=np.where(fin)[0]
sep_ep,j_ep=ext_near(main.ra_prop.values[fidx],main.dec_prop.values[fidx])
sep_ec,j_ec=ext_near(main.ra.values[fidx],main.dec.values[fidx])
cols_keep=["source_id","ra","dec","ra_prop","dec_prop","ref_epoch_used","pmok","phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","bp_rp","parallax","parallax_error","pmra","pmdec","ruwe",
"teff_gspphot","logg_gspphot","mh_gspphot","feh_gspphot","libname_gspphot","teff_espucd","youthindex_espucd","spectraltype_espels","ew_espels_halpha","ew_espels_halpha_probability",
"bp_n_transits","rp_n_transits","bp_chi_squared","rp_chi_squared","log_bpchi","log_rpchi","locus_z","n_channels",
"blendfrac_bp","blendfrac_rp","classprob_dsc_combmod_star","classprob_dsc_combmod_galaxy","classprob_dsc_combmod_quasar",
"classlabel_dsc_joint","classlabel_oa","neuron_oa_dist","neuron_oa_dist_percentile_rank","classlabel_uca","neuron_uca_dist","dist_nearest_valid_as","roman_sep_as"]
F=main.iloc[fidx][[c for c in cols_keep if c in main.columns]].copy().reset_index(drop=True)
for k in ch: F["ch_"+k]=ch[k][fidx]
F["channels"]=["+".join([k for k in ch if ch[k][i]]) for i in fidx]
jsafe=np.where(np.isfinite(sep_r[fidx])&(j_r[fidx]<len(rdf)),j_r[fidx],0)
M=matched[fidx]
F["roman_matched03"]=M
for c in ["det","sid","m_f158","mean1018","m_f106","m_f129","m_f062","c106_158","c129_158","c062_158","sat1","sat2","sn_f158","sharp","ext","nn","n1","n2"]:
    v=rdf[c].values if c in rdf.columns else np.full(len(rdf),np.nan)
    F["roman_"+c]=np.where(M,v[jsafe],np.nan)
def tier_of(r):
    if not r.roman_matched03: return "None"
    j=int(jsafe[list(F.index).index(r.name)]) if False else None
    return None
# tier via parent arrays directly (avoid index confusion)
tier=[]
for ii,j in enumerate(jsafe):
    if not M[ii]: tier.append("None")
    elif parentP[j]: tier.append("TierP")
    elif parentS[j]: tier.append("TierS")
    else: tier.append("None")
F["roman_tier"]=tier
for lab,sep,j in [("prop",sep_ep,j_ep),("cat",sep_ec,j_ec)]:
    ok=np.isfinite(sep)
    F["ext_sep_"+lab]=sep
    F["ext_cat_"+lab]=np.where(ok,ext.cat.values[np.where(ok,j,0)],"")
    F["ext_vtype_"+lab]=np.where(ok,ext.vtype.values[np.where(ok,j,0)],"")
    F["ext_name_"+lab]=np.where(ok,ext["name"].values[np.where(ok,j,0)],"")
def verdict_pre(r):
    reasons=[]
    has15=bool(r.ch_EMIT or r.ch_OA_OUT or r.ch_LOCUS_TEFF or r.ch_FIT_POOR or r.ch_VERYRED)
    if not has15: reasons.append("DSC_NONSTAR-only channel")
    gm=r.classprob_dsc_combmod_galaxy; qm=r.classprob_dsc_combmod_quasar
    if (np.isfinite(gm) and gm>=0.5) or (np.isfinite(qm) and qm>=0.5): reasons.append("combmod galaxy/quasar>=0.5")
    if r.roman_tier=="None": reasons.append("no TierP/S Roman counterpart <0.3as")
    if (np.isfinite(r.blendfrac_bp) and r.blendfrac_bp>0.5) or (np.isfinite(r.blendfrac_rp) and r.blendfrac_rp>0.5): reasons.append("XP blendfrac>0.5")
    if np.isfinite(r.ext_sep_prop) or np.isfinite(r.ext_sep_cat): return "known-match (ext_all)","ext_all <2as (prop/cat); "+" ".join(reasons)
    if reasons: return "control-consistent","; ".join(reasons)
    return "passes_pre_simbad","passes frozen XP+Roman+ext gates pre-SIMBAD"
vr=[verdict_pre(r) for r in F.itertuples()]
F["verdict_pre"]=[x[0] for x in vr]; F["verdict_reason_pre"]=[x[1] for x in vr]
order_map={"passes_pre_simbad":1,"known-match (ext_all)":2,"control-consistent":3}
F["_ord"]=F.verdict_pre.map(order_map)
tierord={"TierP":0,"TierS":1,"None":2}
F["_tord"]=F.roman_tier.map(tierord)
F=F.sort_values(["_ord","n_channels","_tord","phot_g_mean_mag","source_id"],ascending=[True,False,True,True,True]).reset_index(drop=True)
F["rank_pre"]=np.arange(1,len(F)+1)
F.to_csv(os.path.join(RES,"finalists_pre_simbad.csv"),index=False)
pd.DataFrame(rows).to_csv(os.path.join(RES,"summary_counts.csv"),index=False)
p("finalists=%d verdict_pre=%s"%(len(F),F.verdict_pre.value_counts().to_dict()))
p("tiers=%s channels=%s"%(F.roman_tier.value_counts().to_dict(), {k:int(F["ch_"+k].sum()) for k in ch}))
open(os.path.join(W,"03_outliers.log.txt"),"w").write(chr(10).join(L)+chr(10))
print("DONE03")
