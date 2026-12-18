import os, sys
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
sys.path.insert(0,"code/muse_eclipticwidebin")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from common import unit, sep_arcsec, angdist_arcsec, AS2RAD, STRAT_NAMES, bin_stratum
W="work/muse_eclipticwidebin"
p=pd.read_parquet(f"{W}/pool_ecliptic.parquet")
edges=np.loadtxt(f"{W}/stratum_edges.txt")
subfields=sorted(p.subfield.unique())
sub_idx={sf:np.where(p.subfield.values==sf)[0] for sf in subfields}
def chord(arcsec): return 2*np.sin(arcsec*AS2RAD/2)
def count_pairs_cat(ra,dec,pmra,pmdec,era,edec):
    """Pairs within each subfield catalogue segment. ra/dec are full-length
    arrays aligned with pool rows; grouping uses pool subfields."""
    I=[];J=[];SEP=[];DMU=[];SIG=[]
    for sf,idxs in sub_idx.items():
        u=unit(ra[idxs],dec[idxs]); tree=cKDTree(u)
        pairs=tree.query_pairs(chord(200),output_type="ndarray")
        if len(pairs)==0: continue
        ii=idxs[pairs[:,0]]; jj=idxs[pairs[:,1]]
        sep=sep_arcsec(u[pairs[:,0]],u[pairs[:,1]])
        m=sep>=10
        ii,jj,sep=ii[m],jj[m],sep[m]
        if len(ii)==0: continue
        dmu=np.hypot(pmra[ii]-pmra[jj],pmdec[ii]-pmdec[jj])
        sig=np.sqrt(era[ii]**2+edec[ii]**2+era[jj]**2+edec[jj]**2)
        m2=(dmu<=np.maximum(2.5*sig,1.5))&(dmu<=3.0)
        I.append(ii[m2]);J.append(jj[m2]);SEP.append(sep[m2]);DMU.append(dmu[m2]);SIG.append(sig[m2])
    if not I: return (np.empty((0,2),int),np.array([]),np.array([]),np.array([]))
    return (np.column_stack([np.concatenate(I),np.concatenate(J)]),
            np.concatenate(SEP),np.concatenate(DMU),np.concatenate(SIG))
def pair_strata(ra,dec,i,j):
    """Midpoint N300 ball count within same subfield catalogue, frozen edges."""
    st=np.empty(len(i),int); ra_m=np.empty(len(i)); dec_m=np.empty(len(i))
    u_all=unit(ra,dec)
    sf_of=p.subfield.values
    for sf,idxs in sub_idx.items():
        sel=np.where(sf_of[i]==sf)[0]
        if len(sel)==0: continue
        ii=i[sel]; jj=j[sel]
        mid=u_all[ii]+u_all[jj]; mid/=np.linalg.norm(mid,axis=1,keepdims=True)
        ra_m[sel]=np.rad2deg(np.arctan2(mid[:,1],mid[:,0]))%360
        dec_m[sel]=np.rad2deg(np.arcsin(np.clip(mid[:,2],-1,1)))
        tree=cKDTree(u_all[idxs])
        balls=tree.query_ball_point(mid,chord(300),workers=1)
        n300=np.array([len(b) for b in balls])
        st[sel]=bin_stratum(n300,edges)
    return st,ra_m,dec_m
def tiers(plx,eplx,i,j):
    s1=plx[i]/eplx[i]; s2=plx[j]/eplx[j]
    cons=np.abs(plx[i]-plx[j])<=3*np.sqrt(eplx[i]**2+eplx[j]**2)
    both=(s1>=3)&(s2>=3); bothpos=both&(plx[i]>0)&(plx[j]>0)
    t=np.full(len(i),"C",dtype=object)
    t[bothpos&cons]="A"; t[both&~cons]="REF"
    t[((s1>=3)|(s2>=3))&(t=="C")]="B"
    return t
def tiercounts(t,s):
    t=np.asarray(t,dtype=object); s=np.asarray(s,dtype=int)
    masks={"all":t!="REF","A":t=="A","B":t=="B","C":t=="C","REF":t=="REF"}
    out={lab:int(masks[lab].sum()) for lab in masks}
    for si,sname in enumerate(STRAT_NAMES):
        for lab in ("all","A","B","C","REF"):
            out[f"{sname}_{lab}"]=int(((s==si)&masks[lab]).sum())
    return out
# ---- separation unit test (frozen) ----
ra0,dec0=140.85,26.86
d_dec=float(angdist_arcsec([ra0],[dec0],[ra0],[dec0+100/3600])[0])
d_ra=float(angdist_arcsec([ra0],[dec0],[ra0+100/3600/np.cos(np.radians(dec0))],[dec0])[0])
print(f"UNITTEST dec100={d_dec:.3f} ra100={d_ra:.3f}",flush=True)
assert abs(d_dec-100)<0.5 and abs(d_ra-100)<0.5
# ---- planted test BEFORE real counting (frozen) ----
rng=np.random.default_rng(20261214)
nb=102
plant_sep=np.tile([15.0,50.0,150.0],34)
anchor_fields=["s1020_p04","s1020_p06","1083_orion","1083_303","s1020_p18","s1020_p00"]
anchors=[]
for k in range(nb):
    sf=anchor_fields[k%len(anchor_fields)]
    pool_sf=sub_idx[sf]
    anchors.append(int(pool_sf[rng.integers(len(pool_sf))]))
anchors=np.array(anchors)
base_ra=p.ra_prop.values[anchors]; base_dec=p.dec_prop.values[anchors]
u0=unit(base_ra,base_dec)
east=np.column_stack([-np.sin(np.deg2rad(base_ra)),np.cos(np.deg2rad(base_ra)),np.zeros(nb)])
th=plant_sep*AS2RAD
u1=u0*np.cos(th)[:,None]+east*np.sin(th)[:,None]
ra1=np.rad2deg(np.arctan2(u1[:,1],u1[:,0]))%360; dec1=np.rad2deg(np.arcsin(np.clip(u1[:,2],-1,1)))
ra_all=np.concatenate([base_ra,ra1]); dec_all=np.concatenate([base_dec,dec1])
pmra_s=np.concatenate([p.pmra.values[anchors],p.pmra.values[anchors]+0.1*p.pmra_err.values[anchors]])
pmdec_s=np.concatenate([p.pmdec.values[anchors],p.pmdec.values[anchors]+0.1*p.pmdec_err.values[anchors]])
era_s=np.concatenate([p.pmra_err.values[anchors]]*2); edec_s=np.concatenate([p.pmdec_err.values[anchors]]*2)
# isolated catalogue: reuse count logic on synthetic arrays with a single group
def count_isolated(ra,dec,pmra,pmdec,era,edec):
    u=unit(ra,dec); tree=cKDTree(u)
    pairs=tree.query_pairs(chord(200),output_type="ndarray")
    if len(pairs)==0: return np.empty((0,2),int),np.array([]),np.array([]),np.array([])
    i=pairs[:,0]; j=pairs[:,1]; sep=sep_arcsec(u[i],u[j]); m=sep>=10
    i,j,sep=i[m],j[m],sep[m]
    dmu=np.hypot(pmra[i]-pmra[j],pmdec[i]-pmdec[j])
    sig=np.sqrt(era[i]**2+edec[i]**2+era[j]**2+edec[j]**2)
    m2=(dmu<=np.maximum(2.5*sig,1.5))&(dmu<=3.0)
    ii,jj,sep,dmu,sig=i[m2],j[m2],sep[m2],dmu[m2],sig[m2]
    return (np.column_stack([ii,jj]) if len(ii) else np.empty((0,2),int)),sep,dmu,sig
pr,psep,pdmu,psig=count_isolated(ra_all,dec_all,pmra_s,pmdec_s,era_s,edec_s)
rec=set((int(min(a,b)),int(max(a,b))) for a,b in pr) if len(pr) else set()
sepmap={(int(min(a,b)),int(max(a,b))):s for (a,b),s in zip(pr,psep)} if len(pr) else {}
got=sum(1 for k in range(nb) if (k,nb+k) in rec)
sepok=sum(1 for k in range(nb) if (k,nb+k) in sepmap and abs(sepmap[(k,nb+k)]-plant_sep[k])<0.5)
print(f"PLANTED recovery {got}/{nb} sep_ok {sepok}/{nb}",flush=True)
with open(f"{W}/planted_test.txt","w") as f:
    f.write(f"unit test dec100={d_dec:.3f} ra100={d_ra:.3f} arcsec (tol 0.5)\n")
    f.write(f"planted {nb} pairs at 15/50/150 arcsec across subfields {anchor_fields}; recovered {got}; sep within 0.5arcsec {sepok}\n")
assert got>=0.99*nb and sepok>=0.99*nb, "planted test FAILED"
# ---- real pairs ----
ra=p.ra_prop.values; dec=p.dec_prop.values
pmra=p.pmra.values; pmdec=p.pmdec.values; era=p.pmra_err.values; edec=p.pmdec_err.values
plx=p.plx.values; eplx=p.plx_err.values
pr,psep,pdmu,psig=count_pairs_cat(ra,dec,pmra,pmdec,era,edec)
rows=[]
if len(pr):
    i=pr[:,0]; j=pr[:,1]
    st,ra_m,dec_m=pair_strata(ra,dec,i,j)
    tier=tiers(plx,eplx,i,j)
    d=pd.DataFrame({"i":i,"j":j,"sep":psep,"dmu":pdmu,"sig_vec":psig,"tier":tier,"stratum":st,
      "stratum_name":[STRAT_NAMES[s] for s in st],"subfield1":p.subfield.values[i],"subfield2":p.subfield.values[j],
      "ra1":ra[i],"dec1":dec[i],"ra2":ra[j],"dec2":dec[j],"ra_mid":ra_m,"dec_mid":dec_m,
      "ra_roman1":p.ra_roman.values[i],"dec_roman1":p.dec_roman.values[i],"ra_roman2":p.ra_roman.values[j],"dec_roman2":p.dec_roman.values[j],
      "sid1":p.source_id.values[i],"sid2":p.source_id.values[j],
      "ra_dr4_1":p.ra.values[i],"dec_dr4_1":p.dec.values[i],"ra_dr4_2":p.ra.values[j],"dec_dr4_2":p.dec.values[j],
      "pmra1":pmra[i],"pmdec1":pmdec[i],"pmra2":pmra[j],"pmdec2":pmdec[j],
      "pmra_e1":era[i],"pmdec_e1":edec[i],"pmra_e2":era[j],"pmdec_e2":edec[j],
      "pm_tot1":p.pm_tot.values[i],"pm_tot2":p.pm_tot.values[j],
      "plx1":plx[i],"plx_e1":eplx[i],"plx2":plx[j],"plx_e2":eplx[j],
      "plx_snr1":(plx/eplx)[i],"plx_snr2":(plx/eplx)[j],
      "gmag1":p.gmag.values[i],"gmag2":p.gmag.values[j],"bp_rp1":p.bp_rp.values[i],"bp_rp2":p.bp_rp.values[j],
      "roman_ab1":p.roman_best_ab.values[i],"roman_ab2":p.roman_best_ab.values[j],
      "roman_filt1":p.roman_best_filt.values[i],"roman_filt2":p.roman_best_filt.values[j],
      "roman_ndet1":p.roman_ndet.values[i],"roman_ndet2":p.roman_ndet.values[j],
      "roman_nn1":p.roman_nn.values[i],"roman_nn2":p.roman_nn.values[j],
      "match1":p.match_sep.values[i],"match2":p.match_sep.values[j],
      "ruwe1":p.ruwe.values[i],"ruwe2":p.ruwe.values[j]})
    rows.append(d)
allp=pd.concat(rows,ignore_index=True) if rows else pd.DataFrame()
allp.to_parquet(f"{W}/pairs_all.parquet",index=False)
real=tiercounts(allp.tier.values if len(allp) else np.array([],dtype=object),
                allp.stratum.values if len(allp) else np.array([],dtype=int))
real.update(which="real",control="-",seed=0)
ctrl=[real]
print("REAL",{k:real[k] for k in ("all","A","B","C","REF")},flush=True)
# C1 displaced x20
for seed in range(1,21):
    r=np.random.default_rng(10201083+seed)
    ang=r.uniform(0,2*np.pi,len(p)); ln=r.uniform(300,600,len(p))
    dra=ln*np.cos(ang)/(3600*np.cos(np.deg2rad(dec))); ddec=ln*np.sin(ang)/3600
    ra_s=ra+dra; dec_s=dec+ddec
    pr2,_,_,_=count_pairs_cat(ra_s,dec_s,pmra,pmdec,era,edec)
    if len(pr2):
        st2,_,_=pair_strata(ra_s,dec_s,pr2[:,0],pr2[:,1]); t2=tiers(plx,eplx,pr2[:,0],pr2[:,1])
    else:
        st2=np.array([],dtype=int); t2=np.array([],dtype=object)
    cc=tiercounts(t2,st2); cc.update(which="C1_displaced",control="C1",seed=seed); ctrl.append(cc)
    print("C1",seed,cc["A"],flush=True)
# C2 PM scramble within (subfield x stratum) x20: vectors+errors permuted
star_stratum=p.stratum.values
cells={}
for sf in subfields:
    for s in range(5):
        cells[(sf,s)]=np.where((p.subfield.values==sf)&(star_stratum==s))[0]
for seed in range(101,121):
    r=np.random.default_rng(10201083+seed)
    pmra_s=pmra.copy(); pmdec_s=pmdec.copy(); era_s=era.copy(); edec_s=edec.copy()
    for idxs in cells.values():
        if len(idxs)<2: continue
        perm=r.permutation(idxs)
        pmra_s[idxs]=pmra[perm]; pmdec_s[idxs]=pmdec[perm]
        era_s[idxs]=era[perm]; edec_s[idxs]=edec[perm]
    pr2,_,_,_=count_pairs_cat(ra,dec,pmra_s,pmdec_s,era_s,edec_s)
    if len(pr2):
        st2,_,_=pair_strata(ra,dec,pr2[:,0],pr2[:,1]); t2=tiers(plx,eplx,pr2[:,0],pr2[:,1])
    else:
        st2=np.array([],dtype=int); t2=np.array([],dtype=object)
    cc=tiercounts(t2,st2); cc.update(which="C2_pmscramble",control="C2",seed=seed); ctrl.append(cc)
    print("C2",seed,cc["A"],flush=True)
cdf=pd.DataFrame(ctrl); cdf.to_csv(f"{W}/controls.csv",index=False)
def zval(rv,v):
    mu=float(np.mean(v)); var=float(np.var(v,ddof=1)) if len(v)>1 else 0.0
    den=np.sqrt(var+mu)
    return mu,float(np.sqrt(var)),(float((rv-mu)/den) if den>0 else 0.0)
summ=[]
for sname in STRAT_NAMES+["TOTAL"]:
    for lab in ("all","A","B","C","REF"):
        key=lab if sname=="TOTAL" else f"{sname}_{lab}"
        rv=float(cdf[cdf.which=="real"][key].iloc[0])
        row=dict(stratum=sname,tier=lab,real=rv)
        for ctl in ("C1","C2"):
            v=cdf[cdf.control==ctl][key].astype(float).values
            mu,sd,z=zval(rv,v)
            row[f"{ctl}_mean"]=mu; row[f"{ctl}_sd"]=sd; row[f"{ctl}_z"]=z
        summ.append(row)
sdf=pd.DataFrame(summ); sdf.to_csv(f"{W}/summary_counts.csv",index=False)
print(sdf.to_string(index=False)); print("DONE02")
