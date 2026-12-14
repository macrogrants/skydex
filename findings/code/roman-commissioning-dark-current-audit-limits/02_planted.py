import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[v]="1"
import json, collections, re
OUT="work/muse_darkcensus"
def classify(token,optical,etype):
    t_dark=(token or "").lower()=="dark"
    h_dark=((optical or "").lower()=="dark") or ("DARK" in (etype or "").upper())
    if t_dark and not h_dark: return "CONFLICT-token-dark-header-not"
    if h_dark and not t_dark: return "CONFLICT-header-dark-token-not"
    return "DARK" if t_dark else "NON-DARK"
def count_dark_lines(lines):
    n=0; exps=set()
    for line in lines:
        key=line.split("\t")[0]
        if "dark" in key.lower():
            n+=1
            b=key.rsplit("/",1)[-1].split("_")
            if len(b)>=2: exps.add(b[0]+"_"+b[1])
    return n,exps
recs=[]
filt=["F062","F087","F106","F129","F146","F158","F184","F213"]
for i in range(20):
    f=filt[i%len(filt)]; recs.append(dict(kind="imaging",token=f.lower(),optical=f,etype="WFI_IMAGE",expect="NON-DARK"))
for i in range(20):
    recs.append(dict(kind="dark-token",token="dark",optical="DARK",etype="WFI_FLAT",expect="DARK"))
for i in range(5):
    recs.append(dict(kind="header-only-dark",token="f146",optical="DARK",etype="WFI_FLAT",expect="CONFLICT"))
for i in range(5):
    recs.append(dict(kind="token-only-dark",token="dark",optical="F146",etype="WFI_IMAGE",expect="CONFLICT"))
conf=col=0; by=collections.Counter()
for r in recs:
    got=classify(r["token"],r["optical"],r["etype"]); r["got"]=got
    ok = (got==r["expect"]) or (r["expect"]=="CONFLICT" and got.startswith("CONFLICT"))
    by[(r["kind"],r["expect"],got,ok)]+=1
    if r["expect"]=="CONFLICT" and got.startswith("CONFLICT"): conf+=1
    if r["expect"]!="CONFLICT" and got==r["expect"]: col+=1
# fake keys lines
lines=[]
for i in range(3):
    lines.append(f"roman/public/9999/L2/r0999901001001001001_000{i+1}_wfi01_dark_cal.asdf\t2026-12-09T00:00:00.000Z\t1000")
    lines.append(f"roman/public/9999/L2/r0999901001001001001_000{i+1}_wfi01_dark_wcs.asdf\t2026-12-09T00:00:00.000Z\t1000")
for i in range(4):
    lines.append(f"roman/public/9999/L2/r0999902002002002002_000{i+1}_wfi01_f146_cal.asdf\t2026-12-09T00:00:00.000Z\t1000")
n,exps=count_dark_lines(lines)
fake_ok = (n==6 and len(exps)==3)
res=dict(n_planted=len(recs),correct_nonconflict=col,n_nonconflict=40,conflicts_flagged=conf,n_conflict=10,fake_keys_dark=n,fake_keys_distinct_exposures=len(exps),fake_keys_ok=fake_ok,by={str(k):v for k,v in sorted(by.items())},records=recs)
passed = (col==40 and conf==10 and fake_ok)
res["PASS"]=bool(passed)
open(OUT+"/planted.json","w").write(json.dumps(res,indent=1)+"\n")
print("PLANTED nonconflict correct %d/40 conflicts flagged %d/10 fake-keys dark %d distinct-exp %d PASS=%s"%(col,conf,n,len(exps),passed),flush=True)
