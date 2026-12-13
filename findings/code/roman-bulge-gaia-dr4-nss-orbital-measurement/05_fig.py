import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Figures per FROZEN RULES: 3-panel sky map / counts / G-vs-F213.
import numpy as np, pandas as pd, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4bulgenss"); RES=os.path.join(W,"results")
ID="roman-bulge-gaia-dr4-nss-orbital-measurement"
IDIR=os.path.join(ROOT,"skydex/muse_gaiadr4bulgenss",ID); os.makedirs(IDIR,exist_ok=True)
m=pd.read_csv(os.path.join(RES,"master_unknowns_final.csv"),dtype={"source_id":str})
ct=pd.read_csv(os.path.join(RES,"counts_by_table.csv"))
summ=json.load(open(os.path.join(RES,"match_summary.json")))
off0=summ.get("offset0_GminusF213")
z=np.load(os.path.join(ROOT,"work/bulge2/footprint_grid.npz"))
gra=z["ra"]; gdec=z["dec"]
union=np.zeros((len(gdec),len(gra)),dtype=bool)
for k in z.files:
    if k not in ("ra","dec"): union|=(z[k]>0)
ii,jj=np.where(union)
fig,axes=plt.subplots(1,3,figsize=(13,4.2))
ax=axes[0]
sel=np.arange(0,len(ii),211)
ax.scatter(gra[jj[sel]],gdec[ii[sel]],s=0.35,c="0.85",alpha=0.45,label="1054 footprint union (decim.)")
colmap={"ANOMALY_CANDIDATE":"red","ANOMALY_CANDIDATE_CROWDED":"red","BH_IN_FOOTPRINT":"purple","KNOWN-SIMBAD":"orange","OUTSIDE_FOOTPRINT":"cornflowerblue","MATCHED_UNREMARKABLE":"black","NEARMISS_1AS":"darkgreen","UNMATCHED_IN_FOOTPRINT":"darkgreen"}
for lab,grp in m.groupby("final_verdict"):
    base=str(lab).split(" ")[0]
    c=colmap.get(base,"0.35")
    ax.scatter(grp.ra_prop.values,grp.dec_prop.values,s=55 if "ANOMALY" in base else 9,c=c,marker="X" if "ANOMALY" in base else "o",edgecolors="k",linewidths=0.3,label=str(lab)[:36])
ax.set_xlabel("RA [deg]"); ax.set_ylabel("Dec [deg]"); ax.set_title("DR4 NSS orbital systems, bulge box (prop. 2026.76)"); ax.legend(fontsize=6,loc="lower left")
ax=axes[1]
x=np.arange(len(ct)); w=0.38
ax.bar(x-w/2,ct.main_rows.values,w,label="Main box")
ax.bar(x+w/2,ct.shift_rows.values,w,label="Shifted +5deg Dec")
ax.set_xticks(x); ax.set_xticklabels([t.replace("_systems","").replace("nss_","").replace("two_body_orbit","2body").replace("orbits","").replace("rvs_","rvs")[:16] for t in ct.table],rotation=35,ha="right",fontsize=7)
ax.set_ylabel("rows in box"); ax.set_title("Main vs shifted-box rows"); ax.legend(fontsize=7)
for i,(a,b) in enumerate(zip(ct.main_rows.values,ct.shift_rows.values)):
    ax.text(i-w/2,a+max(1,a*0.02),str(int(a)),ha="center",fontsize=7); ax.text(i+w/2,b+max(1,b*0.02),str(int(b)),ha="center",fontsize=7)
ax=axes[2]
pm=m[(m.primary==True)&np.isfinite(m.phot_g)&np.isfinite(m.roman_ref_F213)]
ax.scatter(pm.phot_g.values,pm.roman_ref_F213.values,s=22,c="0.45",edgecolors="k",linewidths=0.3,label="PRIMARY matches")
an=pm[pm.final_verdict.str.startswith("ANOMALY")]
if len(an): ax.scatter(an.phot_g.values,an.roman_ref_F213.values,s=130,c="red",marker="X",edgecolors="k",label="anomaly-flagged")
if off0 is not None and np.isfinite(float(off0)):
    xs=np.array([10,26]); ax.plot(xs,xs-float(off0),color="darkgreen",lw=1.4,label="F213 = G - offset0 (offset0=%.2f)"%float(off0))
ax.set_xlim(9,25); ax.set_ylim(25,10); ax.set_xlabel("Gaia G [mag]"); ax.set_ylabel("Roman ref_F213 [mag]"); ax.set_title("Flux consistency (PRIMARY)"); ax.legend(fontsize=7,loc="lower left")
fig.tight_layout()
out=os.path.join(IDIR,"fig_sky_counts_flux.png")
fig.savefig(out,dpi=95)
print("fig bytes",os.path.getsize(out),out)
for _dpi in (80,68,58,48):
    if os.path.getsize(out)<=145000: break
    fig.savefig(out,dpi=_dpi); print("resaved dpi%d bytes"%( _dpi),os.path.getsize(out))
