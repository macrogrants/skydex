import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, math, glob
import pandas as pd, numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0,"code/muse_gaiadr41007spec"); import taplib
ROOT="."; RAW="work/muse_gaiadr41007spec/raw"; OUT="work/muse_gaiadr41007spec"
BOX=(293.55,295.30,45.80,46.90)
def load(p):
    if not os.path.exists(p): return None
    try: return pd.read_csv(p,dtype={"source_id":str})
    except Exception: return None
def num(s): return pd.to_numeric(s,errors="coerce")
def clip(df):
    if df is None or len(df)==0: return df
    m=(num(df.ra)>=BOX[0])&(num(df.ra)<=BOX[1])&(num(df.dec)>=BOX[2])&(num(df.dec)<=BOX[3])
    return df[m].copy()
parts=[]
for pat,kind in [("tile_gal_*.csv","GALAXY"),("tile_qso_*.csv","QSO")]:
    fs=[load(p) for p in sorted(glob.glob(RAW+"/"+pat))]
    fs=[clip(f) for f in fs if f is not None and len(f)]
    if fs:
        m=pd.concat(fs).drop_duplicates(subset=["source_id"]).copy(); m["src_table"]=kind.lower()+"_tiles"; parts.append(m)
    print(kind,"tiles clipped dedup n=",0 if not fs else len(m),flush=True)
gal=next((p for p in parts if "galaxy" in str(p.src_table.iloc[0]) if len(p)),None)
qso=next((p for p in parts if "qso" in str(p.src_table.iloc[0]) if len(p)),None)
gumgal=clip(load(RAW+"/foot_gumgalaxy.csv")); gumqso=clip(load(RAW+"/foot_gumqso.csv"))
if gumgal is not None and len(gumgal): gumgal["src_table"]="gum_galaxy"
if gumqso is not None and len(gumqso): gumqso["src_table"]="gum_qso"
print("gumgal",0 if gumgal is None else len(gumgal),"gumqso",0 if gumqso is None else len(gumqso),flush=True)
# unified spec catalogue (one row per source_id; class per frozen order using probs where present)
ids=set()
for d in (gal,qso,gumgal,gumqso):
    if d is not None and len(d): ids.update(d.source_id.astype(str))
def idxmap(df):
    if df is None or len(df)==0: return {}
    return {str(r.source_id):r for _,r in df.drop_duplicates("source_id").iterrows()}
mg,mq,mgg,mgq=idxmap(gal),idxmap(qso),idxmap(gumgal),idxmap(gumqso)
rows=[]
for sid in sorted(ids):
    tables=[]; pg=np.nan; pq=np.nan; z=np.nan; zlo=np.nan; zhi=np.nan; zprob=np.nan; ra=np.nan; dec=np.nan; G=np.nan; pmra=0.0; pmdec=0.0; ref=np.nan; label=""
    def gv(r,c):
        try: return float(r.get(c,np.nan))
        except Exception: return np.nan
    if sid in mg: tables.append("galaxy_candidates"); r=mg[sid]; pg=gv(r,"classprob_dsc_combmod_galaxy"); pq=gv(r,"classprob_dsc_combmod_quasar"); ra,dec,G,pmra,pmdec,ref=gv(r,"ra"),gv(r,"dec"),gv(r,"phot_g_mean_mag"),gv(r,"pmra"),gv(r,"pmdec"),gv(r,"ref_epoch"); label=str(r.get("classlabel_dsc_joint",""))
    if sid in mq: tables.append("qso_candidates"); r=mq[sid]; pq2=gv(r,"classprob_dsc_combmod_quasar"); pg2=gv(r,"classprob_dsc_combmod_galaxy")
    if sid in mgg: tables.append("gum_galaxy")
    if sid in mgq: tables.append("gum_qso")
    # class
    hasg=sid in mg or sid in mgg; hasq=sid in mq or sid in mgq
    if hasg and hasq:
        if pd.notna(pg) and pd.notna(pq) and abs(pg-pq)<=0.1: cls="AMBIG"
        elif pd.notna(pg) and pd.notna(pq): cls="QSO" if pq>=pg else "GALAXY"
        else: cls="AMBIG"
    elif hasq: cls="QSO"
    else: cls="GALAXY"
    # fill position/pm from any source
    for mp in (mq,mgg,mgq):
        if sid in mp and not pd.notna(ra):
            r=mp[sid]; ra,dec=gv(r,"ra"),gv(r,"dec"); pmra,pmdec=gv(r,"pmra"),gv(r,"pmdec"); ref=gv(r,"ref_epoch") if "ref_epoch" in r else np.nan; G=gv(r,"phot_g_mean_mag") if "phot_g_mean_mag" in r else gv(r,"mag_g")
    if sid in mgg and not pd.notna(G): G=gv(mgg[sid],"mag_g")
    if sid in mgq and not pd.notna(G): G=gv(mgq[sid],"mag_g")
    # z preference: winning class table, qso first for AMBIG
    if cls in ("QSO","AMBIG") and sid in mq:
        r=mq[sid]; z,zlo,zhi,zprob=gv(r,"redshift_qsoc"),gv(r,"redshift_qsoc_lower"),gv(r,"redshift_qsoc_upper"),gv(r,"redshift_qsoc_prob")
    if not pd.notna(z) and cls=="GALAXY" and sid in mg:
        r=mg[sid]; z,zlo,zhi=gv(r,"redshift_ugc"),gv(r,"redshift_ugc_lower"),gv(r,"redshift_ugc_upper")
    if not pd.notna(z) and sid in mg and cls=="AMBIG":
        r=mg[sid]; z,zlo,zhi=gv(r,"redshift_ugc"),gv(r,"redshift_ugc_lower"),gv(r,"redshift_ugc_upper")
    if not pd.notna(z):
        if sid in mgg: z=gv(mgg[sid],"redshift")
        elif sid in mgq: z=gv(mgq[sid],"redshift")
    rows.append(dict(source_id=sid,ra=ra,dec=dec,phot_g=G,pmra=pmra,pmdec=pmdec,ref_epoch=ref,dr4_class=cls,tables=";".join(tables),prob_galaxy=pg,prob_quasar=pq,z=z,z_lower=zlo,z_upper=zhi,zprob=zprob,label=label))
    if sid in mq: rows[-1]["prob_quasar"]=gv(mq[sid],"classprob_dsc_combmod_quasar"); rows[-1]["prob_galaxy"]=gv(mq[sid],"classprob_dsc_combmod_galaxy") if not pd.notna(pg) else pg
S=pd.DataFrame(rows)
# propagation (frozen)
pra=S.ra.to_numpy(float).copy(); pdec=S.dec.to_numpy(float).copy()
pmra=num(S.pmra).fillna(0).to_numpy(float); pmdec=num(S.pmdec).fillna(0).to_numpy(float)
ref=num(S.ref_epoch).to_numpy(float); dt=np.where(np.isfinite(ref),2026.87-ref,10.8)
m=(np.abs(pmra)>10)|(np.abs(pmdec)>10)
pdec[m]+=(pmdec[m]*dt[m]/1000.0)/3600.0; pra[m]+=(pmra[m]*dt[m]/1000.0)/3600.0/np.cos(np.radians(pdec[m]))
S["ra_prop"]=pra; S["dec_prop"]=pdec; S["propagated"]=m
# Roman trees
def tree_xy(ra,dec,scale): return cKDTree(np.c_[np.asarray(ra,float)*scale,np.asarray(dec,float)])
scale=math.cos(math.radians(46.4))
orph=pd.read_parquet("work/muse_1007orphan/sample_1007.parquet")
ot=tree_xy(orph.ra,orph.dec,scale)
rall=pd.read_parquet("work/muse_1007nss/roman_all.parquet",columns=["ra_psf","dec_psf","psf_flux","psf_flux_err","sharpness","is_extended","filt","exp","det"])
_n0=len(rall); _fin=np.isfinite(pd.to_numeric(rall.ra_psf,errors="coerce").to_numpy(float))&np.isfinite(pd.to_numeric(rall.dec_psf,errors="coerce").to_numpy(float))
rall=rall[_fin].reset_index(drop=True)
print(f"R-all finite-coord rows {len(rall)}/{_n0} (dropped {int(_n0-len(rall))} non-finite; mechanics fix 2026-12-14, cannot match)",flush=True)
rt=tree_xy(rall.ra_psf,rall.dec_psf,scale)
rall_mag=31.4-2.5*np.log10(pd.to_numeric(rall.psf_flux,errors="coerce").to_numpy(float))
def match_block(ras,decs,label):
    pts=np.c_[np.asarray(ras,float)*scale,np.asarray(decs,float)]
    d_o,i_o=ot.query(pts,k=1); sep_o=d_o*3600
    d_r,i_r=rt.query(pts,k=1); sep_r=d_r*3600
    # counts within 1as in R-all (query_ball may be heavy for 0 rows fine)
    cnts=np.zeros(len(pts),dtype=int)
    if len(pts):
        for k,idxs in enumerate(rt.query_ball_point(pts,r=1.0/3600)):
            cnts[k]=len(idxs)
    return sep_o,i_o,sep_r,i_r,cnts
for tag,ras,decs in [("real",S.ra_prop,S.dec_prop),("shdec",S.ra_prop,S.dec_prop+60/3600),("shra",S.ra_prop+(60/3600)/np.cos(np.radians(S.dec_prop)),S.dec_prop)]:
    so,io_,sr,ir,cn=match_block(ras,decs,tag)
    S[f"sep_orph_{tag}"]=so; S[f"sep_rall_{tag}"]=sr
    if tag=="real":
        S["orph_rid"]=orph.rid.to_numpy(int)[io_] if len(orph) else np.nan
        S["orph_ra"]=orph.ra.to_numpy(float)[io_]; S["orph_dec"]=orph.dec.to_numpy(float)[io_]; S["orph_mag"]=orph.mag.to_numpy(float)[io_]
        S["orph_sharp"]=orph.sharp_med.to_numpy(float)[io_]; S["orph_nnd"]=orph.nn_arcsec.to_numpy(float)[io_]
        S["orph_ndet"]=orph.n_det.to_numpy(float)[io_]; S["orph_nvisits"]=orph.n_visits.to_numpy(float)[io_] if "n_visits" in orph else np.nan
        S["orph_best_exp"]=orph.best_exp.astype(str).to_numpy()[io_]; S["orph_best_det"]=orph.best_det.to_numpy()[io_]; S["orph_best_x"]=orph.best_x.to_numpy(float)[io_]; S["orph_best_y"]=orph.best_y.to_numpy(float)[io_]
        S["rall_filt"]=rall.filt.astype(str).to_numpy()[ir]; S["rall_exp"]=rall.exp.astype(str).to_numpy()[ir]; S["rall_det"]=rall.det.to_numpy()[ir]
        S["rall_mag"]=rall_mag[ir]; S["rall_isext"]=rall.is_extended.to_numpy()[ir]; S["rall_n_1as"]=cn
S.to_csv(OUT+"/spec_catalogue.csv",index=False)
# supporting ap_class/gravlens for Roman-matched (real <=1as orphan) ids, chunked 1000
cand_ids=sorted(S.loc[S.sep_orph_real<=1.0,"source_id"].astype(str).unique().tolist())
lines=[f"spec catalogue n={len(S)} classes={S.dr4_class.value_counts().to_dict()}",
 f"tables rows gal_tiles={0 if gal is None else len(gal)} qso_tiles={0 if qso is None else len(qso)} gumgal={0 if gumgal is None else len(gumgal)} gumqso={0 if gumqso is None else len(gumqso)}",
 f"Roman real: orph<=1as {int((S.sep_orph_real<=1).sum())} rall<=1as {int((S.sep_rall_real<=1).sum())} both {int(((S.sep_orph_real<=1)&(S.sep_rall_real<=1)).sum())}",
 f"shift_dec60: orph<=1as {int((S.sep_orph_shdec<=1).sum())} rall<=1as {int((S.sep_rall_shdec<=1).sum())}",
 f"shift_ra60: orph<=1as {int((S.sep_orph_shra<=1).sum())} rall<=1as {int((S.sep_rall_shra<=1).sum())}",
 f"ring1-2as orph {int(((S.sep_orph_real>1)&(S.sep_orph_real<=2)).sum())}"]
sup=[]
sup_ids=cand_ids
for tbl,cols in [("ap_class","source_id,classlabel_dsc_joint,classprob_dsc_combmod_star,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_quasar"),("grav_lens_redshift","source_id,redshift_ugc,redshift_qsoc,redshift_qsoc_prob")]:
    got=[]
    for a in range(0,len(sup_ids),1000):
        chunk=sup_ids[a:a+1000]
        if not chunk: break
        q=f"SELECT {cols} FROM gaiadr4.{tbl} WHERE source_id IN ({','.join(chunk)})"
        df=taplib.tapdf(q)
        if df is not None and len(df): got.append(df)
        print(f"support {tbl} chunk{a//1000} n={0 if df is None else len(df)} mode={taplib.MODE[0]}",flush=True)
    if got:
        g=pd.concat(got); g.to_csv(OUT+f"/support_{tbl}.csv",index=False); sup.append(f"{tbl} n={len(g)}")
    else: sup.append(f"{tbl} n=0/NOT CHECKED")
lines+=sup
# merge supporting into catalogue copy in place
for tbl,prefix in [("ap_class","apc"),("grav_lens_redshift","gl")]:
    p=OUT+f"/support_{tbl}.csv"
    if os.path.exists(p):
        d=pd.read_csv(p,dtype={"source_id":str}); d.columns=[prefix+"_"+c if c!="source_id" else c for c in d.columns]
        S=S.merge(d,on="source_id",how="left")
S.to_csv(OUT+"/spec_catalogue.csv",index=False)
open(OUT+"/match_summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines)); print("MATCH_DONE")
