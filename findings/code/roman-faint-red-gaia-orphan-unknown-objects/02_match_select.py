import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# DR3+DR4 propagated matching for faint parents (thresholds from thresholds.json,
# written at RULES freeze BEFORE this script was run). Clean orphan = no
# primary (<=1arcsec propagated) match in EITHER release and no catalogue
# neighbour <=5arcsec in either release. Shifted +-60arcsec controls.
# Predicted G calibrated on DR4-matched sample per field (colour primary).
import json, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

TH=json.load(open("work/muse_romanredorphan/thresholds.json"))
print("THRESHOLDS",TH,flush=True)
DEEP_GAIA={"DR3":("work/muse_gaiaorphans/gaia/gaia_{p}.csv",2016.0),
           "DR4":("work/muse_gaia4new/gaia/gaia4_{p}.csv",2017.5)}
def load_gaia(tag,pg):
    if pg=="LMC":
        f=f"work/muse_romanredorphan/gaia/gaia_{tag}_LMC.csv"; refe=2016.0 if tag=="DR3" else 2017.5
    else:
        f,refe=DEEP_GAIA[tag][0].format(p=pg),DEEP_GAIA[tag][1]
    G=pd.read_csv(f,dtype={"source_id":str})
    if "ref_epoch" not in G: G["ref_epoch"]=refe
    return G
def match(S,G,ref_med_yr,dra=0.0,ddec=0.0):
    dec0=np.radians(np.median(S.dec.values))
    yr=ref_med_yr
    dt=float(yr)-G.ref_epoch.values.astype(float) if "ref_epoch" in G else float(yr)-2016.0
    if np.isscalar(dt): dt=np.full(len(G),dt)
    haspm=np.isfinite(G.pmra.values)&np.isfinite(G.pmdec.values)
    gra=G.ra.values.copy(); gdec=G.dec.values.copy()
    gra[haspm]+=(G.pmra.values[haspm]*dt[haspm]/3.6e6)/np.cos(np.radians(G.dec.values[haspm]))
    gdec[haspm]+=G.pmdec.values[haspm]*dt[haspm]/3.6e6
    ra=S.ra.values+dra/3600.0/np.cos(dec0); dec=S.dec.values+ddec/3600.0
    def nn(cra,cdec):
        t=cKDTree(np.column_stack([cra*np.cos(dec0),cdec]))
        d,i=t.query(np.column_stack([ra*np.cos(dec0),dec]))
        return d*3600.0,i
    dprop,ip=nn(gra,gdec); dcat,ic=nn(G.ra.values,G.dec.values)
    return dprop,dcat,ip,ic,haspm

def colour_of(S,pg):
    if pg=="1049": return S["c062_158"].values if "c062_158" in S else (S.mag_f062-S.mag_f158).values
    if pg=="1062": return S["c106_184"].values
    if pg=="1084": return S["c106_184"].values
    return S["c106_184"].values

controls=[]; counts=[]; finalists=[]
for pg in ["1049","1062","1084","LMC"]:
    S=pd.read_parquet(f"work/muse_romanredorphan/parent_{pg}.parquet")
    if "c062_158" not in S: S["c062_158"]=S.mag_f062-S.mag_f158
    if "c106_184" not in S and "mag_f106" in S: S["c106_184"]=S.mag_f106-S.mag_f184
    if "c106_158" not in S and "mag_f106" in S: S["c106_158"]=S.mag_f106-S.mag_f158
    if pg=="LMC": S["fid"]=np.arange(len(S))
    if "fid" not in S: S["fid"]=S["rid"]
    if pg in ("1049","1062") and "mjd" in S:
        yrs=2000.0+(S["mjd"].values-51544.5)/365.25; medyr=float(np.nanmedian(yrs))
    elif pg=="1084": medyr=2000.0+(61340.0-51544.5)/365.25
    else: medyr=2026.86
    print(pg,"parent",len(S),"medyr",round(medyr,2),flush=True)
    G3=load_gaia("DR3",pg); G4=load_gaia("DR4",pg)
    print(" gaia rows DR3",len(G3),"DR4",len(G4),flush=True)
    red=TH[pg]["red"]; blue=TH[pg]["blue"]
    prim=colour_of(S,pg)
    S["_prim"]=prim
    S["_extreme"]=np.where(prim>=red,"red",np.where(prim<=blue,"blue","none"))
    S["_magbin"]=pd.cut(S.mag_f158,[20,21,22,23],labels=["20-21","21-22","22-23"]).astype(str)
    out=pd.DataFrame({"field":pg,"rid":S["rid"].values,"fid":S["fid"].values,"ra":S.ra.values,"dec":S.dec.values,
                      "mag_f158":S.mag_f158.values,"prim_colour":prim,"extreme":S["_extreme"].values,"magbin":S["_magbin"].values})
    for c in [x for x in S.columns if x.startswith(("mag_f","c0","c1","sn_f"))]:
        out[c]=S[c].values
    for tag,G in [("dr3",G3),("dr4",G4)]:
        dp,dc,ip,ic,haspm=match(S,G,medyr)
        out[f"{tag}_dprop1"]=dp; out[f"{tag}_dcat"]=dc
        out[f"{tag}_id"]=G.source_id.values[ip]
        out[f"{tag}_gmag"]=G.phot_g_mean_mag.values[ip] if "phot_g_mean_mag" in G else np.nan
        out[f"{tag}_haspm"]=haspm[ip]
    out["matched1_any"]= (out.dr3_dprop1<=1.0)|(out.dr4_dprop1<=1.0)
    out["ext5_any"]= (out.dr3_dcat<=5.0)|(out.dr4_dcat<=5.0)
    out["clean_orphan"]= (~out.matched1_any)&(~out.ext5_any)
    # predicted G from DR4-matched calibration on primary colour
    M=out[(out.dr4_dprop1<=1.0)&np.isfinite(out.prim_colour)&np.isfinite(out.dr4_gmag)].copy()
    M["off"]=M.dr4_gmag-M.mag_f158
    pred=np.full(len(out),np.nan)
    if len(M)>=100:
        nbins=int(max(5,min(20,len(M)//30)))
        bins=np.unique(np.quantile(M.prim_colour,np.linspace(0,1,nbins+1)))
        cen=[]; med=[]
        for lo,hi in zip(bins[:-1],bins[1:]):
            m=(M.prim_colour>=lo)&(M.prim_colour<=hi)
            if m.sum()>=10: cen.append(M.prim_colour[m].median()); med.append(M.off[m].median())
        if len(cen)<3:
            print(" WARNING predG calib bins<3 for",pg,"matched",len(M),flush=True); cen=[]; med=[]
        cen=np.array(cen); med=np.array(med)
        if len(cen)>=3:
            cc=out.prim_colour.values; okc=np.isfinite(cc)
            off=np.full(len(out),np.nan); off[okc]=np.interp(cc[okc],cen,med)
            hi=cc>cen[-1]
            sl=(med[-1]-med[-3])/(cen[-1]-cen[-3]); off[hi]=med[-1]+sl*(cc[hi]-cen[-1])
            lo=cc<cen[0]; sl0=(med[2]-med[0])/(cen[2]-cen[0]); off[lo]=med[0]+sl0*(cc[lo]-cen[0])
            pred=out.mag_f158.values+off
            print(" ",pg,"predG calib matched",len(M),"nbins",nbins,"colour range",round(cen.min(),3),round(cen.max(),3),"off range",round(med.min(),3),round(med.max(),3),flush=True)
    out["pred_G_dr4cal"]=pred
    out.to_parquet(f"work/muse_romanredorphan/match_{pg}.parquet",index=False)
    # controls: real + 4 shifts, clean-orphan fractions by magbin x extreme
    shifts=[("real",0,0),("E60",60,0),("W60",-60,0),("N60",0,60),("S60",0,-60)]
    for name,dra,ddec in shifts:
        if name=="real":
            co=out.clean_orphan.values; m1=out.matched1_any.values
        else:
            flags=[]
            for G in (G3,G4):
                dp,dc,ip,ic,hp=match(S,G,medyr,dra,ddec)
                flags.append((dp<=1.0)|(dc<=5.0))
            co=~(flags[0]|flags[1]); m1=flags[0]|flags[1]
        df=pd.DataFrame({"magbin":S["_magbin"].values,"extreme":S["_extreme"].values,"orph":co,"m1":m1})
        for (mb,ex),g in df.groupby(["magbin","extreme"]):
            controls.append(dict(field=pg,shift=name,magbin=mb,extreme=ex,n=len(g),n_clean_orphan=int(g.orph.sum()),
                                 frac_orphan=float(g.orph.mean()),n_matched1ext=int(g.m1.sum())))
        controls.append(dict(field=pg,shift=name,magbin="ALL",extreme="ALL",n=len(df),n_clean_orphan=int(co.sum()),
                             frac_orphan=float(co.mean()),n_matched1ext=int(m1.sum())))
        print(" ",pg,name,"clean orphans",int(co.sum()),"/",len(S),flush=True)
    # counts
    for ex in ["red","blue","none"]:
        sub=out[out.extreme==ex]
        counts.append(dict(field=pg,extreme=ex,n=len(sub),n_clean_orphan=int(sub.clean_orphan.sum()),
                           n_orphan_predG_lt215=int(((sub.clean_orphan)&(sub.pred_G_dr4cal<21.5)).sum()),
                           n_orphan_predG_ge215=int(((sub.clean_orphan)&(sub.pred_G_dr4cal>=21.5)).sum())))
    # finalists: clean orphans, extreme, brightest first, top5 per direction
    cand=out[(out.clean_orphan)&(out.extreme.isin(["red","blue"]))].copy()
    cand=cand.sort_values(["mag_f158","ra","dec"])
    for ex in ["red","blue"]:
        top=cand[cand.extreme==ex].head(5).copy()
        top["stratum"]=f"{pg}_{ex}"
        finalists.append(top)
        print(" finalists",pg,ex,len(top),flush=True)
        if len(top): print(top[["rid","ra","dec","mag_f158","prim_colour","pred_G_dr4cal","dr3_dprop1","dr4_dprop1"]].to_string(index=False),flush=True)

F=pd.concat(finalists,ignore_index=True) if finalists else pd.DataFrame()
F=F.sort_values(["field","extreme","mag_f158"]).reset_index(drop=True)
F["fid_str"]=[f"{r.field}-{int(r.fid) if pd.notna(r.fid) else -1}" for r in F.itertuples()]
F.to_csv("work/muse_romanredorphan/finalists.csv",index=False)
pd.DataFrame(controls).to_csv("work/muse_romanredorphan/controls.csv",index=False)
pd.DataFrame(counts).to_csv("work/muse_romanredorphan/counts.csv",index=False)
with open("work/muse_romanredorphan/match_summary.txt","w") as fh:
    fh.write("COUNTS\n"+pd.DataFrame(counts).to_string(index=False)+"\n\nCONTROLS ALL\n")
    fh.write(pd.DataFrame(controls).query("magbin=='ALL' and extreme=='ALL'").to_string(index=False)+"\n\nFINALISTS\n")
    fh.write(F.to_string(index=False)+"\n")
print("FINALISTS total",len(F),flush=True)
print(pd.DataFrame(counts).to_string(index=False),flush=True)
print("MATCH DONE")
