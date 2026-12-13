import os
for k in ["OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"]: os.environ[k]="1"
import pandas as pd, requests, time, math, datetime
UA={"User-Agent":"muse-m13wd/1.0"}
def tap(ep,adql):
 url=ep+"?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY="+requests.utils.quote(adql)
 r=requests.get(url,headers=UA,timeout=120); r.raise_for_status(); return r.text
def cone(ep,ra,dec,rad):
 h=rad/3600.0
 adql=f"SELECT TOP 50 main_id, otype, ra, dec FROM basic WHERE ra BETWEEN {ra-h:.6f} AND {ra+h:.6f} AND dec BETWEEN {dec-h:.6f} AND {dec+h:.6f}"
 txt=tap(ep,adql); lines=[l for l in txt.strip().splitlines() if l.strip()]
 if len(lines)<2: return []
 out=[]
 for ln in lines[1:]:
  parts=[p.strip().strip(chr(34)) for p in ln.split(",")]
  try: r2=float(parts[2]); d2=float(parts[3])
  except Exception: continue
  sep=math.hypot((r2-ra)*math.cos(math.radians(dec)),d2-dec)*3600
  if sep<=rad: out.append((sep,ln))
 return sorted(out)
ENDPOINTS=["https://simbad.harvard.edu/simbad/sim-tap/sync","https://simbad.cds.unistra.fr/simbad/sim-tap/sync"]
log=[datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")]; ctrl=False; EP=None
for ep in ENDPOINTS:
 try:
  r=cone(ep,301.564,44.457,30); log.append(f"CONTROL {ep} KIC8462852 cone30as rows={len(r)} {r[:1]}")
  if r and min(s for s,_ in r)<2.0: ctrl=True; EP=ep; break
 except Exception as e: log.append(f"CONTROL {ep} FAILED {type(e).__name__}: {e}")
print("\n".join(log),flush=True)
pix=pd.read_csv("./work/muse_m13wd/results/pixel.csv")
rows=[]
for _,x in pix.iterrows():
 rec=dict(role=x.role,ra=float(x.ra),dec=float(x.dec),mag=float(x.mag))
 if not ctrl: rec["simbad"]="not checked - SIMBAD TAP control failed"
 else:
  try:
   r=cone(EP,float(x.ra),float(x.dec),5); rec["simbad_n5"]=len(r); rec["simbad"]=" | ".join(f"{s:.1f}as {l}" for s,l in r[:3]) if r else "no rows within 5 arcsec"
  except Exception as e: rec["simbad"]=f"not checked - {type(e).__name__}: {e}"
 rows.append(rec); print(rec,flush=True); time.sleep(0.3)
pd.DataFrame(rows).to_csv("./work/muse_m13wd/results/simbad_pixel.csv",index=False)
open("./work/muse_m13wd/results/simbad_log.txt","w").write("\n".join(log)+f"\nctrl_ok={ctrl} EP={EP}\n")
print("DONE ctrl",ctrl)
