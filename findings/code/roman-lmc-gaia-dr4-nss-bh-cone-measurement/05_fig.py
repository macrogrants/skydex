import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Figures: sky map (cone/hull/systems), cone-vs-shifted counts, CMD locus with matched NSS rows.
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon, Circle as MplCircle
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4nsslmc"); RES=os.path.join(W,"results")
IDIR=os.path.join(ROOT,"skydex/muse_gaiadr4nsslmc/roman-lmc-gaia-dr4-nss-bh-cone-measurement"); os.makedirs(IDIR,exist_ok=True)
RA0,DEC0=80.282573,-69.482153
m=pd.read_csv(os.path.join(RES,"master_unknowns_final.csv"),dtype={"source_id":str})
ct=pd.read_csv(os.path.join(RES,"counts_by_table.csv"))
rom=pd.read_parquet(os.path.join(ROOT,"work/muse_lmcrgb/matched_all.parquet"),columns=["ra","dec","m_f158","c106_158","common","n1","n2","sat1","sat2","sn_f106","sn_f129","sn_f158","sharp","m_f106","m_f129"])
valid=rom.common.values&(rom.n1.values>=150)&(rom.n2.values>=450)
finite=np.isfinite(rom.m_f106.values)&np.isfinite(rom.m_f129.values)&np.isfinite(rom.m_f158.values)
parentS=valid&finite&(rom.sn_f106.values>=10)&(rom.sn_f129.values>=10)&(rom.sn_f158.values>=10)&(rom.sharp.values>=0.35)&(rom.sharp.values<=1.10)
verts=np.load(os.path.join(RES,"footprint_hull_proj.npy"))
cosd=np.cos(np.radians(DEC0))
fig,axes=plt.subplots(1,3,figsize=(13,4.2))
ax=axes[0]
sub=rom[valid].iloc[::37]
ax.scatter((sub.ra.values-RA0)*cosd, sub.dec.values-DEC0, s=0.4, c="0.75", alpha=0.6, label="Roman valid rows (decim.)")
hull_xy=np.c_[verts[:,0],verts[:,1]]
ax.add_patch(MplPolygon(hull_xy,closed=True,fill=False,ec="k",lw=1.2,label="1018 footprint hull"))
ax.add_patch(MplCircle((0,0),0.65,fill=False,ec="royalblue",lw=1.2,ls="--",label="0.65 deg cone"))
colmap={"ANOMALY_CANDIDATE (passes ext+SIMBAD; NED: HIT: 2MASS J05192608-6954549)":"red","KNOWN-SIMBAD":"darkgreen","KNOWN-EXT":"darkgreen","MATCHED_ANYONLY":"orange"}
for lab,grp in m.groupby("final_verdict"):
    c=colmap.get(lab,"0.35")
    ax.scatter((grp.ra_prop.values-RA0)*cosd, grp.dec_prop.values-DEC0, s=42, c=c, marker="X" if "ANOMALY" in lab else "o", edgecolors="k", linewidths=0.4, label=lab[:34])
ax.set_xlabel("(RA-80.2826) cos(dec) [deg]"); ax.set_ylabel("Dec+69.4822 [deg]"); ax.set_title("DR4 NSS/RV systems in LMC cone (prop. 2026.91)"); ax.legend(fontsize=6,loc="lower left"); ax.set_aspect("equal")
ax=axes[1]
x=np.arange(len(ct)); w=0.38
ax.bar(x-w/2,ct.cone_rows.values,w,label="LMC cone")
ax.bar(x+w/2,ct.shift_rows.values,w,label="Shifted +1deg dec")
ax.set_xticks(x); ax.set_xticklabels([t.replace("_systems","").replace("nss_","").replace("two_body_orbit","2body").replace("solutions","").replace("orbital_","")[:16] for t in ct.table],rotation=45,ha="right",fontsize=7)
ax.set_ylabel("rows in cone"); ax.set_title("Cone vs shifted-cone rows"); ax.legend(fontsize=7)
for i,(a,b) in enumerate(zip(ct.cone_rows.values,ct.shift_rows.values)):
    ax.text(i-w/2,a+1.5,str(int(a)),ha="center",fontsize=7); ax.text(i+w/2,b+1.5,str(int(b)),ha="center",fontsize=7)
ax=axes[2]
s2=rom[parentS].iloc[::13]
ax.scatter(s2.m_f158.values,s2.c106_158.values,s=0.5,c="0.75",alpha=0.5,label="Roman parentS (decim.)")
mm=m[(m.roman_idx>=0)&np.isfinite(m.roman_m_f158)]
ax.scatter(mm.roman_m_f158.values,mm.roman_c106_158.values,s=70,c="darkgreen",marker="o",edgecolors="k",label="DR4 NSS TierA matches")
an=mm[mm.final_verdict.str.startswith("ANOMALY")]
if len(an): ax.scatter(an.roman_m_f158.values,an.roman_c106_158.values,s=180,c="red",marker="X",edgecolors="k",label="anomaly_sat candidate (x2 tables)")
ax.set_xlim(23,13); ax.set_ylim(-3,1.6); ax.set_xlabel("Roman F158 [mag]"); ax.set_ylabel("F106-F158 [mag]"); ax.set_title("Colour locus (NSS matches saturated)"); ax.legend(fontsize=7,loc="lower left")
fig.tight_layout()
out=os.path.join(IDIR,"fig_sky_counts_cmd.png")
fig.savefig(out,dpi=100)
print("fig bytes",os.path.getsize(out),out)
