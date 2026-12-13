import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Frozen matching (RULES 2026-12-13T16:00Z): propagate DR4 2017.5 -> Roman median epoch
# (median footprint_det MJD), nearest obj.parquet (F146 master) row <=1.0 arcsec.
# Tier P propagated / Tier C catalogue (no pm). Shifted +-60" controls on Tier P.
# Characterized: finite mag & snr>=5. Point-like: ext<=0.5 & 0.5<=sharp<=1.1.
import pandas as pd, numpy as np, json
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_kepnss4/raw"); WORK=os.path.join(ROOT,"work/muse_kepnss4")
REF=2017.5; BOX=(279.18,302.10,36.38,52.76); CENTRE=(290.7,44.5)
def roman_year(mjd): return 2000.0+(np.asarray(mjd,float)-51544.5)/365.25
def propagate(ra,dec,pmra,pmdec,dt):
    ra=np.asarray(ra,float); dec=np.asarray(dec,float)
    return (ra+np.asarray(pmra,float)*dt/(3.6e6*np.cos(np.radians(dec))),
            dec+np.asarray(pmdec,float)*dt/3.6e6)
def tangent(ra,dec,ra0,dec0):
    return np.column_stack([(np.asarray(ra,float)-ra0)*np.cos(np.radians(dec0))*3600.0,
                            (np.asarray(dec,float)-dec0)*3600.0])
fp=pd.read_csv(os.path.join(ROOT,"work/pm/kepler1087/footprint_det.csv"))
med_mjd=float(fp.mjd.median()); med_year=float(roman_year([med_mjd])[0]); dt=med_year-REF
print("median MJD %.2f roman_year %.4f dt %.3f"%(med_mjd,med_year,dt),flush=True)
master=pd.read_parquet(os.path.join(ROOT,"work/pm/kepler1087/obj.parquet"),
    columns=["rra","rdec","tR","mag","snr","sharp","ext","fwhm","ndate","nDetections","idx"])
print("master n=%d"%len(master),flush=True)
ra0,dec0=CENTRE
tree=cKDTree(tangent(master.rra.values,master.rdec.values,ra0,dec0))
ra1,ra2,dec1,dec2=BOX
# lists
lists={}
bh=pd.read_csv(os.path.join(ROOT,"work/muse_gaia4nss/raw/bh_all.csv")); bh["list"]="BH"; lists["BH"]=bh
exo=pd.read_csv(os.path.join(ROOT,"work/muse_gaia4nss/raw/exo_joined_all.csv")); exo["list"]="EXO"; exo["period"]=np.nan; lists["EXO"]=exo
for lst,key in [("NSS2","nss2"),("NSS2S","nss2s"),("NSSM","nssm")]:
    d=pd.read_csv(os.path.join(RAW,"%s_1087.csv"%key)); d["list"]=lst; lists[lst]=d
stats=[]; matches=[]
for lst,g0 in lists.items():
    g=g0.copy()
    has_pm=(g["pmra"].notna()&g["pmdec"].notna()&g["ra"].notna()&g["dec"].notna()).values if "pmra" in g else np.zeros(len(g),bool)
    pra,pdec=propagate(g["ra"].values,g["dec"].values,g["pmra"].values if "pmra" in g else np.full(len(g),np.nan),
                       g["pmdec"].values if "pmdec" in g else np.full(len(g),np.nan),dt)
    in_pm=has_pm&(pra>=ra1)&(pra<=ra2)&(pdec>=dec1)&(pdec<=dec2)
    in_cat=(~has_pm)&(g["ra"].values>=ra1)&(g["ra"].values<=ra2)&(g["dec"].values>=dec1)&(g["dec"].values<=dec2)
    def mp(qra,qdec):
        xy=tangent(qra,qdec,ra0,dec0); xy=np.nan_to_num(xy,nan=1e9,posinf=1e9,neginf=-1e9)
        return tree.query(xy,k=1)
    dist_p,idx_p=mp(pra,pdec); dist_c,idx_c=mp(g["ra"].values,g["dec"].values)
    matched_p=in_pm&(dist_p<=1.0); matched_c=in_cat&(dist_c<=1.0)
    shifts={}
    for sname,(dra,ddec) in {"RAp60":(60/np.cos(np.radians(dec0)),0),"RAm60":(-60/np.cos(np.radians(dec0)),0),
                             "DECp60":(0,60),"DECm60":(0,-60)}.items():
        dd,_=mp(pra+dra/3600.0,pdec+ddec/3600.0)
        shifts[sname]=int((in_pm&(dd<=1.0)).sum())
    n_char=n_point=0; seps=[]
    for i in np.where(matched_p|matched_c)[0]:
        tier="prop" if matched_p[i] else "catalogue2p"
        midx=int(idx_p[i]) if tier=="prop" else int(idx_c[i])
        rrow=master.iloc[midx]
        sep=float(dist_p[i]) if tier=="prop" else float(dist_c[i]); seps.append(sep)
        mag=float(rrow["mag"]) if pd.notna(rrow["mag"]) else np.nan
        snr=float(rrow["snr"]) if pd.notna(rrow["snr"]) else np.nan
        characterized=bool(pd.notna(mag) and pd.notna(snr) and snr>=5)
        pointlike=bool(pd.notna(rrow["ext"]) and pd.notna(rrow["sharp"]) and rrow["ext"]<=0.5 and 0.5<=rrow["sharp"]<=1.1)
        n_char+=characterized; n_point+=pointlike
        rec=dict(list=lst,tier=tier,source_id=int(g["source_id"].values[i]),
                 gaia_ra=float(g["ra"].values[i]),gaia_dec=float(g["dec"].values[i]),
                 pmra=float(g["pmra"].values[i]) if "pmra" in g and pd.notna(g["pmra"].values[i]) else np.nan,
                 pmdec=float(g["pmdec"].values[i]) if "pmdec" in g and pd.notna(g["pmdec"].values[i]) else np.nan,
                 period=float(g["period"].values[i]) if "period" in g and pd.notna(g["period"].values[i]) else np.nan,
                 eccentricity=float(g["eccentricity"].values[i]) if "eccentricity" in g and pd.notna(g.get("eccentricity",pd.Series([np.nan]*len(g))).values[i]) else np.nan,
                 roman_idx=int(rrow["idx"]) if pd.notna(rrow["idx"]) else np.nan,
                 roman_ra=float(rrow["rra"]),roman_dec=float(rrow["rdec"]),roman_tR=float(rrow["tR"]) if pd.notna(rrow["tR"]) else np.nan,
                 sep_arcsec=sep,sep_unprop_arcsec=float(dist_c[i]),
                 mag_f146=mag,snr=snr,sharp=float(rrow["sharp"]) if pd.notna(rrow["sharp"]) else np.nan,
                 ext=float(rrow["ext"]) if pd.notna(rrow["ext"]) else np.nan,
                 fwhm=float(rrow["fwhm"]) if pd.notna(rrow["fwhm"]) else np.nan,
                 ndate=float(rrow["ndate"]) if pd.notna(rrow["ndate"]) else np.nan,
                 ndet=float(rrow["nDetections"]) if pd.notna(rrow["nDetections"]) else np.nan,
                 characterized=characterized,pointlike=pointlike,median_roman_year_used=med_year)
        if lst=="BH":
            for c in ["gaia_black_hole_candidate_id","gaia_black_hole_name","confidence_level","subtype","solution_type","m1","m2","phot_g_mean_mag","bp_rp"]:
                rec["cat_"+c]=g[c].values[i] if c in g else np.nan
        elif lst=="EXO":
            for c in ["gaia_candidate_id","gaia_confirmed_id","known_system","origin","solution_type","phot_g_mean_mag","bp_rp"]:
                rec["cat_"+c]=g[c].values[i] if c in g else np.nan
        else:
            for c in ["solution_id","solution_type","subtype","parallax","mass_function","significance","gof"]:
                rec["cat_"+c]=g[c].values[i] if c in g else np.nan
            if lst=="NSSM" and "period2" in g: rec["cat_period2"]=g["period2"].values[i]
        matches.append(rec)
    stats.append(dict(list=lst,in_box=int(in_pm.sum()+in_cat.sum()),pm_ok=int(in_pm.sum()),
        matched_prop=int(matched_p.sum()),matched_cattier=int(matched_c.sum()),
        characterized=int(n_char),pointlike=int(n_point),
        shift_RAp60=shifts["RAp60"],shift_RAm60=shifts["RAm60"],shift_DECp60=shifts["DECp60"],shift_DECm60=shifts["DECm60"],
        median_sep_prop=float(np.median(seps)) if seps else np.nan,list_rows=len(g)))
    print("%s in_box=%d matchedP=%d C=%d char=%d point=%d shifts=%s medsep=%s"%(
        lst,stats[-1]["in_box"],stats[-1]["matched_prop"],stats[-1]["matched_cattier"],n_char,n_point,shifts,
        ("%.4f"%np.median(seps)) if seps else "NA"),flush=True)
M=pd.DataFrame(matches); S=pd.DataFrame(stats)
M.to_csv(os.path.join(WORK,"matches_all.csv"),index=False)
S.to_csv(os.path.join(WORK,"match_stats.csv"),index=False)
json.dump({"median_mjd":med_mjd,"median_roman_year":med_year,"dt":dt,"master_n":len(master)},
          open(os.path.join(WORK,"match_meta.json"),"w"),indent=1)
print(S.to_string(index=False)); print("matches total",len(M))
if len(M): print(M.groupby(["list","tier"]).size())
