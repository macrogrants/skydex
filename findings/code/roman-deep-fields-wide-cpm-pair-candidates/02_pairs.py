import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
AS2RAD=1/206264.80624709636
def unit(ra,dec):
    r=np.deg2rad(np.asarray(ra)); d=np.deg2rad(np.asarray(dec))
    return np.column_stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
def sep_arcsec(u1,u2):
    c=np.clip(np.einsum("ij,ij->i",u1,u2),-1,1); return np.arccos(c)/AS2RAD
def count_pairs(ra,dec,pmra,pmdec,era,edec,plx,eplx):
    u=unit(ra,dec); tree=cKDTree(u)
    rmax=2*np.sin(200*AS2RAD/2)
    pairs=tree.query_pairs(rmax,output_type="ndarray")
    if len(pairs)==0: return pairs, np.array([]), np.array([]), np.array([],dtype=int)
    i=pairs[:,0]; j=pairs[:,1]
    sep=sep_arcsec(u[i],u[j]); m=sep>=10
    i,j,sep=i[m],j[m],sep[m]
    dmu=np.hypot(pmra[i]-pmra[j],pmdec[i]-pmdec[j])
    sig=np.sqrt(era[i]**2+edec[i]**2+era[j]**2+edec[j]**2)
    m2=(dmu<=np.maximum(3*sig,2.0))&(dmu<=6.0)
    i,j,sep,dmu,sig=i[m2],j[m2],sep[m2],dmu[m2],sig[m2]
    return np.column_stack([i,j]) if len(i) else np.empty((0,2),int), sep, dmu, sig
def tiers(plx,eplx,i,j):
    s1=plx[i]/eplx[i]; s2=plx[j]/eplx[j]
    cons=np.abs(plx[i]-plx[j])<=3*np.sqrt(eplx[i]**2+eplx[j]**2)
    both=(s1>=3)&(s2>=3); bothpos=both&(plx[i]>0)&(plx[j]>0)
    t=np.full(len(i),"C",dtype=object)
    t[bothpos&cons]="A"; t[bothpos&~cons]="REF"; t[((s1>=3)|(s2>=3))&~bothpos]="B"
    return t
# ---- planted test (before real counting) ----
rng=np.random.default_rng(0)
base_ra=[]; base_dec=[]
for dec0 in (2.0,-50.0,65.0):
    for k in range(34): base_ra.append(150.0+k*0.11 if dec0==2 else (58.0+k*0.11 if dec0<0 else 260.0+k*0.11)); base_dec.append(dec0+(k%5)*0.07)
base_ra=np.array(base_ra); base_dec=np.array(base_dec); nb=len(base_ra)
plant_sep=np.tile([15.0,50.0,150.0],nb//3+1)[:nb]
# exact rotation in tangent plane: offset east by sep (great-circle approx via unit rotation about north pole axis)
u0=unit(base_ra,base_dec)
east=np.column_stack([-np.sin(np.deg2rad(base_ra)),np.cos(np.deg2rad(base_ra)),np.zeros(nb)])
th=plant_sep*AS2RAD
u1=u0*np.cos(th)[:,None]+east*np.sin(th)[:,None]
ra1=np.rad2deg(np.arctan2(u1[:,1],u1[:,0]))%360; dec1=np.rad2deg(np.arcsin(np.clip(u1[:,2],-1,1)))
ra_all=np.concatenate([base_ra,ra1]); dec_all=np.concatenate([base_dec,dec1])
pmra=np.concatenate([np.full(nb,12.0),np.full(nb,12.1)]); pmdec=np.concatenate([np.full(nb,-4.0),np.full(nb,-3.9)])
era=np.full(2*nb,0.2); edec=np.full(2*nb,0.2); plx=np.full(2*nb,2.0); eplx=np.full(2*nb,0.2)
pr,psep,pdmu,psig=count_pairs(ra_all,dec_all,pmra,pmdec,era,edec,plx,eplx)
rec=set()
for a,b in pr: rec.add((int(min(a,b)),int(max(a,b))))
want={(k,nb+k) for k in range(nb)}
got=len(rec&want); sepok=0
sepmap={(int(min(a,b)),int(max(a,b))):s for (a,b),s in zip(pr,psep)} if len(pr) else {}
for k in range(nb):
    if (k,nb+k) in sepmap and abs(sepmap[(k,nb+k)]-plant_sep[k])<0.5: sepok+=1
print(f"PLANTED recovery {got}/{nb} sep_ok {sepok}/{nb}",flush=True)
with open("work/muse_deepwidebin/planted_test.txt","w") as f: f.write(f"planted {nb} pairs at 15/50/150 arcsec; recovered {got}; sep within 0.5arcsec {sepok}\n")
assert got>=0.99*nb and sepok>=0.99*nb, "planted test FAILED"
# ---- real pairs + shifted controls ----
rows=[]; ctrl=[]
for prog in (1049,1062,1084):
    p=pd.read_parquet(f"work/muse_deepwidebin/pool_{prog}.parquet")
    args=(p.ra_roman.values,p.dec_roman.values,p.pmra.values,p.pmdec.values,p.pmra_err.values,p.pmdec_err.values,p.plx.values,p.plx_err.values)
    pr,psep,pdmu,psig=count_pairs(*args)
    # density strata: neighbours within 300arcsec per pool star (real)
    u=unit(args[0],args[1]); tree=cKDTree(u); r300=2*np.sin(300*AS2RAD/2)
    dens=np.array([len(x)-1 for x in tree.query_ball_point(u,r300)])
    t1,t2=np.percentile(dens,[100/3,200/3])
    def stratum_of(mid_u, tree_, dens_thr):
        cnt=np.array([len(x)-1 for x in tree_.query_ball_point(mid_u,r300)])
        return np.where(cnt<=dens_thr[0],0,np.where(cnt<=dens_thr[1],1,2)), cnt
    if len(pr):
        i=pr[:,0]; j=pr[:,1]; mid=u[i]+u[j]; mid/=np.linalg.norm(mid,axis=1,keepdims=True)
        strat,midcnt=stratum_of(mid,tree,(t1,t2))
        tier=tiers(args[6],args[7],i,j)
        d=pd.DataFrame({"prog":prog,"i":i,"j":j,"sep":psep,"dmu":pdmu,"sig_vec":psig,"tier":tier,
          "dens_stratum":strat,"mid_density":midcnt,
          "ra1":p.ra_roman.values[i],"dec1":p.dec_roman.values[i],"ra2":p.ra_roman.values[j],"dec2":p.dec_roman.values[j],
          "ra_mid":np.rad2deg(np.arctan2(mid[:,1],mid[:,0]))%360,"dec_mid":np.rad2deg(np.arcsin(np.clip(mid[:,2],-1,1))),
          "sid1":p.source_id.values[i],"sid2":p.source_id.values[j],
          "pmra1":p.pmra.values[i],"pmdec1":p.pmdec.values[i],"pmra2":p.pmra.values[j],"pmdec2":p.pmdec.values[j],
          "pmra_e1":p.pmra_err.values[i],"pmdec_e1":p.pmdec_err.values[i],"pmra_e2":p.pmra_err.values[j],"pmdec_e2":p.pmdec_err.values[j],
          "pm_tot1":p.pm_tot.values[i],"pm_tot2":p.pm_tot.values[j],
          "plx1":p.plx.values[i],"plx_e1":p.plx_err.values[i],"plx2":p.plx.values[j],"plx_e2":p.plx_err.values[j],
          "plx_snr1":(p.plx/p.plx_err).values[i],"plx_snr2":(p.plx/p.plx_err).values[j],
          "gmag1":p.gmag.values[i],"gmag2":p.gmag.values[j],"bp_rp1":p.bp_rp.values[i],"bp_rp2":p.bp_rp.values[j],
          "m158_1":p.m158.values[i],"m158_2":p.m158.values[j],"C1_1":p.C1.values[i],"C1_2":p.C1.values[j],
          "C2_1":p.C2.values[i],"C2_2":p.C2.values[j],"match1":p.match_sep.values[i],"match2":p.match_sep.values[j]})
        rows.append(d)
    else:
        tier=np.array([],dtype=object); strat=np.array([],dtype=int)
    def tiercounts(t,s):
        out={}
        masks={"all":t!="REF","A":t=="A","B":t=="B","C":t=="C","REF":t=="REF"}
        for lab,mask in masks.items(): out[lab]=int(mask.sum())
        for st in range(3):
            for lab in ("all","A","B"):
                out[f"s{st}_{lab}"]=int(((s==st)&masks[lab]).sum())
        return out
    real=tiercounts(np.asarray(tier),np.asarray(strat))
    print(prog,"real",real,flush=True)
    # shifted controls x20
    for seed in range(1,21):
        r=np.random.default_rng(1000*prog+seed)
        ang=r.uniform(0,2*np.pi,len(p)); ln=r.uniform(300,600,len(p))
        dra=ln*np.cos(ang)/(3600*np.cos(np.deg2rad(args[1]))); ddec=ln*np.sin(ang)/3600
        ra_s=args[0]+dra; dec_s=args[1]+ddec
        pr2,psep2,pdmu2,psig2=count_pairs(ra_s,dec_s,*args[2:])
        if len(pr2):
            ii=pr2[:,0]; jj=pr2[:,1]; t2arr=tiers(args[6],args[7],ii,jj)
            us=unit(ra_s,dec_s); trees=cKDTree(us); mid=us[ii]+us[jj]; mid/=np.linalg.norm(mid,axis=1,keepdims=True)
            st2,_=stratum_of(mid,trees,(t1,t2))
        else:
            t2arr=np.array([],dtype=object); st2=np.array([],dtype=int)
        cc=tiercounts(np.asarray(t2arr),np.asarray(st2)); cc.update(prog=prog,seed=seed)
        ctrl.append(cc)
    print(prog,"controls done",flush=True)
allp=pd.concat(rows,ignore_index=True) if rows else pd.DataFrame()
allp.to_parquet("work/muse_deepwidebin/pairs_all.parquet",index=False)
cdf=pd.DataFrame(ctrl); cdf.to_csv("work/muse_deepwidebin/controls_shifted.csv",index=False)
summ=[]
for prog in (1049,1062,1084):
    sub=allp[allp.prog==prog] if len(allp) else allp
    c=cdf[cdf.prog==prog]
    row={"prog":prog,"pool":int(len(pd.read_parquet(f"work/muse_deepwidebin/pool_{prog}.parquet"))),
         "real_all":int((sub.tier.isin(["A","B","C"])).sum()) if len(sub) else 0,
         "real_A":int((sub.tier=="A").sum()) if len(sub) else 0,"real_B":int((sub.tier=="B").sum()) if len(sub) else 0,
         "real_C":int((sub.tier=="C").sum()) if len(sub) else 0,"real_REF":int((sub.tier=="REF").sum()) if len(sub) else 0}
    for lab in ("all","A","B","C"):
        key={"all":"all","A":"A","B":"B","C":"C"}[lab]
        vals=c[key].values if lab!="all" else c["all"].values
        row[f"shift_{key}_mean"]=float(vals.mean()); row[f"shift_{key}_sd"]=float(vals.std(ddof=1))
    for st in range(3):
        for lab in ("all","A","B"):
            vals=c[f"s{st}_{lab}"].values
            row[f"real_s{st}_{lab}"]=int(((sub.dens_stratum==st)&((sub.tier==lab) if lab!="all" else (sub.tier!="REF"))).sum()) if len(sub) else 0
            row[f"shift_s{st}_{lab}_mean"]=float(vals.mean()); row[f"shift_s{st}_{lab}_sd"]=float(vals.std(ddof=1))
    summ.append(row)
pd.DataFrame(summ).to_csv("work/muse_deepwidebin/summary_counts.csv",index=False)
print(pd.DataFrame(summ).to_string()); print("DONE02")
