import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import io, json, time, datetime
import numpy as np, pandas as pd, requests
UA={"User-Agent":"muse-radiocounter/1.0 (public catalogue cross-match)"}
OUT="work/muse_radiocounter"; os.makedirs(OUT,exist_ok=True)
log=open(f"{OUT}/01_log.txt","w")
def say(*a):
    s=" ".join(str(x) for x in a); print(s,flush=True); log.write(s+"\n"); log.flush()
def now(): return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
VIZ=["https://vizier.cfa.harvard.edu/viz-bin/asu-tsv","https://vizier.cds.unistra.fr/viz-bin/asu-tsv","https://vizier.idia.ac.za/viz-bin/asu-tsv"]
def parse_tsv(txt):
    lines=[l for l in txt.split("\n") if l and not l.startswith("#")]
    if len(lines)<3: return pd.DataFrame()
    hdr=lines[0].split("\t"); body=[l.split("\t") for l in lines[3:]]; body=[b for b in body if len(b)==len(hdr)]
    d=pd.DataFrame(body,columns=hdr)
    for c in d.columns:
        s=d[c].astype(str).str.strip(); v=pd.to_numeric(s.replace("",np.nan),errors="coerce")
        if v.notna().sum()>=0.98*(s!="").sum() and (s!="").sum()>0 and c not in ("CompName","FIRST"):
            d[c]=v
        else: d[c]=s
    return d
def vizier(table,ra,dec,rad,cols,timeout=120):
    q="-source=%s&-out.max=200000&-out=%s&-c=%.6f%+.6f&-c.rd=%.5f&-c.eq=J2000"%(table,cols,ra,dec,rad)
    errs=[]
    for host in VIZ:
        try:
            r=requests.get(host+"?"+q,headers=UA,timeout=timeout)
            say(now(),"vizier",host.split("/")[2],table,f"centre={ra:.5f},{dec:.5f} r={rad:.3f}",r.status_code,len(r.text))
            if r.status_code==200 and "#" in r.text[:80]:
                d=parse_tsv(r.text); say(" rows",len(d)); return d,host
            errs.append(f"{host} HTTP{r.status_code}")
        except Exception as e:
            errs.append(f"{host} {e!r}"); say(" err",host,repr(e)[:200])
        time.sleep(2)
    return None,"FAILED "+"|".join(errs)
def tap(url,q,timeout=120):
    for att in range(2):
        try:
            r=requests.post(url,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",MAXREC="50000",QUERY=q),headers=UA,timeout=timeout)
            say(now(),"tap",url.split("/")[2],r.status_code,len(r.text))
            if r.status_code==200 and not r.text.lstrip().startswith("<"):
                return pd.read_csv(io.StringIO(r.text)),"OK"
            say(" bad",r.text[:250])
        except Exception as e: say(" err",repr(e)[:250])
        time.sleep(3)
    return None,"FAILED"
def footprint(prog):
    meta=pd.read_csv(f"work/highz/cat/{prog}/meta_0.csv").drop_duplicates("cell")
    meta["proj"]=meta.cell.str[:6]; meta["gx"]=meta.cell.str.extract(r"x(\d+)y")[0].astype(int); meta["gy"]=meta.cell.str.extract(r"y(\d+)")[0].astype(int)
    # cell side from dec steps (cells square on sky approx)
    side_dec=[]
    for _,g in meta.groupby("proj"):
        for _,row in g.groupby("gx"):
            r=row.sort_values("gy"); side_dec+=list(np.abs(np.diff(r.dec_c.values)))
    side=float(np.median([s for s in side_dec if s>0.01]))
    ra_c=meta.ra_c.values; dec_c=meta.dec_c.values
    def in_cells(ra,dec):
        ra=np.asarray(ra,float); dec=np.asarray(dec,float); ins=np.zeros(len(ra),bool)
        # RA half-width scaled: cell side in dec = side; in ra (deg) side/cos(dec_cell) approx per axis using source dec
        for i in range(0,len(ra),1000):
            half_ra=(side/2)/np.cos(np.deg2rad(dec[i:i+1000]))[:,None]
            ins[i:i+1000]=((np.abs(ra[i:i+1000,None]-ra_c[None,:])<=half_ra)&(np.abs(dec[i:i+1000,None]-dec_c[None,:])<=side/2)).any(axis=1)
        return ins
    gx,gy=np.meshgrid(np.arange(ra_c.min()-side,ra_c.max()+side,0.005),np.arange(dec_c.min()-side,dec_c.max()+side,0.005))
    inside=in_cells(gx.ravel(),gy.ravel()).reshape(gx.shape)
    area=float(inside.sum()*(0.005**2)*np.cos(np.deg2rad(dec_c.mean())))
    ramin,ramax,decmin,decmax=float(ra_c.min()),float(ra_c.max()),float(dec_c.min()),float(dec_c.max())
    cra,cdec=(ramin+ramax)/2,(decmin+decmax)/2
    halfdiag=0.5*np.hypot((ramax-ramin)*np.cos(np.deg2rad(cdec)),decmax-decmin)
    info=dict(prog=prog,n_cells=int(len(meta)),cell_side_deg=side,area_deg2=area,bbox=[ramin,ramax,decmin,decmax],centre=[float(cra),float(cdec)],cone_radius_deg=float(halfdiag+0.1),filts=sorted(meta.filt.unique().tolist()))
    say(prog,info)
    json.dump(info,open(f"{OUT}/footprint_{prog}.json","w"),indent=1)
    return info,in_cells
VLASS_COLS="CompName,RAJ2000,DEJ2000,e_RAJ2000,e_DEJ2000,Ftot,e_Ftot,Fpeak,e_Fpeak,DCMaj,DupFlag,QualFlag,MainSample,_RAJ2000,_DEJ2000"
FIRST_COLS="FIRST,RAJ2000,DEJ2000,p(S),Fpeak,Fint,Rms,Maj,Min,_RAJ2000,_DEJ2000"
CASDA="https://casda.csiro.au/casda_vo_tools/tap/sync"
for prog in ["1062","1084"]:
    info,in_cells=footprint(prog); cra,cdec=info["centre"]; rad=info["cone_radius_deg"]
    for cat,table,cols in [("vlass","J/ApJS/255/30/comp",VLASS_COLS),("first","VIII/92/first14",FIRST_COLS)]:
        d,host=vizier(table,cra,cdec,rad,cols)
        if d is None:
            say(prog,cat,"FAILED",host); json.dump(dict(status="FAILED",detail=str(host),checked=now()),open(f"{OUT}/fetch_{prog}_{cat}.json","w"),indent=1); continue
        d.to_csv(f"{OUT}/radio_raw_{prog}_{cat}.csv",index=False)
        if len(d):
            racol=" _RAJ2000".strip(); racol="_RAJ2000"; deccol="_DEJ2000"
            d["in_footprint"]=in_cells(d[racol].astype(float).values,d[deccol].astype(float).values)
        else:
            d["in_footprint"]=pd.Series([],dtype=bool)
        d.to_csv(f"{OUT}/radio_raw_{prog}_{cat}.csv",index=False)
        nin=int(d.in_footprint.sum()) if len(d) else 0
        say(prog,cat,"raw",len(d),"in_footprint",nin)
        json.dump(dict(status="OK",host=str(host),n_raw=int(len(d)),n_foot=nin,checked=now()),open(f"{OUT}/fetch_{prog}_{cat}.json","w"),indent=1)
        time.sleep(1)
    if prog=="1062":
        # RACS-low single cone first (timeout recorded if fails)
        q="SELECT source_name, ra, e_ra, dec, e_dec, total_flux_source, e_total_flux_source, peak_flux, e_peak_flux, maj_axis, min_axis, posang FROM AS110.racs_dr1_sources_galacticcut_v2021_08_v02 WHERE 1=CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',%.5f,%.5f,%.5f))"%(cra,cdec,rad)
        d,st=tap(CASDA,q,timeout=120)
        if d is None:
            say(prog,"racs_low FAILED single cone rad",rad); json.dump(dict(status="FAILED",checked=now()),open(f"{OUT}/fetch_{prog}_racs_low.json","w"),indent=1)
        else:
            d["in_footprint"]=in_cells(d.ra.astype(float).values,d.dec.astype(float).values) if len(d) else []
            d.to_csv(f"{OUT}/radio_raw_{prog}_racs_low.csv",index=False)
            say(prog,"racs_low raw",len(d),"in_footprint",int(pd.Series(d.in_footprint).astype(bool).sum()))
            json.dump(dict(status="OK",n_raw=int(len(d)),n_foot=int(pd.Series(d.in_footprint).astype(bool).sum()),checked=now()),open(f"{OUT}/fetch_{prog}_racs_low.json","w"),indent=1)
say("DONE")
