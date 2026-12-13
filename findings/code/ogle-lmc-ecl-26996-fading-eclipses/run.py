"""Reproduce the OGLE and matched TESS analysis in a clean working directory."""
from pathlib import Path
import csv
import hashlib
import requests
import numpy as np
import matplotlib.pyplot as plt
from photometry import cat, sector

root = Path(__file__).resolve().parent
with (root / "inputs.csv").open() as f:
    hashes = {r["product"]: r["sha256"] for r in csv.DictReader(f)}

def fetch(name, url, **params):
    path = Path(name)
    if not path.exists():
        response = requests.get(url, params=params, timeout=180)
        response.raise_for_status()
        path.write_bytes(response.content)
    if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[name]:
        if name.endswith(".dat"):
            raise ValueError("Unexpected OGLE revision")
        print("Check MAST repackaging or updated product:", name)

fetch("26996.dat", "https://www.astrouw.edu.pl/ogle/ogle4/OCVS/lmc/ecl/phot/I/OGLE-LMC-ECL-26996.dat")
t, m, e = np.loadtxt("26996.dat").T
ok = (e > 0) & (e <= .1) & np.isfinite(t+m+e)
idx = np.where(ok)[0]
idx = idx[t[idx].argsort()]
t, m = t[idx], m[idx]
phase = ((t-2460002.2889)/3.8479193+.25) % 1-.25
k = int(.35*len(t))
fig, (top, bottom) = plt.subplots(2, 1, figsize=(9, 6), layout="constrained")
colors = ["#075e76", "#8496a6", "#cb5520"]
blocks = [slice(None,k), slice(k,-k), slice(-k,None)]
with open("depths.csv","w",newline="") as f:
    w = csv.writer(f)
    w.writerow("block visits start end baseline count07 nprimary primary nsecondary secondary".split())
    for label, color, block in zip(["Early","Middle","Late"],colors,blocks):
        x = phase[block]
        dist = abs((x+.5)%1-.5)
        baseline = np.median(m[block][(dist>.14)&(dist<.32)])
        y = m[block]-baseline
        row = [label,len(x),t[block][0],t[block][-1],baseline,sum(y>.07)]
        for center in [0,.45]:
            core = y[abs(x-center)<.025]
            row.extend([len(core),np.median(core)])
        w.writerow(row)
        top.scatter(2000+(t[block]-2451545)/365.25,y,c=color,s=8,alpha=.78,label=label)
        bottom.scatter(x,y,c=color,s=8,alpha=.78)
print("Primary visits since 2022",sum((t>=2459580)&(abs(phase)<.025)))
for ax in (top,bottom):
    ax.set_ylim(.20,-.09)
    ax.set_ylabel("Dimming (mag)")
    ax.grid(axis="y",alpha=.2)
    ax.spines[["top","right"]].set_visible(False)
top.set_title("OGLE-LMC-ECL-26996    /    I band",loc="left",weight="bold")
top.legend(frameon=False,ncol=3,loc="lower right")
top.set_xlabel("Year")
bottom.set_xlabel("Orbital phase at 3.8479193 days")
for center in [0,.45]:
    bottom.axvspan(center-.025,center+.025,color="#425983",alpha=.09)
fig.savefig("fading.png",dpi=125)

with open("contrasts.csv","w",newline="") as f:
    w = csv.writer(f)
    w.writerow("star group test sectors positive events deficit se".split())
    for group, sectors in enumerate([[27,28,29,30,31,32,33,34,36,37,38,39],[87,88,89,90,93,94,95,96,97,98]]):
        data = []
        for s in sectors:
            pair = []
            for star, (ra,dec,*_) in cat.items():
                fetch(f"{star}_{s}.zip", "https://mast.stsci.edu/tesscut/api/v0.1/astrocut",
                      ra=round(ra,8),dec=round(dec,8),sector=s,x=9,y=9,units="px")
                pair.append(sector(star,s))
            if min(a for a,b in pair)<1:
                print("Excluded pair",s)
                continue
            for _,rows in pair:
                data.extend(rows)
        for star in cat:
            for test in ["P","S","A","B","inj"]:
                vals = [(s,v) for n,s,key,cycle,v in data if n==star and key==test]
                z = np.array([v for s,v in vals])
                pos = [np.median([v for i,v in vals if i==s])>0 for s in set(i for i,v in vals)]
                d = np.median(z)
                w.writerow([star,group,test,len(pos),sum(pos),len(z),d,1.86*np.median(abs(z-d))/np.sqrt(len(z))])
