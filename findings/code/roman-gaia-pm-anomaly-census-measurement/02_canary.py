import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ARC=3600.0
def tan_project(ra,dec,ra0,dec0):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float)); a0=np.radians(ra0); d0=np.radians(dec0)
    c=np.sin(d0)*np.sin(dec)+np.cos(d0)*np.cos(dec)*np.cos(ra-a0)
    xi=np.cos(dec)*np.sin(ra-a0)/c; eta=(np.cos(d0)*np.sin(dec)-np.sin(d0)*np.cos(dec)*np.cos(ra-a0))/c
    return np.degrees(xi)*ARC, np.degrees(eta)*ARC
def hav_sep(ra1,dec1,ra2,dec2):
    r=np.radians; d=r(dec2-dec1); a=np.sin(d/2)**2+np.cos(r(dec1))*np.cos(r(dec2))*np.sin(r(ra2-ra1)/2)**2
    return np.degrees(2*np.arcsin(np.sqrt(a)))*ARC
out=[]
# synthetic
for dec0 in (2.0,-49.0):
    s_dec=hav_sep(150.0,dec0,150.0,dec0+10/3600)
    xi,eta=tan_project([150.0,150.0],[dec0,dec0+10/3600],150.0,dec0)
    s_tan=float(np.hypot(xi[1]-xi[0],eta[1]-eta[0]))
    dra=10/3600/np.cos(np.radians(dec0))
    s_ra=hav_sep(150.0,dec0,150.0+dra,dec0)
    out.append(f"synthetic dec0={dec0}: dec-pair hav={s_dec:.4f} tan={s_tan:.4f} (expect 10.0000); ra-pair hav={s_ra:.4f} (expect 10.0000)")
    assert abs(s_dec-10)<0.01 and abs(s_tan-10)<0.01 and abs(s_ra-10)<0.01, out[-1]
# real Gaia pair: both members must be in pm_all cosmos (in Roman footprint by construction)
pm=pd.read_parquet("the project root/work/pm/cosmos/pm_all.parquet", columns=["g_source_id","rid","r_ra","r_dec"])
pm=pm[np.isfinite(pm.g_source_id)&np.isfinite(pm.r_ra)].copy(); pm["g_source_id"]=pm.g_source_id.astype("int64")
g=pd.read_csv("the project root/work/pm/ext/gaia_cosmos.csv")
j=pm.merge(g,left_on="g_source_id",right_on="source_id",how="inner")
p=j[j.phot_g_mean_mag.between(16,19)].sort_values("g_source_id").reset_index(drop=True)
xy=np.c_[p.ra.values*3600*np.cos(np.radians(2.0)), p.dec.values*3600]
tree=cKDTree(xy); cand=[]
for i,jj in tree.query_pairs(30.0):
    s=float(hav_sep(p.ra[i],p.dec[i],p.ra[jj],p.dec[jj]))
    if 10<=s<=30: cand.append((int(p.g_source_id[i]),int(p.g_source_id[jj]),i,jj,s))
cand.sort(); assert cand, "no canary pair found"
sid1,sid2,i,j,s_g=cand[0]; a=p.iloc[i]; b=p.iloc[j]
def prop(row,dt=10.8):
    dec=row.dec+row.pmdec*dt/3.6e6
    ra=row.ra+row.pmra*dt/3.6e6/np.cos(np.radians(row.dec))
    return ra,dec
ra1,dec1=prop(a); ra2,dec2=prop(b); s_prop=float(hav_sep(ra1,dec1,ra2,dec2))
M=pd.read_parquet("the project root/work/pm/cosmos/roman_master.parquet",columns=["rid","xi","eta","ra0","dec0"])
midx={int(r):k for k,r in enumerate(M.rid.values)}
k1=midx[int(a.rid)]; k2=midx[int(b.rid)]
s_rom=float(np.hypot(M.xi.values[k1]-M.xi.values[k2], M.eta.values[k1]-M.eta.values[k2]))
s_rom_hav=float(hav_sep(a.r_ra,a.r_dec,b.r_ra,b.r_dec))
d1=(0.0,k1,float(M.xi.values[k1]),float(M.eta.values[k1]),float(a.r_ra),float(a.r_dec))
d2=(0.0,k2,float(M.xi.values[k2]),float(M.eta.values[k2]),float(b.r_ra),float(b.r_dec))
out.append(f"real canary pair Gaia {sid1} (G={a.phot_g_mean_mag:.2f}) / {sid2} (G={b.phot_g_mean_mag:.2f})")
out.append(f" sep Gaia2016 haversine={s_g:.4f} arcsec; Gaia propagated to 2026.8 haversine={s_prop:.4f}; Roman xi/eta={s_rom:.4f}; Roman ra/dec haversine={s_rom_hav:.4f}")
out.append(f" Roman rids {int(a.rid)}, {int(b.rid)} (pm_all footprint by construction)")
tol=max(0.02*s_prop,0.05)
ok = abs(s_rom_hav-s_prop)<=tol and abs(s_rom-s_prop)<=tol
out.append(f" tolerance={tol:.4f} arcsec; CANARY {(chr(80)+chr(65)+chr(83)+chr(83)) if ok else (chr(70)+chr(65)+chr(73)+chr(76))}")
assert ok
open("the project root/work/muse_astrompm/canary.txt","w").write("\n".join(out)+"\n")
print("\n".join(out))
