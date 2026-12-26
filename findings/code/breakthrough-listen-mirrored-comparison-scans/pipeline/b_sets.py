# second, separately written reconstruction of the six-scan sets from scan order; events from the published csv by scan
import pickle,csv,re,collections,json
import numpy as np
from astropy.coordinates import SkyCoord,EarthLocation,AltAz
from astropy.time import Time
import astropy.units as u
from astropy.utils import iers; iers.conf.auto_download=False; iers.conf.iers_degraded_accuracy="warn"
scan,rows=pickle.load(open("out/scan.pkl","rb"))
info={r[0]:r for r in rows}
L=[k for k,s in scan.items() if 1100<(s["fc"] or 0)<1900]; L.sort(key=lambda k:(k[0],k[1]))
ev=collections.Counter(); evf=collections.defaultdict(list)
for r in csv.DictReader(open("../cache/papers/lband2019_events.csv")):
    g=re.search(r"guppi_(\d{5})_(?:(\d{5})_)?.*?_(\d{4})\.",r["FileID"]); 
    k=(int(g[1]),int(g[2] or -1),r["Source"].upper()); ev[k]+=1; evf[k].append((float(r["FreqMid"]),float(r["DriftRateMax"]),r["SNR"]))
print("events",sum(ev.values()),"without seconds",sum(v for k,v in ev.items() if k[1]<0))
GB=EarthLocation.from_geodetic(-79.83983*u.deg,38.43312*u.deg,807*u.m)
def true(k):
    if k in info:
        r=info[k]; return (r[4],-r[5]) if (r[8]=="mirror" and abs(r[5])>1) else (r[4],r[5])
    s=scan[k]; return (min(s["ra"]),min(s["de"]))
sets=[]; i=0; norm=lambda s:re.sub(r"\W","",s.upper())
while i+5<len(L):
    w=L[i:i+6]; n=[norm(scan[k]["name"]) for k in w]; t=[scan[k]["mjd"] for k in w]
    if n[0]==n[2]==n[4] and n[1]!=n[0] and n[3]!=n[0] and n[5]!=n[0] and t[5]-t[0]<0.04:
        a=SkyCoord([true(k)[0] for k in w]*u.deg,[true(k)[1] for k in w]*u.deg)
        sp=[a[0].separation(a[j]).deg for j in(1,3,5)]
        kd=[(info[k][8] if (k in info and abs(info[k][5])>1) else "na") for k in w]
        n_ev=sum(ev[(k[0],k[1],scan[k]["name"].upper())]+ev[(k[0],-1,scan[k]["name"].upper())] for k in (w[0],w[2],w[4]))
        dt=np.diff(t)*86400
        aa=a[0].transform_to(AltAz(obstime=Time(t[2],format="mjd"),location=GB))
        sets.append(dict(k=w,name=scan[w[0]]["name"],mjd=t[0],ra=a[0].ra.deg,de=a[0].dec.deg,sep=sp,kind=kd,n=n_ev,gap=dt.tolist(),az=aa.az.deg,el=aa.alt.deg,names=n)); i+=6
    else: i+=1
print("sets",len(sets),"events in sets",sum(s["n"] for s in sets))
full=[s for s in sets if [s["kind"][j] for j in(1,3,5)]==["mirror"]*3 and s["kind"][0]!="mirror"]
both=[s for s in sets if s["kind"][0]=="mirror"]; part=[s for s in sets if s not in full and s not in both and "mirror" in s["kind"]]
ordi=[s for s in sets if "mirror" not in s["kind"]]
for lab,S in(("OFF mirrored",full),("both",both),("part",part)):
    for s in S: print(lab,s["name"],Time(s["mjd"],format="mjd").iso[:16],"dec %.1f az %.0f el %.0f"%(s["de"],s["az"],s["el"]),np.round(s["sep"],1),"n",s["n"],"gap",np.round(s["gap"]).astype(int),"mean %.0f"%np.mean(s["gap"]))
o=np.array([s["n"] for s in ordi]); f=np.array([s["n"] for s in full]); print("ordinary",len(o),np.median(o),o.mean(),"full",f,np.median(f),f.mean(),"share of ordinary sets with n>=9:",(o>=9).mean(),">=19",(o>=19).mean())
rng=np.random.default_rng(1)
def p(a,b,N=100000):
    z=np.r_[a,b]; na=len(a); m=np.array([rng.choice(z,na,replace=False).mean() for _ in range(N)]); return (1+(m>=a.mean()).sum())/(N+1)
print("p all",p(f,o))
def ctl(lab,c):
    q=np.array([s["n"] for s in ordi if c(s)]); print(lab,len(q),"median",np.median(q),"mean %.1f"%q.mean(),"max",q.max(),"share>=19 %.2f"%(q>=19).mean(),"p",p(f,q,20000) )
ctl("MJD 57508-57531, true dec -20..-5",lambda s:57507.5<s["mjd"]<57531 and -20<s["de"]<-5)
ctl("any date dec -16..-11",lambda s:-16<s["de"]<-11)
ctl("any date dec -20..-5",lambda s:-20<s["de"]<-5)
ctl("dec -16..-11, az within 150-230",lambda s:-16<s["de"]<-11 and 150<s["az"]<230)
ctl("any, el 30-40 & az 150-230",lambda s:28<s["el"]<41 and 150<s["az"]<230)
ctl("2016 May-July dec<-5",lambda s:57508<s["mjd"]<57600 and s["de"]<-5)
g=np.array([np.mean(s["gap"]) for s in ordi]); print("gap ordinary median",np.median(g),"16-84",np.percentile(g,[16,84]),"share > 399:",(g>399).mean())
days={int(s["mjd"]) for s in full}; g=np.array([np.mean(s["gap"]) for s in ordi if int(s["mjd"]) in days]); print("same day gaps n",len(g),"min max",g.min(),g.max())
pickle.dump((sets,full,both,part,ordi,dict(evf)),open("out/sets.pkl","wb"))
from math import log
