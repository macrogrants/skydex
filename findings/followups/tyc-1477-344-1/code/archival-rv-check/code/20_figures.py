"""Figures for the two staged follow-ups."""
import csv, json, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from orbit import *
plt.rcParams.update({"font.family":["Helvetica Neue","Helvetica","Arial","DejaVu Sans"],"font.size":10,"axes.spines.top":False,"axes.spines.right":False,"figure.facecolor":"#FAFAFA","axes.facecolor":"#FAFAFA","axes.edgecolor":"#888","axes.grid":True,"grid.color":"#E6E6E6","grid.linewidth":0.6,"savefig.facecolor":"#FAFAFA"})
BLUE,ORANGE,GREEN,GREY,RED="#4C72B0","#DD8452","#55A868","#8C8C8C","#C44E52"
yr=lambda t:2010.0+np.asarray(t)/365.25
# ---- TYC 1477-344-1
sc=json.load(open("../out/tyc1477_period_scan.json"))["tyc-1477-344-1"]["visits"]; ep=json.load(open("../out/tyc1477_result.json"))["epochs"]
fig,ax=plt.subplots(figsize=(8,4.2))
ax.errorbar(yr([v["t"] for v in sc]),[v["rv"] for v in sc],[v["err"] for v in sc],fmt="o",ms=5,color=BLUE,lw=1,label="Gaia DR4 RVS, 26 transits in 16 visits")
for e in ep:
    y=2010+(e["jd"]-2455197.5)/365.25
    if "LRS" in e["source"]: ax.errorbar(y,e["rv"]+4.7,e["err"],fmt="s",ms=5,color=GREY,lw=1,label="LAMOST LRS (+4.7 km/s zero point)" if "303301238" in e["source"] else None)
    elif "MRS" in e["source"]: ax.errorbar(y,e["rv"],e["err"],fmt="x",ms=7,color=RED,lw=1,label="LAMOST MRS, S/N 2 (not a stellar velocity)")
    else: ax.errorbar(y,e["rv"],max(e["err"],0.1),fmt="D",ms=6,color=ORANGE,lw=1,label="SDSS-V APOGEE, 26 May 2023")
ax.set_xlabel("Year"); ax.set_ylabel("Radial velocity (km/s)"); ax.set_title("TYC 1477-344-1: every public radial velocity",loc="left",fontsize=11); ax.legend(frameon=False,fontsize=8.5,loc="lower right")
fig.tight_layout(); fig.savefig("../out/tyc1477_rv_epochs.png",dpi=160); plt.close(fig)
# ---- 4041396
rows=list(csv.DictReader(open("../out/bh4041396_gaia_epoch_rv.csv"))); o=ORBITS["gaia-bh-4041396"]; res=json.load(open("../out/bh4041396_result.json"))
g=[t for t in res["tests"] if "B:" in t["label"]][0]["gamma"] if "gamma" in res["tests"][1] else -24.86
fig,ax=plt.subplots(figsize=(8,4.2)); tt=np.linspace(1650,2850,600); sh=rv_shape(tt-J2010_TO_REF,o["P"],o["e"],o["omega"],o["Tp"])
ax.plot(yr(tt),g+27.6*sh,color=ORANGE,lw=1.4,label="orbit prediction, K = +27.6 km/s"); ax.plot(yr(tt),g-27.6*sh,color=GREEN,lw=1.4,label="orbit prediction, K = -27.6 km/s (other node)")
for r in rows:
    if r["in_B"]!="True": continue
    t=float(r["obs_time_rv_days_from_J2010_TCB"]); ok=r["rv_validity_flag"]=="True"
    ax.errorbar(yr(t),float(r["rv_kms"]),float(r["rv_err_kms"]),fmt="o",ms=5,color=BLUE,mfc=BLUE if ok else "#FAFAFA",lw=1)
ax.plot([],[],"o",color=BLUE,label="Gaia RVS epoch, flagged valid (6)"); ax.plot([],[],"o",color=BLUE,mfc="#FAFAFA",label="Gaia RVS epoch, flagged invalid (11)")
ax.set_xlabel("Year"); ax.set_ylabel("Radial velocity (km/s)"); ax.set_title("Gaia DR4 4041396206419566464: RVS epoch velocities against the astrometric orbit",loc="left",fontsize=11); ax.legend(frameon=False,fontsize=8.5,ncol=2,loc="upper left"); ax.set_ylim(-95,75)
fig.tight_layout(); fig.savefig("../out/bh4041396_rv_vs_orbit.png",dpi=160); plt.close(fig); print("gamma used",g)
