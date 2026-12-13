import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, json
from scipy.spatial import cKDTree
rng=np.random.default_rng(20261213)
def mjd_to_yr(mjd): return 2000.0+(mjd-51544.0)/365.25
log=[]
def L(s): print(s,flush=True); log.append(s)
def roman_red(df,prog):
    # returns boolean series and colour columns already in df
    if prog=="1049":
        ok=(df.sn_f062>=5)&(df.sn_f158>=10)&np.isfinite(df.mag_f062)&((df.mag_f062-df.mag_f158)>=3.00)
    elif prog=="1062":
        ok=(df.sn_f062>=5)&(df.sn_f087>=5)&(df.sn_f158>=10)&np.isfinite(df.mag_f062)&np.isfinite(df.mag_f087)&((df.mag_f062-df.mag_f158)>=3.00)&((df.mag_f087-df.mag_f158)>=0.90)
    else:
        ok=(df.sn_f106>=5)&(df.sn_f129>=5)&(df.sn_f158>=10)&np.isfinite(df.mag_f106)&np.isfinite(df.mag_f129)&((df.mag_f106-df.mag_f158)>=0.90)&((df.mag_f129-df.mag_f158)>=0.60)
    return ok.fillna(False)
def colour_cols(df,prog):
    c={}
    if "mag_f062" in df: c["c_f062_f158"]=df.mag_f062-df.mag_f158
    if "mag_f087" in df: c["c_f087_f158"]=df.mag_f087-df.mag_f158
    if "mag_f106" in df: c["c_f106_f158"]=df.mag_f106-df.mag_f158
    if "mag_f129" in df: c["c_f129_f158"]=df.mag_f129-df.mag_f158
    if "mag_f184" in df: c["c_f158_f184"]=df.mag_f158-df.mag_f184
    return c
allpass=[]; control_rows=[]
for prog in ["1049","1062","1084"]:
    g=pd.read_csv(f"work/muse_gaia4pm/gaia/gaia4_{prog}.csv")
    g["bp_rp"]=g.phot_bp_mean_mag-g.phot_rp_mean_mag
    g["pm_tot"]=np.hypot(g.pmra,g.pmdec)
    with np.errstate(divide="ignore",invalid="ignore"):
        g["pm_snr"]=np.sqrt((g.pmra/g.pmra_error)**2+(g.pmdec/g.pmdec_error)**2)
        g["plx_snr"]=g.parallax/g.parallax_error
    r=pd.read_parquet(f"work/muse_gaiadr4ucool/parent/roman_{prog}.parquet")
    if prog=="1084":
        try:
            e=pd.read_csv("data/index/exposures_1084.csv"); col=[c for c in e.columns if "mjd" in c.lower()][0]; roman_yr=mjd_to_yr(np.median(e[col].values)); ep=f"exposures_1084 median {col}"
        except Exception as ex:
            roman_yr=mjd_to_yr(61327.37); ep=f"fallback 61327.37 ({ex})"
    else:
        roman_yr=mjd_to_yr(np.median(r.mjd.values)); ep="parent median mjd"
    L(f"{prog} Gaia rows {len(g)} Roman parent {len(r)} roman_yr {roman_yr:.4f} ({ep})")
    gaia_cut=(g.phot_g_mean_mag<=21.5)&np.isfinite(g.bp_rp)&(g.bp_rp>=2.50)&(g.pm_snr>=5)&(g.parallax>0)&(g.plx_snr>=3)
    L(f" {prog} Gaia cuts G1-3: {int(gaia_cut.sum())} (BP-RP>=2.5: {int((g.bp_rp>=2.5).sum())}, pm_snr>=5&plx>=3 among those: {int(((g.bp_rp>=2.5)&(g.pm_snr>=5)&(g.parallax>0)&(g.plx_snr>=3)).sum())})")
    gc=g[gaia_cut].copy()
    # shifted BP-RP box diagnostic count later
    dt=roman_yr-gc.ref_epoch.values
    # treat NaN ref_epoch as 2017.5 (none expected in gaia_source)
    dt=np.where(np.isfinite(dt),dt,roman_yr-2017.5)
    L(f" {prog} Gaia-cut ref_epoch finite {np.isfinite(gc.ref_epoch).sum()}/{len(gc)} dt range {np.nanmin(dt):.2f}-{np.nanmax(dt):.2f}")
    gc["ra_p"]=gc.ra.values + gc.pmra.values*dt/(3.6e6*np.cos(np.radians(gc.dec.values)))
    gc["dec_p"]=gc.dec.values + gc.pmdec.values*dt/3.6e6
    def match_counts(ra_r,dec_r,label):
        dec0=np.radians(np.median(dec_r))
        treeR=cKDTree(np.column_stack([ra_r*np.cos(dec0),dec_r]))
        d_i,idx_i=treeR.query(np.column_stack([gc.ra_p.values*np.cos(dec0),gc.dec_p.values]))
        # both-ways: for each Roman nearest Gaia
        treeG=cKDTree(np.column_stack([gc.ra_p.values*np.cos(dec0),gc.dec_p.values]))
        d_j,idx_j=treeG.query(np.column_stack([ra_r*np.cos(dec0),dec_r]))
        sep_arc=d_i*3600.0
        both=np.zeros(len(gc),dtype=bool)
        ok=np.arange(len(gc))
        # idx_j[ idx_i[k] ] == k ?
        both = idx_j[idx_i]==ok
        m=(sep_arc<=1.0)&both
        sub=r.iloc[idx_i[m]].copy().reset_index(drop=True)
        gg=gc.iloc[np.where(m)[0]].copy().reset_index(drop=True)
        for c,v in colour_cols(sub,prog).items(): gg[c]=v.values
        gg["sep_arcsec"]=sep_arc[m]
        for col in r.columns:
            if col not in gg: gg["rom_"+col]=sub[col].values if col in sub else np.nan
            else: gg["romx_"+col]=sub[col].values
        gg["prog"]=prog; gg["match_label"]=label
        red=roman_red(sub,prog)
        gg["roman_red"]=red.values
        return gg
    real=match_counts(r.ra.values,r.dec.values,"real")
    passers=real[real.roman_red].copy()
    L(f" {prog} real matched<=1arc bothways (Gaia cuts): {len(real)} ; +Roman red: {len(passers)}")
    # strata real
    def strata(df):
        out={}
        for blab,bm in [("bprp2.5-3",(df.bp_rp>=2.5)&(df.bp_rp<3.0)),("bprp>=3",df.bp_rp>=3.0)]:
            for mlab,mm in [("f158<=19",df.rom_mag_f158<=19),("19-20",(df.rom_mag_f158>19)&(df.rom_mag_f158<=20)),("20-21",(df.rom_mag_f158>20)&(df.rom_mag_f158<=21))]:
                out[f"{blab}|{mlab}"]=int((bm&mm&df.roman_red).sum()) if len(df) else 0
        return out
    L(f" {prog} strata real {strata(passers)}")
    control_rows.append({"prog":prog,"kind":"real","n_pass":len(passers),"strata":strata(passers),"n_matched":len(real)})
    allpass.append(passers)
    real.to_csv(f"work/muse_gaiadr4ucool/results/matched_gaia_cuts_{prog}.csv",index=False)
    # shifts
    cosdec=np.cos(np.radians(np.median(r.dec.values)))
    for sname,dra,ddec in [("E60",60/cosdec/3600,0),("W60",-60/cosdec/3600,0),("N60",0,60/3600),("S60",0,-60/3600)]:
        sh=match_counts(r.ra.values+dra,r.dec.values+ddec,sname)
        sp=sh[sh.roman_red]
        L(f" {prog} shift {sname}: matched {len(sh)} pass {len(sp)} strata {strata(sp)}")
        control_rows.append({"prog":prog,"kind":sname,"n_pass":len(sp),"strata":strata(sp),"n_matched":len(sh)})
    # colour-shuffle among real matched with finite red colours
    base=real.copy()
    # Roman shuffle: shuffle colour triplet columns together
    if prog=="1049": ccols=["c_f062_f158"]
    elif prog=="1062": ccols=["c_f062_f158","c_f087_f158"]
    else: ccols=["c_f106_f158","c_f129_f158"]
    finite=np.isfinite(base[ccols]).all(axis=1).values
    bf=base[finite]
    counts_r=[]; counts_g=[]
    for it in range(200):
        perm=rng.permutation(len(bf))
        if prog=="1049": redv=bf.c_f062_f158.values[perm]>=3.00
        elif prog=="1062": redv=(bf.c_f062_f158.values[perm]>=3.00)&(bf.c_f087_f158.values[perm]>=0.90)
        else: redv=(bf.c_f106_f158.values[perm]>=0.90)&(bf.c_f129_f158.values[perm]>=0.60)
        counts_r.append(int(redv.sum()))
        perm2=rng.permutation(len(bf))
        redv2=bf.roman_red.values & (bf.bp_rp.values[perm2]>=2.50)
        counts_g.append(int(redv2.sum()))
    L(f" {prog} colour-shuffle Roman-red perm200 median {np.median(counts_r)} p95 {np.percentile(counts_r,95)} max {max(counts_r)} ; Gaia BP-RP perm median {np.median(counts_g)} p95 {np.percentile(counts_g,95)}")
    control_rows.append({"prog":prog,"kind":"shuffle_romanred","median":float(np.median(counts_r)),"p95":float(np.percentile(counts_r,95)),"max":int(max(counts_r)),"n_base_finite":int(len(bf))})
    control_rows.append({"prog":prog,"kind":"shuffle_bprp","median":float(np.median(counts_g)),"p95":float(np.percentile(counts_g,95)),"max":int(max(counts_g)),"n_base_finite":int(len(bf))})
    # shifted BP-RP box [2.0,2.5)
    g2=g[(g.phot_g_mean_mag<=21.5)&np.isfinite(g.bp_rp)&(g.bp_rp>=2.0)&(g.bp_rp<2.5)&(g.pm_snr>=5)&(g.parallax>0)&(g.plx_snr>=3)].copy()
    dt2=roman_yr-np.where(np.isfinite(g2.ref_epoch.values),g2.ref_epoch.values,2017.5)
    g2["ra_p"]=g2.ra.values+g2.pmra.values*dt2/(3.6e6*np.cos(np.radians(g2.dec.values))); g2["dec_p"]=g2.dec.values+g2.pmdec.values*dt2/3.6e6
    dec0=np.radians(np.median(r.dec.values)); treeR=cKDTree(np.column_stack([r.ra.values*np.cos(dec0),r.dec.values]))
    d_i,idx_i=treeR.query(np.column_stack([g2.ra_p.values*np.cos(dec0),g2.dec_p.values]))
    treeG=cKDTree(np.column_stack([g2.ra_p.values*np.cos(dec0),g2.dec_p.values])); d_j,idx_j=treeG.query(np.column_stack([r.ra.values*np.cos(dec0),r.dec.values]))
    m=(d_i*3600<=1.0)&(idx_j[idx_i]==np.arange(len(g2)))
    sub=r.iloc[idx_i[m]]
    nred=int(roman_red(sub,prog).sum()) if len(sub) else 0
    L(f" {prog} shifted-box BP-RP[2.0,2.5): Gaia rows {len(g2)} matched {int(m.sum())} +red {nred}")
    control_rows.append({"prog":prog,"kind":"shifted_bprp_box","gaia_rows":len(g2),"matched":int(m.sum()),"n_pass":nred})
    # positive-control-like count in real passers
    pc=passers[(passers.bp_rp>=3)&(passers.pm_tot>=100)&(passers.plx_snr>=10)] if len(passers) else passers
    L(f" {prog} in-pass BP-RP>=3 & pm>=100 & plx_snr>=10: {len(pc)}")
P=pd.concat(allpass,ignore_index=True) if allpass else pd.DataFrame()
P.to_csv("work/muse_gaiadr4ucool/results/preliminary_passers.csv",index=False)
with open("work/muse_gaiadr4ucool/results/selection_log.txt","w") as f: f.write("\n".join(log)+"\n")
with open("work/muse_gaiadr4ucool/results/controls.json","w") as f: json.dump(control_rows,f,indent=1)
L(f"TOTAL preliminary passers {len(P)}")
print("\n".join(log[-5:]))
