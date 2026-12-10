"""Step 8: NOIRLab Source Catalog DR2 proper motions (ground-based, DECam/Mosaic/Bok; Data Lab TAP nsc_dr2.object)
for sources within 2" of each pair position -- the only PM source for components too faint for Gaia.
Ground seeing (~1") blends the closer pairs, so an NSC row usually describes the blend.
Control (can fail): Gaia DR4 field stars 20<G<21.3 within 6' of the pairs with DR4 PM > 10 mas/yr: is the NSC PM
significant (>=3 sigma) for them, and does it agree with Gaia?"""
from common import *
CHI3=11.83
def nsc(ra,de,rad):
    return tap("datalab",f"SELECT id,ra,dec,pmra,pmraerr,pmdec,pmdecerr,deltamjd,ndet,gmag,rmag,imag,zmag,class_star,fwhm FROM nsc_dr2.object WHERE 't'=Q3C_RADIAL_QUERY(ra,dec,{ra},{de},{rad/3600})",timeout=90)
def stat(x):
    a,ae,d,de_=[f(x[k]) for k in ("pmra","pmraerr","pmdec","pmdecerr")]
    if not (ae>0 and de_>0) or ae>900: return None,None,None
    return math.hypot(a,d), math.hypot(ae,de_)/math.sqrt(2), (a/ae)**2+(d/de_)**2
comp=list(csv.DictReader(open(OUT+"/components.csv"))); out=[]
for p in pairs():
    ra,de=f(p["ra"]),f(p["dec"])
    try: r=nsc(ra,de,2.5); st="OK" if r else "NO_SOURCE"
    except LookupFailed as e: r=[]; st="LOOKUP_FAILED"; print(p["uid"],str(e)[:200])
    if not r: out.append({"target":p["uid"],"status":st})
    for x in r:
        pm,err,chi=stat(x); cs=[c for c in comp if c["uid"]==p["uid"]]
        d={("AB"[int(c["comp"])-1]):round(sep_arcsec(f(x["ra"]),f(x["dec"]),f(c["ra"]),f(c["dec"])),2) for c in cs}
        x.update({"target":p["uid"],"status":"OK","d_A":d["A"],"d_B":d["B"],"pm_tot":pm and round(pm,1),"pm_err1d":err and round(err,1),"pm_chi2":chi and round(chi,2),"pm3":(chi>=CHI3) if chi is not None else "","baseline_yr":round(f(x["deltamjd"])/365.25,2)})
        out.append(x)
    time.sleep(0.4)
wcsv(OUT+"/nsc_pm.csv",out,["target","status","id","ra","dec","d_A","d_B","rmag","imag","zmag","ndet","baseline_yr","class_star","fwhm","pmra","pmraerr","pmdec","pmdecerr","pm_tot","pm_err1d","pm_chi2","pm3"])
for x in out: print(x["target"],x["status"],"dA",x.get("d_A"),"dB",x.get("d_B"),"r",str(x.get("rmag"))[:5],"ndet",x.get("ndet"),"base",x.get("baseline_yr"),"pm",x.get("pm_tot"),"+-",x.get("pm_err1d"),"chi2",x.get("pm_chi2"),"pm3",x.get("pm3"),"cs",str(x.get("class_star"))[:4],flush=True)
# control
ctl=[r for r in csv.DictReader(open(OUT+"/gaia_field_control.csv"))]
ids=[r["source_id"] for r in ctl if f(r["pm_chi2"])>100][:200]
g=[]
for i in range(0,len(ids),50):
    g+=tap("gaia",f"SELECT source_id,ra,dec,phot_g_mean_mag,pmra,pmdec FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(ids[i:i+50])})")
g=[x for x in g if math.hypot(f(x["pmra"]),f(x["pmdec"]))>10][:60]
rows=[];n=n3=nf=0
for x in g:
    try: r=nsc(f(x["ra"]),f(x["dec"]),0.7)
    except LookupFailed: nf+=1; continue
    if not r: rows.append({"gaia":x["source_id"],"status":"NO_NSC_SOURCE"}); continue
    y=min(r,key=lambda y:sep_arcsec(f(x["ra"]),f(x["dec"]),f(y["ra"]),f(y["dec"])))
    pm,err,chi=stat(y)
    if chi is None: rows.append({"gaia":x["source_id"],"status":"NSC_NO_PM"}); continue
    n+=1; n3+=chi>=CHI3
    rows.append({"gaia":x["source_id"],"status":"OK","G":x["phot_g_mean_mag"],"gaia_pmra":x["pmra"],"gaia_pmdec":x["pmdec"],"nsc_pmra":y["pmra"],"nsc_pmdec":y["pmdec"],"nsc_pmraerr":y["pmraerr"],"nsc_pmdecerr":y["pmdecerr"],"nsc_chi2":round(chi,2),"nsc_pm3":chi>=CHI3,"baseline_yr":round(f(y["deltamjd"])/365.25,2)})
    time.sleep(0.3)
wcsv(OUT+"/nsc_control.csv",rows,["gaia","status","G","gaia_pmra","gaia_pmdec","nsc_pmra","nsc_pmdec","nsc_pmraerr","nsc_pmdecerr","nsc_chi2","nsc_pm3","baseline_yr"])
ok=[r for r in rows if r["status"]=="OK"]
import statistics as S
if ok:
    print(f"NSC CONTROL: {len(g)} Gaia DR4 stars (20<G<21.3, PM>10 mas/yr); NSC PM available for {n}; NSC flags {n3} at >=3 sigma; lookups failed {nf}")
    print("  median |NSC-Gaia| pmra, pmdec:",round(S.median(abs(f(r['nsc_pmra'])-f(r['gaia_pmra'])) for r in ok),1),round(S.median(abs(f(r['nsc_pmdec'])-f(r['gaia_pmdec'])) for r in ok),1),"mas/yr; median NSC 1-sigma:",round(S.median(f(r['nsc_pmraerr']) for r in ok),1))
    print("  median normalised residual |dpmra|/err:",round(S.median(abs(f(r['nsc_pmra'])-f(r['gaia_pmra']))/f(r['nsc_pmraerr']) for r in ok),2))
