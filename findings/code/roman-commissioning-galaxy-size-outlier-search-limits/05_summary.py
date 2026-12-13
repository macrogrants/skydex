import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
# Merge pixel verdicts + known-object checks into per-target verdicts for the
# frozen ranked subset; build combined locus figure and tables.txt for staging.
# Visual overrides (from contact-sheet inspection) are read from
# results/visual_overrides.csv if present (columns ra,dec,visual_verdict,note).
import glob, json
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
R="work/muse_sizeoutliers/results"
sel={}
for prog in ("1049","1062","1084"):
    sel[prog]=json.load(open(f"{R}/selection_{prog}.json"))
px=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f"{R}/pixel_*.csv")) if "box110" not in f], ignore_index=True)
try:
    kn=pd.read_csv(f"{R}/known_matches.csv")
except Exception:
    kn=pd.DataFrame()
import re
try: ksep=pd.read_csv(f"{R}/cand_known_sep.csv")
except Exception: ksep=pd.DataFrame()
try: skym=pd.read_csv(f"{R}/skydex_matches.csv")
except Exception: skym=pd.DataFrame()
def _sepval(txt):
    m=re.search(r"@([0-9.]+)arcsec", str(txt))
    return float(m.group(1)) if m else np.nan
def _sim_gal(txt):
    m=re.search(r"\(([^)]*)\)@", str(txt))
    return bool(m) and m.group(1) in ("G","rG","ClG","GrG","SBG","PaG","LIN","Sy1","Sy2","AGN","GiC")
def _ned_gal(txt):
    m=re.search(r"\(([^,]*),z=([^*)]*)\)@", str(txt))
    return bool(m) and m.group(1).strip()=="G" and m.group(2).strip() not in ("nan","")

ovr=pd.DataFrame()
try: ovr=pd.read_csv(f"{R}/visual_overrides.csv")
except Exception: pass
def find_ovr(ra,dec):
    if len(ovr)==0: return "",""
    m=ovr[(np.abs(ovr.ra-ra)<1e-4)&(np.abs(ovr.dec-dec)<1e-4)]
    if len(m)==0: return "",""
    return str(m.iloc[0].visual_verdict), str(m.iloc[0].note) if "note" in m else ""
rows=[]
for _,r in px.iterrows():
    rec=dict(prog=str(r.prog),tail=r["tail"],ra=float(r.ra),dec=float(r.dec),cell=r.cell,
             m158_ap=float(r.m158_ap),r50_cat=float(r.r50_cat),q_cat=float(r.q_cat),
             growth=float(r.growth) if pd.notna(r.growth) else np.nan,
             extent=float(r.extent) if pd.notna(r.extent) else np.nan,
             smaj_arcsec=float(r.smaj_px*0.055) if pd.notna(r.smaj_px) else np.nan,
             neighbour_arcsec=float(r.neighbour_min_arcsec) if pd.notna(r.neighbour_min_arcsec) else np.nan,
             sec_ratio=float(r.sec_ratio) if pd.notna(r.sec_ratio) else np.nan,
             pixel_class=str(r.pixel_class))
    # known merge by rounded ra/dec
    if len(kn):
        m=kn[(np.abs(kn.ra-rec["ra"])<1e-4)&(np.abs(kn.dec-rec["dec"])<1e-4)]
        if len(m):
            k=m.iloc[0]
            for c in ("cg_a3_dist","cg_v2_dist","simbad5","simbad5_names","simbad30","ned5","ned5_names"):
                rec[c]=k[c] if c in k else np.nan
    if len(ksep):
        m=ksep[(np.abs(ksep.ra-rec["ra"])<1e-4)&(np.abs(ksep.dec-rec["dec"])<1e-4)]
        if len(m):
            rec["sim_closest"]=str(m.iloc[0].sim_closest); rec["ned_closest"]=str(m.iloc[0].ned_closest)
    if len(skym):
        sid=f"{rec['prog']}_{rec['tail']}_{rec['ra']:.5f}_{rec['dec']:.5f}"
        m=skym[skym["query"]==sid]
        rec["skydex_sep"]=float(m.sep_arcsec.min()) if len(m) else np.nan
        rec["skydex_id"]=str(m.sort_values("sep_arcsec").iloc[0].finding_id) if len(m) else ""
    vv,note=find_ovr(rec["ra"],rec["dec"]); rec["visual_verdict"]=vv; rec["visual_note"]=note
    # final verdict
    reasons=[]
    try:
        if pd.notna(rec.get("cg_a3_dist",np.nan)) and float(rec["cg_a3_dist"])<2: reasons.append("compactgal A3 <2arcsec")
    except Exception: pass
    if pd.notna(rec.get("skydex_sep",np.nan)) and float(rec["skydex_sep"])<2: reasons.append(f"Skydex {rec.get('skydex_id','')} <2arcsec")
    if _sepval(rec.get("sim_closest",""))<2 and _sim_gal(rec.get("sim_closest","")): reasons.append("SIMBAD galaxy <2arcsec")
    if _sepval(rec.get("ned_closest",""))<2 and _ned_gal(rec.get("ned_closest","")): reasons.append("NED galaxy <2arcsec")
    rec["known_reasons"]="; ".join(reasons)
    if "candidate" in rec["pixel_class"] and vv and "candidate" not in vv.lower() and "pass" not in vv.lower():
        rec["final_verdict"]=f"rejected visually: {vv}"
    elif "candidate" in rec["pixel_class"] and reasons:
        rec["final_verdict"]="compact-extreme (pixel pass) - known, not new: "+"; ".join(reasons)
    elif "candidate" in rec["pixel_class"]:
        rec["final_verdict"]="compact-extreme (pixel pass, no known galaxy/Skydex/A3 match <2arcsec)"
    else:
        rec["final_verdict"]=rec["pixel_class"] + (f" [visual: {vv}]" if vv else "")
    rows.append(rec)
V=pd.DataFrame(rows); V.to_csv(f"{R}/verdicts.csv",index=False)
print(V.groupby(["prog","tail","final_verdict"]).size().to_string())
print("total ranked",len(V),"candidates final",int(V.final_verdict.str.contains("candidate").sum()))
# combined locus figure from passers (light)
fig,axes=plt.subplots(1,3,figsize=(15,4.5),sharey=True)
for ax,prog in zip(axes,("1049","1062","1084")):
    P=pd.read_csv(f"{R}/passers_{prog}.csv"); L=pd.read_csv(f"{R}/loci_{prog}.csv")
    Q=P  # passers only; locus medians shown
    for _,lr in L.iterrows(): ax.plot([lr.mag_lo,lr.mag_hi],[lr.med_r50,lr.med_r50],"k-",lw=2)
    ax.plot(P[P["tail"]=="large"].m158,P[P["tail"]=="large"].r50,"ro",ms=4,label="large passers")
    ax.plot(P[P["tail"]=="compact"].m158,P[P["tail"]=="compact"].r50,"bs",ms=4,label="compact passers")
    ax.set_yscale("log"); ax.set_xlabel("m158_ap"); ax.set_title(prog); ax.set_ylim(0.05,10)
axes[0].set_ylabel("r50_f158 (arcsec)"); axes[0].legend(fontsize=8,loc="lower left")
fig.tight_layout(); fig.savefig(f"{R}/locus_combined.png",dpi=100); plt.close(fig)
# tables.txt bundle
out=[]
out.append("### selection summary (per field)\n"+json.dumps({p:{k:sel[p][k] for k in ("prog","n_raw","n_dedup","nQ","n_gal_locus","n_star","real_large","real_compact","K1_magshuffle","K2_sizeshuffle","K3_star_reservoir_compact","passers_large","passers_compact","excluded_large","excluded_compact","ranked_large","ranked_compact")} for p in sel},indent=1))
for prog in ("1049","1062","1084"):
    out.append(f"### loci_{prog}.csv\n"+pd.read_csv(f"{R}/loci_{prog}.csv").to_csv(index=False))
    out.append(f"### pixel verdict counts {prog}\n"+V[V.prog==prog].groupby(["tail","final_verdict"]).size().to_string())
out.append("### verdicts.csv (ranked subset, all fields)\n"+V.to_csv(index=False))
for f in (f"{R}/known_log.txt",):
    try: out.append("### "+f+"\n"+open(f).read())
    except Exception: pass
try:
    km=pd.read_csv(f"{R}/known_matches.csv")
    out.append("### known_matches.csv\n"+km.to_csv(index=False))
except Exception: pass
try: out.append("### visual_notes.txt\n"+open(f"{R}/visual_notes.txt").read())
except Exception: pass
try: out.append("### cand_known_sep.csv\n"+pd.read_csv(f"{R}/cand_known_sep.csv").to_csv(index=False))
except Exception: pass
try: out.append("### skydex_matches.csv\n"+pd.read_csv(f"{R}/skydex_matches.csv").to_csv(index=False))
except Exception: pass
try: out.append("### known_log.txt\n"+open(f"{R}/known_log.txt").read())
except Exception: pass

open(f"{R}/tables.txt","w").write("\n".join(out))
print("wrote verdicts.csv, locus_combined.png, tables.txt")
