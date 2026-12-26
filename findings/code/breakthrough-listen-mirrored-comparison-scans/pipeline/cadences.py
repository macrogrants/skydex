# ABACAD cadences of the published L-band table with true pointings of the ON and OFF scans, and the number of published ON-only event groups in each
import sys,re,json,csv,collections,pickle,ast
sys.path.insert(0,"code")
import numpy as np
from classify_all import scans,classify; from offsets_hip import hip,starpos,sep
BAND=sys.argv[1] if len(sys.argv)>1 else "L"; rng={"L":(1100,1900),"S":(1800,2900)}[BAND]
S=scans(); P=[p for p in json.load(open("data/price_table.json")) if p["band"]==BAND]
U={}
for (t,n,m,f),L in S.items():
    if t!="GBT" or not rng[0]<=f<=rng[1]: continue
    x=L[0]; g=re.search(r"guppi_(\d{5})_(\d{5})_.*?_(\d{4})\.",x["url"])
    if not g: continue
    h=re.fullmatch(r"(?i)(?:DIAG_)?HIP_?(\d+)[A-Z]{0,2}",n); k=(int(g[1]),int(g[3]),x["url"].split("/")[4])
    if h and int(h[1]) in hip:
        r,d=starpos(int(h[1]),m); c,_=classify(x["ra"],x["decl"],r,d,2.0); pt=(x["ra"],x["decl"]) if c in("sign","other") else (r,d)
    else: c="?"; pt=(x["ra"],x["decl"])
    U.setdefault((int(g[1]),int(g[2])),dict(name=n,scan=int(g[3]),cls=c,pt=pt,mjd=x["mjd"],hdr=(x["ra"],x["decl"]),sess=k[2]))
T=sorted(U.items()); IX={k:i for i,(k,_) in enumerate(T)}
E=collections.defaultdict(list)
for r in csv.DictReader(open(f"cache/papers/{BAND.lower()}band2019_events.csv")):
    g=re.search(r"guppi_(\d{5})_(?:\d{5}_)?.*?_(\d{4})\.",r["FileID"]); snr=[float(v) for v in re.findall(r"[\d.]+(?:e[+-]?\d+)?",r["SNR"])]
    E[(int(g[1]),int(g[2]),re.sub(r"\W","",r["Source"].upper()))].append((r["Source"].upper(),float(r["FreqMid"]),int(r["Nevent"]),max(snr or [0])))
C=[]
for p in P:
    best=[(abs(u["mjd"]-p["mjd"]),d,s,u) for (d,s),u in U.items() if abs(u["mjd"]-p["mjd"])<0.003 and re.sub(r"\W","",u["name"])==re.sub(r"\W","",p["target"].upper())]
    if not best: C.append(dict(target=p["target"],mjd=p["mjd"],dec=p["dec"],ok=False)); continue
    _,d,s,u=min(best,key=lambda q:q[0]); i0=IX[(d,s)]; seq=[T[i0+i][1] if i0+i<len(T) and T[i0+i][1]["mjd"]-u["mjd"]<0.04 else None for i in range(6)]
    on=seq[0::2]; off=seq[1::2]
    on=[o for o in on if o and o["name"]==u["name"]]; off=[o for o in off if o and o["name"]!=u["name"]]
    ev=[e for o in on for e in E.get((d,o["scan"],re.sub(r"\W","",o["name"])),[])]
    C.append(dict(target=p["target"],mjd=p["mjd"],dec=p["dec"],ok=len(on)>=2 and len(off)==3,on_cls=[o["cls"] for o in on],off=[o["name"] for o in off],off_cls=[o["cls"] for o in off],
        off_sep=[sep(*u["pt"],*o["pt"])/60 for o in off],off_mjd=[o["mjd"] for o in off],on_pt=u["pt"],off_pt=[o["pt"] for o in off],n=len(ev),nbin=len({int(e[1]) for e in ev}),snr=sorted([e[3] for e in ev])[-5:]))
print(BAND,"cadences",len(C),"with full ON/OFF set",sum(c["ok"] for c in C),"events matched",sum(c.get("n",0) for c in C),"of",sum(len(v) for v in E.values()))
json.dump(C,open(f"data/cadences_{BAND}.json","w"))
