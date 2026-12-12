import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0,"code/muse_cirrus")
from cir_lib import BLOCKS, key_for, SPX
from astropy.coordinates import SkyCoord
import astropy.units as u
info={}
for line in open("data/index/keys.tsv"):
    if "/L3/" not in line or "_coadd.asdf" not in line: continue
    k,mod,sz=line.rstrip("\n").split("\t"); info[k.split("/")[-1]]=(mod,int(sz))
rows=[]
for prog,B in BLOCKS.items():
    for cell in B["cells"]:
        zpath=f"work/muse_smoothdwarfs/binned/{prog}_f158_{cell}.npz"
        rec=dict(prog=prog,field=B["field"],cell=cell,visit=B["visit"],filt=B["filt"],key=key_for(prog,B["visit"],cell,B["filt"]))
        rec["key_present"]=rec["key"].split("/")[-1] in info
        if os.path.exists(zpath):
            z=np.load(zpath); w=z["w"]; fin=z["fin"]
            rec.update(binned_present=True,ra_c=float(z["ra_c"]),dec_c=float(z["dec_c"]),roundtrip_as=float(z["roundtrip"]),nsrc=int(z["nsrc"]),
                       fin_frac=float(fin.mean()),w03_frac=float((w>=0.3).mean()),
                       valid_area_deg2=float((((w>=0.3)).sum()*SPX**2)/3600**2))
            wt=w.copy(); wt[:110,:]=0; wt[-110:,:]=0; wt[:,:110]=0; wt[:,-110:]=0
            rec["area_trimmed_deg2"]=float(((wt>=0.3).sum()*SPX**2)/3600**2)
            gal=SkyCoord(rec["ra_c"]*u.deg,rec["dec_c"]*u.deg,frame="icrs").galactic
            rec["gal_b_deg"]=float(gal.b.deg); rec["gal_l_deg"]=float(gal.l.deg)
        else:
            rec.update(binned_present=False)
        k2=key_for(prog,B["second_visit"],cell,B["second_filt"]); rec["second_key_present"]=k2.split("/")[-1] in info; rec["second_filt"]=B["second_filt"]
        rows.append(rec)
df=pd.DataFrame(rows); df.to_csv("work/muse_cirrus/results/inventory.csv",index=False)
print(df.groupby(["prog","field"])[["key_present","binned_present","second_key_present"]].sum().to_string())
print(df.groupby("prog")[["valid_area_deg2","area_trimmed_deg2"]].sum().to_string())
print(df.groupby("prog")["gal_b_deg"].mean().to_string())
print("total trimmed deg2",df.area_trimmed_deg2.sum())
