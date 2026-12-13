import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Roman matching of DR4 vari_agn sources (frozen RULES). Reads cached TAP CSVs + on-disk masters only.
import math, glob
import pandas as pd, numpy as np
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); RAW=os.path.join(ROOT,"work/muse_gaiadr4agnvar/raw"); OUT=os.path.join(ROOT,"work/muse_gaiadr4agnvar")
lines=[]
def log(m): lines.append(m); print(m,flush=True)
def sep_as(ra1,dec1,ra2,dec2):
    return np.hypot((np.asarray(ra1)-np.asarray(ra2))*3600*np.cos(np.radians((np.asarray(dec1)+np.asarray(dec2))/2)),(np.asarray(dec1)-np.asarray(dec2))*3600)
# unit sanity: known pair 004661-001139 ~788as (linesynth positions)
s=float(sep_as(262.0,73.0,262.0,73.0)); assert s==0.0
A=pd.read_csv(os.path.join(ROOT,"work/muse_linesynth/joint_catalog.csv"))
a1=A.set_index("cid")
sp=float(sep_as(float(a1.loc["pfac_004661","ra"]),float(a1.loc["pfac_004661","dec"]),float(a1.loc["pfac_001139","ra"]),float(a1.loc["pfac_001139","dec"])))
log("unit sanity known pair sep=%.1f arcsec (expect ~788)"%sp)

def load_master(field):
    if field in ("1062","1084"):
        files=sorted(glob.glob(os.path.join(ROOT,"work/highz/master/%s_*.parquet"%field)))
        cols=["ra","dec","cell","x","y"]
        # filter-dependent cols discovered from first file schema
        import pyarrow.parquet as pq
        names=pq.ParquetFile(files[0]).schema_arrow.names
        for pref in ("psf_","f2_","e2_","ext_","ndet_","r50_","fwhm_","tc0_","tc1_"):
            cols+=[c for c in names if c.startswith(pref)]
        df=pd.concat([pd.read_parquet(f,columns=cols) for f in files],ignore_index=True)
        df["mag_src"]="psf"; return df
    if field=="1049":
        df=pd.read_parquet(os.path.join(ROOT,"work/muse_redcompact/sample_1049.parquet"))
        df=df.rename(columns={"f_f062":"psf_f062raw","f_f158":"psf_f158raw"})
        df["psf_f062"]=df["psf_f062raw"]/0.80; df["psf_f158"]=df["psf_f158raw"]/0.62  # EE per qsolocus RULES
        df["mag_src"]="aper02EE"; return df
    if field=="1018":
        files=sorted(glob.glob(os.path.join(ROOT,"work/lmc/lc/wfi*_ref.parquet")))
        df=pd.concat([pd.read_parquet(f) for f in files],ignore_index=True)
        df["psf_f158"]=df["psf_flux"]; df["ext_f158"]=df["is_extended"].astype(float)
        df["mag_src"]="lmc_ref_psf"; return df
    raise ValueError(field)

def mag(flux):
    flux=pd.to_numeric(flux,errors="coerce")
    return np.where(flux>0,31.4-2.5*np.log10(np.where(flux>0,flux,np.nan)),np.nan)

# recovery catalogues
def load_xy(path,ra_c="ra",dec_c="dec"):
    try:
        d=pd.read_csv(path); return d[[ra_c,dec_c]].dropna().to_numpy(float)
    except Exception as e:
        log("recovery file NOT CHECKED %s %r"%(path,e)); return np.zeros((0,2))
rec={}
for prog in ("1062","1084","1049"):
    rec[("qsolocus",prog)]=load_xy(os.path.join(ROOT,"work/muse_qsolocus/results/passers_%s.csv"%prog))
rec[("agnexpoch","1062")]=load_xy(os.path.join(ROOT,"work/muse_agnexpoch/agn_targets_infield.csv"),"ra_roman","dec_roman")
aa=pd.read_csv(os.path.join(ROOT,"work/muse_activeast/verdicts.csv")); rec[("activeast","all")]=aa[["mean_ra","mean_dec"]].to_numpy(float)
du=pd.read_csv(os.path.join(ROOT,"work/muse_dualagn/results/pixel_sample_members.csv")); rec[("dualagn","1084")]=du[du.prog==1084][["ra","dec"]].to_numpy(float); rec[("dualagn","1062")]=du[du.prog==1062][["ra","dec"]].to_numpy(float)
# agnexpoch epoch variability by tid (=row in agnexpoch infield)
agn_inf=pd.read_csv(os.path.join(ROOT,"work/muse_agnexpoch/agn_targets_infield.csv")); agn_inf["tid"]=range(len(agn_inf))
try: ep_ag=pd.read_csv(os.path.join(ROOT,"work/muse_agnexpoch/epochmeans_agn.csv"))
except Exception: ep_ag=pd.DataFrame(columns=["tid","filt","epoch","flux","err","n"])
# varlmc roman epoch stats by source_id (1018)
varlmc={}
try:
    vc=pd.read_csv(os.path.join(ROOT,"work/muse_gaiadr4varlmc/results/candidates_pre_simbad.csv"),dtype={"source_id":str})
    for _,r in vc.iterrows(): varlmc[str(r.source_id)]=r
except Exception as e: log("varlmc table unavailable %r"%e)
# gaia4spec supporting id set
g4s=set()
for fn in ("verdicts_AB.csv","listC_with_roman.csv"):
    p=os.path.join(ROOT,"work/muse_gaia4spec",fn)
    if os.path.exists(p):
        try:
            d=pd.read_csv(p,dtype=str)
            for c in ("dr4_source_id","source_id"):
                if c in d: g4s.update(x for x in d[c].dropna().astype(str) if x and x!="nan")
        except Exception: pass

# qso_candidates by-id probs
qp={}
p=os.path.join(RAW,"qsocand_byid_all.csv")
qp_ok=os.path.exists(p)
if qp_ok:
    d=pd.read_csv(p,dtype={"source_id":str})
    for _,r in d.iterrows(): qp[str(r.source_id)]=r

FIELDS={"pfac1084":("1084","variagn_pfac1084.csv"),"cosmos1049":("1049","variagn_cosmos1049.csv"),
        "edfs1062":("1062","variagn_edfs1062.csv"),"lmc1018cone":("1018","variagn_lmc1018cone.csv")}
allrows=[]; summary=[]
for field,(prog,fn) in FIELDS.items():
    path=os.path.join(RAW,fn)
    if not os.path.exists(path):
        summary.append("%s %s TAP NOT CHECKED (no cache)"%(field,prog)); continue
    G=pd.read_csv(path,dtype={"source_id":str})
    log("%s vari_agn n=%d"%(field,len(G)))
    if len(G)==0:
        summary.append("%s %s vari_agn n=0"%(field,prog)); continue
    # propagate to 2026.8
    ref=pd.to_numeric(G.get("ref_epoch",2017.5),errors="coerce").fillna(2017.5).to_numpy(float)
    dt=2026.8-ref
    pmra=pd.to_numeric(G.get("pmra",0),errors="coerce").fillna(0).to_numpy(float); pmdec=pd.to_numeric(G.get("pmdec",0),errors="coerce").fillna(0).to_numpy(float)
    ra=G.ra.to_numpy(float)+(pmra*dt/1000.0)/3600.0/np.cos(np.radians(G.dec.to_numpy(float)))
    dec=G.dec.to_numpy(float)+(pmdec*dt/1000.0)/3600.0
    M=load_master(prog)
    dec0=float(np.median(M.dec.to_numpy(float))); scale=math.cos(math.radians(dec0))
    tree=cKDTree(np.c_[M.ra.to_numpy(float)*scale,M.dec.to_numpy(float)])
    def match(rra,rdec):
        d,idx=tree.query(np.c_[rra*scale,rdec],k=2)
        return d[:,0]*3600,idx[:,0],d[:,1]*3600
    sep,idx,sep2=match(ra,dec)
    rows=[]
    for j,label,team,sepi in (("real",ra,dec,sep),
                              ("shift_dec60",ra,dec+60/3600,match(ra,dec+60/3600)[0]),
                              ("shift_ra60",ra+(60/3600)/scale,dec,match(ra+(60/3600)/scale,dec)[0])):
        summary.append("%s %s %s matched<=1as n=%d"%(field,prog,j,int((sepi<=1.0).sum())))
    # planted test on this field master (first 20 rows)
    pra=M.ra.to_numpy(float)[:20]; pdec=M.dec.to_numpy(float)[:20]+0.3/3600
    pset,_ ,_=match(pra,pdec); pshift=match(pra,pdec+60/3600)[0]
    summary.append("%s PLANTED 0.3as-offset recovered<=1as %d/20 ; shifted60as recovered %d/20"%(field,int((pset<=1).sum()),int((pshift<=1).sum())))
    # recovery trees
    def in_any(key,rr,dd):
        arr=rec.get(key,np.zeros((0,2)))
        if len(arr)==0 or np.isnan(rr): return False
        ddmin=np.hypot((arr[:,0]-rr)*3600*math.cos(math.radians(dd)),(arr[:,1]-dd)*3600)
        return bool(ddmin.min()<=1.0)
    for i in range(len(G)):
        r=G.iloc[i]; rr,dd=float(ra[i]),float(dec[i]); sid=str(r.source_id)
        qv=float(r.qso_variability) if pd.notna(r.get("qso_variability")) else np.nan
        nv=float(r.non_qso_variability) if pd.notna(r.get("non_qso_variability")) else np.nan
        tier_qsodom=bool(pd.notna(qv) and pd.notna(nv) and qv>nv)
        mem=np.nan; pq=np.nan
        if sid in qp:
            mem=float(qp[sid].vari_agn_membership_score) if pd.notna(qp[sid].get("vari_agn_membership_score")) else np.nan
            pq=float(qp[sid].classprob_dsc_combmod_quasar) if pd.notna(qp[sid].get("classprob_dsc_combmod_quasar")) else np.nan
        tstrong=("NOT-CHECKED" if not qp_ok else ("YES" if (pd.notna(mem) and mem>=0.5) else "no"))
        recd=dict(field=field,prog=prog,source_id=sid,ra_gaia=float(r.ra),dec_gaia=float(r.dec),ra_prop=rr,dec_prop=dd,ref_epoch=float(ref[i]),
                  pmra=float(pmra[i]),pmdec=float(pmdec[i]),phot_g=float(r.phot_g_mean_mag) if pd.notna(r.get("phot_g_mean_mag")) else np.nan,
                  bp_rp=float(r.bp_rp) if pd.notna(r.get("bp_rp")) else np.nan,ruwe=float(r.ruwe) if pd.notna(r.get("ruwe")) else np.nan,
                  qso_variability=qv,non_qso_variability=nv,tier_qsodom=tier_qsodom,tier_strong=tstrong,
                  vari_agn_membership_score=mem,prob_quasar=pq,in_gaia4spec=(sid in g4s),
                  sep_arcsec=float(sep[i]),sep2_arcsec=float(sep2[i]),matched=bool(sep[i]<=1.0),ring_1_2=bool(1.0<sep[i]<=2.0))
        if recd["matched"]:
            mr=M.iloc[int(idx[i])]
            recd["roman_ra"]=float(mr.ra); recd["roman_dec"]=float(mr.dec); recd["roman_cell"]=str(mr.get("cell",""))
            for fc in ("f158","f106","f129","f184","f087","f062"):
                pc="psf_"+fc
                if pc in M.columns:
                    recd["m_"+fc]=float(mag(pd.Series([mr[pc]]))[0])
                    recd["ext_"+fc]=float(mr.get("ext_"+fc,np.nan)) if pd.notna(mr.get("ext_"+fc,np.nan)) else np.nan
                    recd["ndet_"+fc]=float(mr.get("ndet_"+fc,np.nan)) if pd.notna(mr.get("ndet_"+fc,np.nan)) else np.nan
                    recd["r50_"+fc]=float(mr.get("r50_"+fc,np.nan)) if pd.notna(mr.get("r50_"+fc,np.nan)) else np.nan
            if "m_f106" in recd and "m_f158" in recd: recd["c106_158"]=recd["m_f106"]-recd["m_f158"]
            if "m_f062" in recd and "m_f158" in recd: recd["c062_158"]=recd["m_f062"]-recd["m_f158"]
            if "m_f158" in recd and "m_f184" in recd: recd["c158_184"]=recd["m_f158"]-recd["m_f184"]
            if prog=="1018":
                recd["roman_is_extended"]=float(mr.get("ext_f158",np.nan)); recd["roman_sharpness"]=float(mr.get("sharpness",np.nan)) if pd.notna(mr.get("sharpness",np.nan)) else np.nan
            # recovery (Roman counterpart position)
            rra,rdd=recd["roman_ra"],recd["roman_dec"]
            recd["rec_qsolocus"]=in_any(("qsolocus",prog),rra,rdd)
            recd["rec_agnexpoch"]=in_any(("agnexpoch",prog),rra,rdd) if prog=="1062" else False
            recd["rec_dualagn"]=in_any(("dualagn",prog),rra,rdd)
            recd["rec_activeast"]=in_any(("activeast","all"),rra,rdd)
            # epoch variability (ready products only)
            recd["epoch_var_note"]="NOT CHECKED (no ready per-epoch product for this field)"; recd["epoch_max_abs_log10_ratio"]=np.nan; recd["epoch_n"]=0
            if prog=="1062" and recd["rec_agnexpoch"]:
                near=agn_inf.assign(d=np.hypot((agn_inf.ra_roman-rra)*3600*math.cos(math.radians(rdd)),(agn_inf.dec_roman-rdd)*3600)).sort_values("d").iloc[0]
                sub=ep_ag[ep_ag.tid==int(near.tid)]
                vals=[]
                for f,g in sub.groupby("filt"):
                    e0=g[g.epoch==0]; e1=g[g.epoch==1]
                    if len(e0) and len(e1) and e0.flux.iloc[0]>0 and e1.flux.iloc[0]>0: vals.append(abs(math.log10(e1.flux.iloc[0]/e0.flux.iloc[0])))
                if vals: recd["epoch_var_note"]="agnexpoch epochmeans_agn (2 epochs)"; recd["epoch_max_abs_log10_ratio"]=float(max(vals)); recd["epoch_n"]=int(len(vals))
            if prog=="1018" and sid in varlmc:
                vr=varlmc[sid]; vals=[]
                for c in ("roman_m_f158","roman_m_f106","roman_m_f129","roman_m_f062"):
                    if c in vr and pd.notna(vr[c]): vals.append(float(vr[c]))
                if vals: recd["epoch_var_note"]="varlmc roman epoch mags (single-epoch means per filter; scatter across filters NOT epoch var)"; recd["epoch_max_abs_log10_ratio"]=float(max(vals)-min(vals)) if len(vals)>1 else np.nan; recd["epoch_n"]=len(vals)
        rows.append(recd)
    R=pd.DataFrame(rows); R.to_csv(os.path.join(OUT,"matched_%s.csv"%field),index=False)
    summary.append("%s tiers: n=%d QSODOM=%d NONQSODOM=%d STRONGyes=%d STRONGno=%d STRONGnc=%d matched=%d matchedQSODOM=%d ring=%d"%(
        field,len(R),int(R.tier_qsodom.sum()),int((~R.tier_qsodom).sum()),int((R.tier_strong=="YES").sum()),int((R.tier_strong=="no").sum()),int((R.tier_strong=="NOT-CHECKED").sum()),int(R.matched.sum()),int((R.matched&R.tier_qsodom).sum()),int(R.ring_1_2.sum())))
    Msub=R[R.matched]
    if len(Msub):
        summary.append("%s recovery among matched: qsolocus=%d agnexpoch=%d dualagn=%d activeast=%d any_prior=%d"%(
            field,int(Msub.rec_qsolocus.sum()),int(Msub.rec_agnexpoch.sum()),int(Msub.rec_dualagn.sum()),int(Msub.rec_activeast.sum()),
            int((Msub.rec_qsolocus|Msub.rec_agnexpoch|Msub.rec_dualagn).sum())))
    allrows.append(R)
ALL=pd.concat(allrows,ignore_index=True) if allrows else pd.DataFrame()
ALL.to_csv(os.path.join(OUT,"matched_all.csv"),index=False)
UNK=ALL[ALL.matched & ((ALL.tier_strong=="YES")|ALL.tier_qsodom) & ~(ALL.rec_qsolocus|ALL.rec_agnexpoch|ALL.rec_dualagn)].copy()
UNK.to_csv(os.path.join(OUT,"unknowns_pre_simbad.csv"),index=False)
summary.append("UNKNOWN pre-SIMBAD (STRONG-or-QSODOM, Amendment A3) n=%d"%len(UNK))
summary.append("UNKNOWN QSODOM-only sub-tier n=%d"%int((ALL.matched & ALL.tier_qsodom & ~(ALL.rec_qsolocus|ALL.rec_agnexpoch|ALL.rec_dualagn)).sum()))
for prog,g in UNK.groupby("prog") if len(UNK) else []:
    summary.append(" unknown prog=%s n=%d STRONGyes=%d"%(prog,len(g),int((g.tier_strong=="YES").sum())))
open(os.path.join(OUT,"summary.txt"),"w").write("\n".join(lines+["---"]+summary)+"\n")
print("\n".join(summary))
