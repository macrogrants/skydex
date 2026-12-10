"""Targeted VizieR (IDIA mirror) cone search, 3 arcsec (5 arcsec for LAMOST fibre positions), one request per RV-bearing catalogue.
A catalogue counts as 'checked' only if the reply names it (#Name:) - otherwise FAIL (not a null)."""
from common import *
import os, re, urllib.parse
CATS=["III/283/ravedr6","III/279/rave_dr5","III/272/ravedr4","III/286/catalog","III/284/allstars","V/156/dr7slrs","V/156/dr7mrs","V/162/dr11sl","V/162/dr11m","V/164/stellar5","V/153/stellar4",
      "III/252/table8","III/213/catalog","III/190B/catalog","III/21/gcrv","III/239/catalog","III/254/crvad2","III/249/catalog","B/sb9/main","B/wds/wds","V/137D/XHIP",
      "J/A+A/616/A7/rvstdnew","J/A+A/552/A64/table1","J/ApJS/245/34/catalog","J/ApJS/251/15/catalog","J/ApJS/258/26/table1","J/A+A/659/A95/catalog","J/MNRAS/506/150/stars","J/AJ/160/120/table2","I/345/gaia2","I/355/gaiadr3","III/250/catalog","J/A+A/649/A6/table1c"]
OUT="../out/vizier_rvcats"; os.makedirs(OUT,exist_ok=True)
T=dict(TARGETS); T["Gaia BH1 (control)"]=CONTROLS["Gaia BH1"]; T["RAVE-SB1 (control)"]=CONTROLS["RAVE-SB1 G3530821802917546496"]; T["2M0521 (control)"]=CONTROLS["2M05215658+4359220"]
RV=re.compile(r"^(e_)?(H?RV|RVel|Vrad|Vr|HRV|Vhel|VHELIO|Vlos|RVcorr|RV[A-Za-z0-9_]*|rv[A-Za-z0-9_]*|Vsys|vrad|Vgam|V0|HRVmean|VHELIO_AVG|Vscatter|VSCATTER|VERR|Nvisits|NVISITS)$")
res={}
for name,t in T.items():
    res[name]={}
    for c in CATS:
        rad=5 if c.startswith("V/1") else 3
        u="https://vizier.idia.ac.za/viz-bin/asu-tsv?"+urllib.parse.urlencode({"-source":c,"-c":f"{t['ra']} {t['dec']:+f}","-c.rs":rad,"-out.max":50,"-out.add":"_r","-out.all":""})
        try:
            r=requests.get(u,headers=UA,timeout=60); txt=r.text
            if r.status_code!=200 or "#Name:" not in txt: s="FAIL: HTTP %d %s"%(r.status_code,re.sub(r"\s+"," ",txt[:120])); rows=[]
            else:
                s="OK"; lines=[l for l in txt.split("\n") if l and not l.startswith("#")]
                rows=[]
                if len(lines)>3:
                    hdr=lines[0].split("\t")
                    for l in lines[3:]:
                        d=dict(zip(hdr,[x.strip() for x in l.split("\t")])); rows.append({k:v for k,v in d.items() if (RV.match(k) or k in("_r","Obsdate","ObsDate","Date","MJD","mjd","JD","ObsID","obsid")) and v!=""})
        except Exception as e: s="FAIL: "+str(e)[:100]; rows=[]
        res[name][c]=dict(status=s,n=len(rows),rows=rows,url=u)
        if s!="OK" or rows: print(name,"|",c,"->",s,len(rows),str(rows)[:260]); sys.stdout.flush()
        time.sleep(0.4)
    json.dump(res,open(f"{OUT}/summary.json","w"),indent=0)
print("FAIL count:",sum(1 for a in res.values() for b in a.values() if b["status"]!="OK"),"of",sum(len(a) for a in res.values()))
