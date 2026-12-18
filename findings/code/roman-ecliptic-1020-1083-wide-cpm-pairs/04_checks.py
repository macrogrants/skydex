import os, sys
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import math, subprocess, time, requests
import pandas as pd, numpy as np
W="work/muse_eclipticwidebin"
UA={"User-Agent":"sky-eclipticwidebin/1.0"}
def tap(adql):
    url="https://simbad.harvard.edu/simbad/sim-tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY="+requests.utils.quote(adql)
    r=requests.get(url,headers=UA,timeout=180); r.raise_for_status(); return r.text
def cone(ra,dec,rad):
    h=rad/3600.0/math.cos(math.radians(dec))
    adql=f"SELECT TOP 50 main_id, otype, ra, dec FROM basic WHERE ra BETWEEN {ra-h:.6f} AND {ra+h:.6f} AND dec BETWEEN {dec-rad/3600:.6f} AND {dec+rad/3600:.6f}"
    txt=tap(adql); lines=txt.strip().splitlines()
    if len(lines)<2: return ""
    keep=[]
    for ln in lines[1:]:
        parts=[x.strip().strip('"') for x in ln.split(",")]
        try: r2=float(parts[2]); d2=float(parts[3])
        except Exception: continue
        if math.hypot((r2-ra)*math.cos(math.radians(dec)),d2-dec)*3600<=rad: keep.append(ln.strip())
    return " | ".join(keep)[:600]
ctrl=""
try: ctrl=cone(290.6801,44.9150,30)  # 2MASS J19224321+4454542 must-return (bulgewidebin A3)
except Exception as e: ctrl=f"ERROR {e}"
print("CONTROL:",ctrl[:300] if ctrl else "EMPTY",flush=True)
open(f"{W}/simbad_control.txt","w").write((ctrl or "EMPTY")+"\n")
ok=bool(ctrl) and not ctrl.startswith("ERROR")
h=pd.read_csv(f"{W}/headline_candidates.csv")
rows=[]
for _,r in h.iterrows():
    lab=f"rank{int(r['rank'])}"
    for who,ra,dec,rad in [("comp1_roman",r.ra_roman1,r.dec_roman1,5),("comp2_roman",r.ra_roman2,r.dec_roman2,5),
                            ("comp1_dr4",r.ra_dr4_1,r.dec_dr4_1,10),("comp2_dr4",r.ra_dr4_2,r.dec_dr4_2,10),
                            ("mid",r.ra_mid,r.dec_mid,min(max(5,float(r.sep)/2),60))]:
        if not ok: s="NOT_CHECKED control failed/empty"
        else:
            try: s=cone(float(ra),float(dec),float(rad)) or f"no rows within {rad:.0f}arcsec"
            except Exception as e: s=f"NOT_CHECKED query error {type(e).__name__}"
        rows.append(dict(pair=lab,who=who,ra=float(ra),dec=float(dec),radius=float(rad),simbad=s))
        time.sleep(0.2)
    print(lab,"SIMBAD done",flush=True)
pd.DataFrame(rows).to_csv(f"{W}/simbad_headline.csv",index=False)
pts=[]
for _,r in h.iterrows():
    lab=f"rank{int(r['rank'])}"
    pts.append(dict(label=lab+"_mid",ra=r.ra_mid,dec=r.dec_mid))
    pts.append(dict(label=lab+"_c1",ra=r.ra_roman1,dec=r.dec_roman1)); pts.append(dict(label=lab+"_c2",ra=r.ra_roman2,dec=r.dec_roman2))
pd.DataFrame(pts).to_csv(f"{W}/skydex_query_pts.csv",index=False)
res=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv",f"{W}/skydex_query_pts.csv",
  "--ra-col","ra","--dec-col","dec","--id-col","label","--radius","10","--out",f"{W}/skydex_matches.csv"],
  capture_output=True,text=True)
print("match.py rc",res.returncode); print(res.stdout[-2000:]); print(res.stderr[-800:])
open(f"{W}/skydex_log.txt","w").write(res.stdout+"\n"+res.stderr)
# --- flags + pixel trigger (frozen) ---
sim=pd.DataFrame(rows)
def mid_pair_flag(lab):
    if not len(sim): return "NOT_CHECKED"
    s=sim[(sim.pair==lab)&(sim.who=="mid")]
    if not len(s): return "NOT_CHECKED"
    txt=str(s.simbad.iloc[0]).lower()
    if txt.startswith("NOT_CHECKED"): return "NOT_CHECKED"
    return "PAIR_LIKE" if any(k in txt for k in ["dbl","pair","companion","**","binary"]) else "none"
sky_txt=""
try: sky_txt=open(f"{W}/skydex_matches.csv").read()
except Exception: sky_txt=""
lines=[]
for _,r in h.iterrows():
    lab=f"rank{int(r['rank'])}"
    # skydex midpoint hit: a _mid label row present in matches file (match.py only writes hits)
    sky_mid="none"
    for ln in sky_txt.splitlines():
        if lab+"_mid" in ln: sky_mid="HIT"; break
    dual = bool(r.U_label_precheck=="U1-eligible")
    mf=mid_pair_flag(lab)
    u1_prov = dual and mf=="none" and sky_mid=="none"
    lines.append(dict(rank=int(r["rank"]),sid1=int(r.sid1),sid2=int(r.sid2),dual_z_both=dual,
                      simbad_mid_flag=mf,skydex_mid_flag=sky_mid,U1_provisional=bool(u1_prov)))
flags=pd.DataFrame(lines)
flags.to_csv(f"{W}/headline_flags.csv",index=False)
n1=int(flags.U1_provisional.sum()) if len(flags) else 0
trig=f"TRIGGERED U1_provisional={n1}" if n1>=1 else f"NOT_TRIGGERED U1_provisional={n1}"
open(f"{W}/pixel_trigger.txt","w").write(trig+"\n")
print(flags.to_string(index=False) if len(flags) else "no headline")
print("PIXEL",trig)
print("DONE04")
