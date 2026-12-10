import requests, sys, time
names=["Gaia17bpp","ASASSN-21co","ASASSN-24fw","KH 15D","AA Tau","V409 Tau","V1184 Tau","V718 Per","DM Ori","GM Cep","RZ Psc","V2492 Cyg","V582 Aur","ZTF J185259.31+124955.2","ZTF J013906.17+524536.89","EPIC 204278916","V354 Mon","HQ Tau","Gaia21bcv","V1334 Tau","EPIC 204638512","2MASS J22572702+6241074","Gaia DR3 6847340813826419200","WD 1145+017","V733 Cep","PV Cep","Gaia18cjk","ASASSN-21qj","V1647 Ori","CVSO 30","EPIC 205151387","V1515 Cyg","Gaia20bdk","HBC 722","V347 Aur","VV Ser","UX Ori","WW Vul","IL Cep","V1117 Her","ASASSN-V J192114.84+624950.8","ASASSN-V J181654.06-202117.6","Gaia19bld"]
print("name,ra,dec,status")
for n in names:
    try:
        r=requests.get("https://simbad.cfa.harvard.edu/simbad/sim-tap/sync",params={"request":"doQuery","lang":"adql","format":"csv","query":f"SELECT b.ra,b.dec,b.otype,b.main_id FROM ident i JOIN basic b ON b.oid=i.oidref WHERE i.id=\x27{n}\x27"},headers={"User-Agent":"astro-research-script/1.0"},timeout=40)
        L=r.text.strip().split("\n")
        if r.status_code==200 and len(L)>1: ra,dec=L[1].split(",")[:2]; print(f"{n},{ra},{dec},ok")
        elif r.status_code==200: print(f"{n},,,notfound")
        else: print(f"{n},,,http{r.status_code}")
    except Exception as e: print(f"{n},,,error")
    time.sleep(0.3)
