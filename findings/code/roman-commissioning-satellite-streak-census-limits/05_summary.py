import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(k,"1")
import json, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
W="work/muse_satstreak"
EXP=pd.read_csv(f"{W}/exposures_frozen.csv")
FL=pd.read_csv(f"{W}/frame_log.csv") if os.path.exists(f"{W}/frame_log.csv") else pd.DataFrame()
C=pd.read_csv(f"{W}/per_streak_table.csv") if os.path.exists(f"{W}/per_streak_table.csv") else pd.DataFrame()
INJ=pd.DataFrame()
try:
    INJ=pd.read_csv(f"{W}/injections.csv")
except Exception: INJ=pd.DataFrame()
S={}
main_exp=EXP[EXP.cls!="poscontrol"]
S["exposures"]={c:int((EXP.cls==c).sum()) for c in EXP.cls.unique()}
S["exposure_hours_main"]=float(main_exp.exptime.sum()/3600)
for cls in ("first","later"):
    S[f"exp_hours_{cls}"]=float(main_exp[main_exp.cls==cls].exptime.sum()/3600)
ok=FL[FL.status=="OK"] if len(FL) and "status" in FL else pd.DataFrame()
S["det_frames_ok"]={c:int((ok.cls==c).sum()) for c in ok.cls.unique()} if len(ok) else {}
S["det_frame_hours"]={c:float(ok[ok.cls==c].exptime.sum()/3600) for c in ok.cls.unique()} if len(ok) else {}
S["controls"]={k:(float(ok[k].sum()) if k in ok else None) for k in ("n_rot","n_flip","n_inv","n_geom","n_cand") if len(ok)}
S["controls_by_cls"]={}
for cls in ("first","later"):
    g=ok[ok.cls==cls] if len(ok) else ok
    S["controls_by_cls"][cls]={k:(float(g[k].sum()) if k in g else None) for k in ("n_rot","n_flip","n_inv","n_geom","n_cand")}
pos=ok[ok.cls=="poscontrol"] if len(ok) else ok
S["poscontrol"]={"det_frames":int(len(pos)),"status_ok":int((pos.status=="OK").sum()) if len(pos) else 0,
  "diag_n_total":(float(pos.diag_n.sum()) if len(pos) and "diag_n" in pos else None),
  "diag_pa_deg":(float(pos.diag_pa.median()) if len(pos) and "diag_pa" in pos else None),
  "diag_Lmed_pix":(float(pos.diag_Lmed.median()) if len(pos) and "diag_Lmed" in pos else None),
  "n_cand_long":(float(pos.n_cand.sum()) if len(pos) and "n_cand" in pos else None)}
if len(C) and "disposition" in C:
    S["dispositions_all"]={str(k):int(v) for k,v in C.disposition.value_counts().items()}
    Cm=C[C.cls!="poscontrol"] if "cls" in C else C
    S["dispositions_main"]={str(k):int(v) for k,v in Cm.disposition.value_counts().items()} if len(Cm) else {}
    S["n_stageA_main"]=int(len(Cm)); S["n_pixpass_main"]=int(Cm.pix_pass.sum()) if "pix_pass" in Cm else 0
    S["n_satellite_like_main"]=int((Cm.disposition=="satellite-like").sum()) if len(Cm) else 0
    for cls in ("first","later"):
        g=Cm[Cm.cls==cls] if len(Cm) else Cm
        S[f"n_stageA_{cls}"]=int(len(g)); S[f"n_satellite_like_{cls}"]=int((g.disposition=="satellite-like").sum()) if len(g) else 0
else:
    S["dispositions_all"]={}; S["dispositions_main"]={}; S["n_stageA_main"]=0; S["n_pixpass_main"]=0; S["n_satellite_like_main"]=0
    for cls in ("first","later"): S[f"n_stageA_{cls}"]=0; S[f"n_satellite_like_{cls}"]=0
def rate(n,detfr):
    return (n/detfr if detfr else float("nan"), (float(np.sqrt(n))/detfr if detfr else float("nan")))
for cls in ("first","later","all"):
    if cls=="all": n=S.get("n_stageA_main",0); df=S["det_frames_ok"].get("first",0)+S["det_frames_ok"].get("later",0); eh=S["exposure_hours_main"]
    else: n=S.get(f"n_stageA_{cls}",0); df=S["det_frames_ok"].get(cls,0); eh=S.get(f"exp_hours_{cls}",0)
    r,e=rate(n,df); S[f"rate_stageA_per_detframe_{cls}"]=r; S[f"err_stageA_per_detframe_{cls}"]=e
    S[f"rate_stageA_per_exphour_{cls}"]=(n/eh if eh else float("nan"))
S["UL95_satellite_like_all"]=3.0 if S.get("n_satellite_like_main",0)==0 else None
if len(INJ):
    S["inj_overall_geom"]=float(INJ.recovered_geom.mean()); S["inj_overall_full"]=float(INJ.recovered_full.mean()); S["inj_n"]=int(len(INJ))
    S["inj_by_L_amp"]={f"L{int(k[0])}_A{int(k[1])}":float(v) for k,v in INJ.groupby(["L_pix","amp_snr"]).recovered_geom.mean().round(3).items()}
else: S["inj_overall_geom"]=None; S["inj_n"]=0
json.dump(S,open(f"{W}/summary.json","w"),indent=1,default=str)
lines=["MUSE_SATSTREAK SUMMARY (frozen RULES 2026-12-12)",json.dumps(S,indent=1,default=str)]
open(f"{W}/summary.txt","w").write("\n".join(lines)+"\n")
try:
    fig,ax=plt.subplots(1,2,figsize=(8,3))
    if len(C) and "pa_sky" in C:
        Cm=C[C.cls!="poscontrol"]; ax[0].hist(Cm.pa_sky.dropna(),bins=np.arange(0,181,20)); ax[0].set_xlabel("deg")
    else: ax[0].text(0.5,0.5,"no Stage-A candidates",ha="center")
    ax[0].set_title("Stage-A candidate PA_sky (main)")
    if len(INJ):
        t=INJ.groupby(["L_pix","amp_snr"]).recovered_geom.mean().unstack()
        for c in t.columns: ax[1].plot(t.index,t[c],marker="o",label=f"amp {int(c)} sig")
        ax[1].legend(fontsize=8); ax[1].set_xlabel("planted length pix"); ax[1].set_ylabel("recovered fraction")
    ax[1].set_title("Injection recovery (geometric)"); fig.tight_layout(); fig.savefig(f"{W}/fig_counts.png",dpi=90); plt.close(fig)
    fig,ax=plt.subplots(figsize=(6,3.5))
    if len(C) and "length_arcsec" in C:
        Cm=C[C.cls!="poscontrol"]
        for disp,g in Cm.groupby("disposition"): ax.scatter(g.length_arcsec,g.peak_snr,s=12,label=str(disp)[:24])
        ax.legend(fontsize=7); ax.set_xscale("log")
    else: ax.text(0.5,0.5,"no candidates",ha="center")
    ax.set_xlabel("length arcsec"); ax.set_ylabel("peak SNR"); ax.set_title("Main candidates: length vs peak SNR"); fig.tight_layout(); fig.savefig(f"{W}/fig_candidates.png",dpi=90); plt.close(fig)
except Exception as e: print("fig fail",e)
print(json.dumps(S,indent=1,default=str))
