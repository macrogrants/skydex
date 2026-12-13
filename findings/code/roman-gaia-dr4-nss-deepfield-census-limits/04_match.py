import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Frozen matching (RULES.md 2026-12-13T05:30Z): propagate DR4 (epoch 2017.5) to Roman
# epoch, nearest master row <=1.0 arcsec. First pass uses field-median Roman epoch
# (mjd median) for propagation; exact per-row-epoch separation recomputed for matches.
# Shifted controls +-60 arcsec RA/Dec on propagated positions, identical matching.
import pandas as pd, numpy as np, json
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaia4nss/raw"); WORK=os.path.join(ROOT,"work/muse_gaia4nss")
REF_EPOCH=2017.5
BOXES={"1049":(149.58,150.91,1.61,2.94),"1062":(57.98,59.81,-49.93,-48.71),"1084":(261.07,267.35,72.27,73.91)}
CENTRES={"1049":(150.24,2.28),"1062":(58.89,-49.32),"1084":(264.21,73.09)}
MASTERS={"1049":"work/pm/cosmos/roman_master.parquet","1062":"work/pm/edfs1062/roman_master.parquet","1084":"work/ucd/p1084_p00/master.parquet"}
def roman_year(mjd): return 2000.0+(np.asarray(mjd,dtype=float)-51544.5)/365.25
def propagate(ra,dec,pmra,pmdec,dt):
    ra=np.asarray(ra,float); dec=np.asarray(dec,float)
    out_ra=ra + np.asarray(pmra,float)*dt/(3.6e6*np.cos(np.radians(dec)))
    out_dec=dec + np.asarray(pmdec,float)*dt/3.6e6
    return out_ra,out_dec
def tangent(ra,dec,ra0,dec0):
    x=(np.asarray(ra,float)-ra0)*np.cos(np.radians(dec0))*3600.0
    y=(np.asarray(dec,float)-dec0)*3600.0
    return np.column_stack([x,y])  # arcsec

def char_for_row(prog,row):
    # returns dict of filter->AB mag, sharp_med, ext_med, r50_med, pointlike
    mags={}; sharps=[]; exts=[]; r50s=[]
    if prog in ("1049","1062"):
        for c in row.index:
            if c.startswith("mag_f"):
                f=c.split("_")[-1][1:]  # mag_f062 -> "062" (bugfix 2026-12-13: was "f062")
                v=row[c]
                if pd.notna(v): mags[f]=float(v)
        if pd.notna(row.get("sharp")): sharps.append(float(row["sharp"]))
        if pd.notna(row.get("ext")): exts.append(float(row["ext"]))
        if pd.notna(row.get("r50")): r50s.append(float(row["r50"]))
        sharp_med=float(row["sharp"]) if pd.notna(row.get("sharp")) else np.nan
        ext_med=float(row["ext"]) if pd.notna(row.get("ext")) else np.nan
        pointlike=bool(pd.notna(row.get("ext")) and pd.notna(row.get("sharp")) and row["ext"]<=0.5 and 0.5<=row["sharp"]<=1.1)
        sn158=float(row["sn_f158"]) if "sn_f158" in row and pd.notna(row["sn_f158"]) else np.nan
        # conformance fix (Amendment A1): max sn over filters whose mag is finite
        sn_vals=[float(row[c]) for c in row.index if c.startswith("sn_f") and c.split("_")[-1][1:] in mags and pd.notna(row[c])]
        sn_any=max(sn_vals) if sn_vals else np.nan
    else:
        for c in row.index:
            if c.startswith("f_f") and not c.startswith("fwhm"):
                f=c.split("_")[-1][1:]  # f_f158 -> "158"
                v=row[c]
                if pd.notna(v) and v>0: mags[f]=31.4-2.5*np.log10(float(v))
            if c.startswith("sharp_f"):
                v=row[c]
                if pd.notna(v): sharps.append(float(v))
            if c.startswith("ext_f"):
                v=row[c]
                if pd.notna(v): exts.append(float(v))
            if c.startswith("r50_f"):
                v=row[c]
                if pd.notna(v): r50s.append(float(v))
        sharp_med=float(np.median(sharps)) if sharps else np.nan
        ext_med=float(np.median(exts)) if exts else np.nan
        pointlike=bool(sharps and exts and np.median(exts)<=0.5 and 0.3<=np.median(sharps)<=1.3)
        sn158=np.nan
        if "f_f158" in row and "e_f158" in row and pd.notna(row["f_f158"]) and pd.notna(row["e_f158"]) and row["e_f158"]>0:
            sn158=float(row["f_f158"]/row["e_f158"])
        sn_vals=[float(row["snmax_f%s"%f]) for f in mags if ("snmax_f%s"%f) in row and pd.notna(row["snmax_f%s"%f])]
        sn_any=max(sn_vals) if sn_vals else np.nan
    return mags,sharp_med,ext_med,(float(np.median(r50s)) if r50s else np.nan),pointlike,sn158,sn_any

# Load Gaia lists
bh=pd.read_csv(os.path.join(RAW,"bh_all.csv"))
exo=pd.read_csv(os.path.join(RAW,"exo_joined_all.csv"))
LISTS={}
# BH: keep key cols
bh2=bh.copy(); bh2["list"]="BH"
LISTS["BH"]=bh2
exo2=exo.copy(); exo2["list"]="EXO"; exo2["period"]=np.nan
LISTS["EXO"]=exo2
for lst,pre in [("NSS2","nss2"),("NSS2S","nss2s"),("NSSM","nssm")]:
    LISTS[lst]={}  # per-field frames loaded in loop

stats=[]; matches=[]; mags_long=[]
NNCOLS=["source_id","ra","dec","pmra","pmdec","parallax","period","eccentricity"]
for prog in ["1049","1062","1084"]:
    master=pd.read_parquet(os.path.join(ROOT,MASTERS[prog]))
    ra0,dec0=CENTRES[prog]
    med_year=float(np.median(roman_year(master["mjd"].dropna().values)))
    dt=med_year-REF_EPOCH
    print("%s master n=%d median roman_year=%.4f dt=%.3f"%(prog,len(master),med_year,dt),flush=True)
    tree=cKDTree(tangent(master["ra"].values,master["dec"].values,ra0,dec0))
    ra1,ra2,dec1,dec2=BOXES[prog]
    field_lists={}
    field_lists["BH"]=LISTS["BH"]; field_lists["EXO"]=LISTS["EXO"]
    for lst,pre in [("NSS2","nss2"),("NSS2S","nss2s"),("NSSM","nssm")]:
        p=os.path.join(RAW,"%s_%s.csv"%(pre,prog))
        if os.path.exists(p):
            d=pd.read_csv(p); d["list"]=lst; field_lists[lst]=d
        else:
            field_lists[lst]=pd.DataFrame(columns=NNCOLS+["list"])
    for lst,g in field_lists.items():
        if len(g)==0:
            stats.append(dict(list=lst,field=prog,in_box=0,pm_ok=0,matched_prop=0,matched_cattier=0,
                              characterized=0,pointlike=0,shift_RAp60=0,shift_RAm60=0,shift_DECp60=0,shift_DECm60=0,median_sep_prop=np.nan))
            print(lst,prog,"empty list frame",flush=True); continue
        gg=g.copy()
        has_pm=gg["pmra"].notna()&gg["pmdec"].notna()&gg["ra"].notna()&gg["dec"].notna()
        # propagated positions to median epoch (pm rows); catalogue tier uses ra/dec as-is
        pra,pdec=propagate(gg["ra"].values,gg["dec"].values,gg["pmra"].values,gg["pmdec"].values,dt)
        in_pm_box=has_pm.values & (pra>=ra1)&(pra<=ra2)&(pdec>=dec1)&(pdec<=dec2)
        in_cat_box=(~has_pm.values) & (gg["ra"].values>=ra1)&(gg["ra"].values<=ra2)&(gg["dec"].values>=dec1)&(gg["dec"].values<=dec2)
        # NOTE frozen count basis: in_box = propagated-in-box (pm tier) + catalogue-in-box (2p tier)
        def match_positions(qra,qdec):
            xy=tangent(qra,qdec,ra0,dec0)
            xy=np.nan_to_num(xy,nan=1e9,posinf=1e9,neginf=-1e9)  # pm-less rows: prop tier never matches
            dist,idx=tree.query(xy,k=1)
            return dist,idx
        dist_p,idx_p=match_positions(pra,pdec)
        dist_c,idx_c=match_positions(gg["ra"].values,gg["dec"].values)
        matched_p=in_pm_box & (dist_p<=1.0)
        matched_c=in_cat_box & (dist_c<=1.0)
        # shifted controls on pm-tier in-box rows
        shift_counts={}
        base_ra,base_dec=pra.copy(),pdec.copy()
        for sname,(dra,ddec) in {"RAp60":(60/np.cos(np.radians(dec0)),0),"RAm60":(-60/np.cos(np.radians(dec0)),0),
                                  "DECp60":(0,60),"DECm60":(0,-60)}.items():
            sra=base_ra+dra/3600.0; sdec=base_dec+ddec/3600.0
            dd,_=match_positions(sra,sdec)
            shift_counts[sname]=int((in_pm_box & (dd<=1.0)).sum())
        n_char=0; n_point=0
        for i in np.where(matched_p|matched_c)[0]:
            tier="prop" if matched_p[i] else "catalogue2p"
            midx=int(idx_p[i]) if tier=="prop" else int(idx_c[i])
            sep=float(dist_p[i]) if tier=="prop" else float(dist_c[i])
            rrow=master.iloc[midx]
            # exact per-row epoch separation for prop tier
            if tier=="prop":
                dt_i=float(roman_year([rrow["mjd"]])[0]-REF_EPOCH)
                era,edec=propagate([gg["ra"].values[i]],[gg["dec"].values[i]],[gg["pmra"].values[i]],[gg["pmdec"].values[i]],dt_i)
                ex=(era[0]-rrow["ra"])*np.cos(np.radians(rrow["dec"]))*3600; ey=(edec[0]-rrow["dec"])*3600
                sep_exact=float(np.hypot(ex,ey))
            else:
                sep_exact=sep
            mags,sharp_med,ext_med,r50_med,pointlike,sn158,sn_any=char_for_row(prog,rrow)
            # frozen+RULES text: >=1 filter finite mag and sn>=5 in F158 or deepest available filter
            characterized=bool(mags and pd.notna(sn_any) and sn_any>=5)
            if characterized: n_char+=1
            if pointlike: n_point+=1
            rec=dict(list=lst,field=prog,tier=tier,source_id=int(gg["source_id"].values[i]),
                     gaia_ra=float(gg["ra"].values[i]),gaia_dec=float(gg["dec"].values[i]),
                     pmra=float(gg["pmra"].values[i]) if pd.notna(gg["pmra"].values[i]) else np.nan,
                     pmdec=float(gg["pmdec"].values[i]) if pd.notna(gg["pmdec"].values[i]) else np.nan,
                     period=float(gg["period"].values[i]) if "period" in gg and pd.notna(gg["period"].values[i]) else np.nan,
                     roman_rid=int(rrow["rid"]) if "rid" in rrow and pd.notna(rrow["rid"]) else np.nan,
                     roman_ra=float(rrow["ra"]),roman_dec=float(rrow["dec"]),roman_mjd=float(rrow["mjd"]),
                     sep_arcsec=sep_exact,sep_median_epoch_arcsec=float(sep),
                     sep_unprop_arcsec=float(dist_c[i]),
                     mag_f158=mags.get("158",np.nan),mag_f062=mags.get("062",np.nan),mag_f106=mags.get("106",np.nan),
                     mag_f129=mags.get("129",np.nan),mag_f184=mags.get("184",np.nan),mag_f087=mags.get("087",np.nan),
                     sharp_med=sharp_med,ext_med=ext_med,r50_med=r50_med,nn=float(rrow["nn"]) if "nn" in rrow and pd.notna(rrow["nn"]) else np.nan,
                     nexp=float(rrow["nexp"]) if "nexp" in rrow and pd.notna(rrow["nexp"]) else np.nan,
                     nep=float(rrow["nep"]) if "nep" in rrow and pd.notna(rrow["nep"]) else np.nan,
                     sn_f158=sn158,sn_any=float(sn_any),characterized=characterized,pointlike=pointlike,
                     median_roman_year_used=med_year)
            # list-specific catalogue fields quoted verbatim
            if lst=="BH":
                for c in ["gaia_black_hole_candidate_id","gaia_black_hole_name","confidence_level","subtype","solution_type","m1","m2","phot_g_mean_mag","bp_rp","eccentricity"]:
                    rec["cat_"+c]=gg[c].values[i] if c in gg else np.nan
            elif lst=="EXO":
                for c in ["gaia_candidate_id","gaia_confirmed_id","known_system","origin","solution_type","phot_g_mean_mag","bp_rp"]:
                    rec["cat_"+c]=gg[c].values[i] if c in gg else np.nan
            else:
                for c in ["solution_id","solution_type","subtype","parallax","mass_function","significance","gof","eccentricity"]:
                    rec["cat_"+c]=gg[c].values[i] if c in gg else np.nan
                if lst=="NSSM" and "period2" in gg: rec["cat_period2"]=gg["period2"].values[i]
            matches.append(rec)
            for f,mv in mags.items():
                mags_long.append(dict(list=lst,field=prog,source_id=rec["source_id"],roman_rid=rec["roman_rid"],filter=f,ab_mag=mv))
        seps=[m["sep_arcsec"] for m in matches if m["list"]==lst and m["field"]==prog and m["tier"]=="prop"]
        stats.append(dict(list=lst,field=prog,in_box=int(in_pm_box.sum()+in_cat_box.sum()),
                          pm_ok=int(in_pm_box.sum()),matched_prop=int(matched_p.sum()),matched_cattier=int(matched_c.sum()),
                          characterized=int(n_char),pointlike=int(n_point),
                          shift_RAp60=shift_counts["RAp60"],shift_RAm60=shift_counts["RAm60"],
                          shift_DECp60=shift_counts["DECp60"],shift_DECm60=shift_counts["DECm60"],
                          median_sep_prop=float(np.median(seps)) if seps else np.nan,
                          median_roman_year=med_year,list_total_rows=len(g)))
        print("%s %s in_box=%d matched_prop=%d cattier=%d char=%d point=%d shifts=%s medsep=%s"%(
            lst,prog,stats[-1]["in_box"],stats[-1]["matched_prop"],stats[-1]["matched_cattier"],n_char,n_point,shift_counts,
            ("%.4f"%np.median(seps)) if seps else "NA"),flush=True)

M=pd.DataFrame(matches); S=pd.DataFrame(stats)
M.to_csv(os.path.join(WORK,"matches_all.csv"),index=False)
pd.DataFrame(mags_long).to_csv(os.path.join(WORK,"mags_long.csv"),index=False)
S.to_csv(os.path.join(WORK,"match_stats.csv"),index=False)
print(S.to_string(index=False))
print("matches total",len(M))
if len(M):
    print(M.groupby(["list","field","tier"]).size())
    print("sep_prop median overall", M.loc[M.tier=="prop","sep_arcsec"].median())
