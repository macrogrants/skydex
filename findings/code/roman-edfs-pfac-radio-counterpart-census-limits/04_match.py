import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import json
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
OUT="work/muse_radiocounter"
def sep(ra1,dec1,ra2,dec2):
    return np.hypot((np.asarray(ra1)-np.asarray(ra2))*np.cos(np.deg2rad(dec1))*3600,(np.asarray(dec1)-np.asarray(dec2))*3600)
def ab(f): return 31.4-2.5*np.log10(f) if f and f>0 else np.nan
def unit(ra,dec):
    r=np.deg2rad(np.asarray(ra,float)); d=np.deg2rad(np.asarray(dec,float))
    return np.column_stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
RAD={"vlass":(2.0,5.0,"Ftot"),"racs_low":(5.0,20.0,"total")}
summary={}
for prog,cats in [("1062",["racs_low"]),("1084",["vlass"])]:
    near=pd.read_parquet(f"{OUT}/roman_near_{prog}.parquet")
    near["prim"]=(near.det_significance>=5)&(near.psf_flux>0)&(near.psf_flux/near.psf_flux_err>=3)
    prim=near[near.prim].copy()
    prim["ra_r"]=(prim.ra*3600).round().astype(int); prim["dec_r"]=(prim.dec*3600).round().astype(int)
    src=prim.groupby(["filt","ra_r","dec_r"],observed=True).agg(ra=("ra","median"),dec=("dec","median"),flux=("psf_flux","median"),is_extended=("is_extended","max"),semimajor=("semimajor","median"),nrows=("ra","size")).reset_index()
    src.to_csv(f"{OUT}/roman_sources_near_dedup_{prog}.csv",index=False)
    print(prog,"near dedup sources",len(src),src.groupby("filt").size().to_dict(),flush=True)
    pos=pd.read_csv(f"{OUT}/target_positions_{prog}.csv")
    # footprint test for shifted positions: reuse clean radio footprint via angular/square approx - use in_foot from 02 logic by nearest cell centre for 1084, square for 1062
    meta=pd.read_csv(f"work/highz/cat/{prog}/meta_0.csv").drop_duplicates("cell")
    rc=meta.ra_c.values.astype(float); dc=meta.dec_c.values.astype(float); ctree=cKDTree(unit(rc,dc))
    def in_foot(ra,dec):
        ra=np.asarray(ra,float); dec=np.asarray(dec,float)
        if prog=="1062":
            side=0.07330368973235579; ins=np.zeros(len(ra),bool)
            for i in range(0,len(ra),1000):
                half_ra=(side/2)/np.cos(np.deg2rad(dec[i:i+1000]))[:,None]
                ins[i:i+1000]=((np.abs(ra[i:i+1000,None]-rc[None,:])<=half_ra)&(np.abs(dec[i:i+1000,None]-dc[None,:])<=side/2)).any(axis=1)
            return ins
        dist,_=ctree.query(unit(ra,dec),k=1); ang=np.degrees(2*np.arcsin(np.clip(dist/2,0,1))); return ang<=0.055
    pos["in_footprint"]=in_foot(pos.ra.values,pos.dec.values)
    out=[]
    stree=cKDTree(unit(src.ra.values,src.dec.values))
    ftree={}
    for ff,g in src.groupby("filt",observed=True):
        ftree[str(ff)]=(g,cKDTree(unit(g.ra.values,g.dec.values)))
    def chord(arcsec): return 2*np.sin(np.deg2rad(arcsec/3600)/2)
    def ang_from_chord(d): return float(np.degrees(2*np.arcsin(np.clip(d/2,0,1)))*3600)
    for _,t in pos.iterrows():
        cat=str(t["cat"]); rp,ra_ann,_=RAD[cat]
        q=unit([t.ra],[t.dec])
        dist,idx=stree.query(q,k=1); j=int(idx[0]); smin=ang_from_chord(float(dist[0]))
        ball_p=stree.query_ball_point(q[0],r=chord(rp)); ball_a=stree.query_ball_point(q[0],r=chord(ra_ann))
        rec=dict(ridx=int(t.ridx),cat=cat,shift=int(t["shift"]),radio_id=str(t.radio_id),flux_mJy=float(t.flux_mJy),ra=float(t.ra),dec=float(t.dec),in_footprint=bool(t.in_footprint),sep_nearest=float(smin),n_prim_radius=int(len(ball_p)),n_annulus=int(len(ball_a)),match_prim=bool(smin<=rp),match_ann=bool(smin<=ra_ann))
        if int(t["shift"])==0:
            rec["roman_ra"]=float(src.ra.values[j]); rec["roman_dec"]=float(src.dec.values[j])
            filtinfo={}
            for ff,(g,gt) in ftree.items():
                dist2,idx2=gt.query(q,k=1); s2=ang_from_chord(float(dist2[0])); jj=int(idx2[0])
                if s2<=ra_ann:
                    rows=prim[prim.filt==ff]; rs=sep(g.ra.values[jj],g.dec.values[jj],rows.ra.values,rows.dec.values); rows=rows[rs<=1.5]
                    medflux=float(np.median(rows.psf_flux)) if len(rows) else float(g.flux.values[jj])
                    filtinfo[str(ff)]=dict(flux=medflux,mag=round(float(ab(medflux)),3),sep=float(s2),ra=float(g.ra.values[jj]),dec=float(g.dec.values[jj]),is_extended=bool(g.is_extended.values[jj]),semimajor=float(g.semimajor.values[jj]))
            rec["filtinfo_json"]=json.dumps(filtinfo)
        out.append(rec)
    O=pd.DataFrame(out); O.to_csv(f"{OUT}/match_all_{prog}.csv",index=False)
    R=O[O["shift"]==0].copy(); R.to_csv(f"{OUT}/match_real_{prog}.csv",index=False)
    # radio-start summary per flux bin
    def fluxbin(cat,f):
        if cat=="vlass": return "<1" if f<1 else "1-3" if f<3 else "3-10" if f<10 else ">10"
        return "<5" if f<5 else "5-20" if f<20 else ">20"
    O["fbin"]=[fluxbin(c,f) for c,f in zip(O["cat"],O.flux_mJy)]
    rs={}
    for (cat,fb),g in O.groupby(["cat","fbin"]):
        real=g[g["shift"]==0]; sh_infp=[int(g[(g["shift"]==sh)&(g.in_footprint)].match_prim.sum()) for sh in range(1,9)]
        rs[f"{cat}|{fb}"]=dict(n_real_infp=int(real.in_footprint.sum()),n_real=int(len(real)),match_prim_real=int(real.match_prim.sum()),match_prim_real_infp=int(real[real.in_footprint].match_prim.sum()),shifted_match_prim=sh_infp,shifted_mean=float(np.mean(sh_infp)) if sh_infp else None)
    # Roman-start denominator
    den=pd.read_parquet(f"{OUT}/roman_denom_rows_{prog}.parquet")
    colour_filt="f062" if prog=="1062" else "f106"
    def dedup(df):
        df=df.copy(); df["ra_r"]=(df.ra*3600).round().astype(int); df["dec_r"]=(df.dec*3600).round().astype(int)
        return df.groupby(["filt","ra_r","dec_r"],observed=True).agg(ra=("ra","median"),dec=("dec","median"),flux=("psf_flux","median"),is_extended=("is_extended","max"),semimajor=("semimajor","median"),nrows=("ra","size")).reset_index()
    dd=dedup(den); dd.to_csv(f"{OUT}/roman_denom_dedup_{prog}.csv",index=False)
    f158=dd[dd.filt.astype(str).str.lower()=="f158"].copy().reset_index(drop=True)
    cf=dd[dd.filt.astype(str).str.lower()==colour_filt].copy()
    f158["mag158"]=[ab(f) for f in f158.flux]
    # colour via nearest cf within 1.5
    if len(cf):
        # vectorised nearest
        ctree2=cKDTree(unit(cf.ra.values,cf.dec.values)); dist,idx=ctree2.query(unit(f158.ra.values,f158.dec.values),k=1)
        ang=np.degrees(2*np.arcsin(np.clip(dist/2,0,1)))*3600
        cmag=np.array([ab(f) for f in cf.flux.values[idx]])
        f158["colour"]=np.where(ang<=1.5,f158.mag158-cmag,np.nan)  # placeholder sign fixed below: colour = mag_colour - mag158
        f158["colour"]=np.where(ang<=1.5,cmag-f158.mag158.values,np.nan)
    else:
        f158["colour"]=np.nan
    # radio matched (real + shifts)
    SH=[(30,0),(-30,0),(0,30),(0,-30),(60,0),(-60,0),(0,60),(0,-60)]
    rstart={}
    for cat in cats:
        rp,ra_ann,_=RAD[cat]
        radio=pd.read_csv(f"{OUT}/radio_clean_{prog}_{cat}.csv")
        matched={}
        for si,(dra,ddec) in enumerate([(0,0)]+SH):
            rra=radio.ra_deg.values+dra/3600/np.cos(np.deg2rad(radio.dec_deg.values)); rdec=radio.dec_deg.values+ddec/3600
            rt=cKDTree(unit(rra,rdec)); dist,_=rt.query(unit(f158.ra.values,f158.dec.values),k=1)
            ang=np.degrees(2*np.arcsin(np.clip(dist/2,0,1)))*3600
            matched[si]=ang<=rp
        f158[f"match_{cat}"]=matched[0]
        def binsummary(col,edges):
            res={}
            vals=f158[col].values
            for bi in range(len(edges)-1):
                m=(vals>=edges[bi])&(vals<edges[bi+1]) if bi<len(edges)-2 else (vals>=edges[bi])&(vals<=edges[bi+1])
                if col=="mag158" and bi==0: m=vals<edges[bi+1]
                entry=dict(n=int(m.sum()),real=int((m&matched[0]).sum()),shifted=[int((m&matched[s]).sum()) for s in range(1,9)])
                entry["shifted_mean"]=float(np.mean(entry["shifted"])) if entry["shifted"] else None
                entry["frac_real"]=float(entry["real"]/entry["n"]) if entry["n"] else None
                res[f"{edges[bi]}-{edges[bi+1]}"]=entry
            return res
        rstart[cat]=dict(
            mag=binsummary("mag158",[-99,22,24,25,26,27,99]),
            colour=binsummary("colour",[-99,0.5,1.0,1.5,2.5,99]),
            colour_n_nan=int(f158.colour.isna().sum()),
            extended={str(k):dict(n=int((f158.is_extended.astype(bool)==bool(k)).sum()),real=int(((f158.is_extended.astype(bool)==bool(k))&matched[0]).sum()),shifted_mean=float(np.mean([int(((f158.is_extended.astype(bool)==bool(k))&matched[s]).sum()) for s in range(1,9)]))) for k in [True,False]},
            semimajor_median_matched=float(f158.loc[matched[0],"semimajor"].median()) if matched[0].sum() else None,
            semimajor_median_unmatched=float(f158.loc[~matched[0],"semimajor"].median()) if (~matched[0]).sum() else None,
            n_radio_clean=int(len(radio)),radius_prim=rp)
    f158.to_csv(f"{OUT}/roman_f158_denom_{prog}.csv",index=False)
    summ=dict(prog=prog,radio_start=rs,roman_start=rstart,n_f158_denom=int(len(f158)),n_dedup_allfilt=int(len(dd)))
    summary[prog]=summ; print(json.dumps(summ,indent=1)[:4000],flush=True)
    # bright matches
    bright=[]
    for cat in cats:
        rp,_,_=RAD[cat]; thr=10 if cat=="vlass" else 20
        sub=R[(R["cat"]==cat)&(R.match_prim)&(R.flux_mJy>thr)]
        for _,r in sub.iterrows(): bright.append(dict(prog=prog,cat=cat,radio_id=r.radio_id,flux_mJy=r.flux_mJy,ra=float(r.ra),dec=float(r.dec),sep=float(r.sep_nearest),roman_ra=r.roman_ra,roman_dec=r.roman_dec,filtinfo_json=r.filtinfo_json))
    pd.DataFrame(bright).to_csv(f"{OUT}/bright_matches_{prog}.csv",index=False)
    print(prog,"bright",len(bright),flush=True)
json.dump(summary,open(f"{OUT}/04_summary.json","w"),indent=1)
print("DONE")
