"""Step 4: CatWISE2020 + unWISE (2019) sources within 6" of each pair and each validation target (IRSA TAP),
plus Euclid DR1 PHZ star/galaxy/QSO probabilities for both components.
WISE W1/W2 PSF FWHM ~6": every pair here (<=3.4") is one WISE source at best; colours are for the blend."""
from common import *
VAL=json.load(open(HERE+"/validation_targets.json"))
tg=[(p["uid"],f(p["ra"]),f(p["dec"])) for p in pairs()]+[(v["name"],v["ra"],v["dec"]) for v in VAL]
cw=[];uw=[]
for name,ra,de in tg:
    try:
        r=tap("irsa",f"SELECT source_name,ra,dec,w1mpro,w1sigmpro,w2mpro,w2sigmpro,w1snr,w2snr,nb,na,pmra,pmdec,sigpmra,sigpmdec,w1mpro_pm,w2mpro_pm,rchi2_pm,cc_flags,ab_flags FROM catwise_2020 WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},{6/3600}))=1",timeout=60)
        st="OK" if r else "NO_SOURCE"
    except LookupFailed as e: r=[]; st="LOOKUP_FAILED"; print(name,"catwise",str(e)[:150])
    if not r: cw.append({"target":name,"status":st})
    for x in r:
        x["target"]=name; x["status"]="OK"; x["d"]=round(sep_arcsec(ra,de,f(x["ra"]),f(x["dec"])),2)
        x["w1w2"]=round(f(x["w1mpro"])-f(x["w2mpro"]),3); x["w1w2_err"]=round(math.hypot(f(x["w1sigmpro"]),f(x["w2sigmpro"])),3)
        # CatWISE PMs are arcsec/yr
        a,sa,d,sd=f(x["pmra"]),f(x["sigpmra"]),f(x["pmdec"]),f(x["sigpmdec"])
        x["pm_masyr"]=round(1000*math.hypot(a,d),1); x["pm_chi2"]=round((a/sa)**2+(d/sd)**2,2) if sa>0 and sd>0 else ""
        cw.append(x)
    try:
        r=tap("irsa",f"SELECT unwise_objid,ra,dec,flux_1,dflux_1,flux_2,dflux_2,fracflux_1,fracflux_2,flags_unwise_1,flags_unwise_2 FROM unwise_2019 WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},{6/3600}))=1",timeout=60)
        st="OK" if r else "NO_SOURCE"
    except LookupFailed as e: r=[]; st="LOOKUP_FAILED"; print(name,"unwise",str(e)[:150])
    if not r: uw.append({"target":name,"status":st})
    for x in r:
        x["target"]=name; x["status"]="OK"; x["d"]=round(sep_arcsec(ra,de,f(x["ra"]),f(x["dec"])),2)
        f1,f2=f(x["flux_1"]),f(x["flux_2"])
        x["w1_vega"]=round(22.5-2.5*math.log10(f1),3) if f1>0 else ""; x["w2_vega"]=round(22.5-2.5*math.log10(f2),3) if f2>0 else ""
        if f1>0 and f2>0:
            x["w1w2"]=round(x["w1_vega"]-x["w2_vega"],3); x["w1w2_err"]=round(1.0857*math.hypot(f(x["dflux_1"])/f1,f(x["dflux_2"])/f2),3)
        uw.append(x)
    time.sleep(0.3)
wcsv(OUT+"/catwise.csv",cw,["target","status","d","source_name","ra","dec","w1mpro","w1sigmpro","w2mpro","w2sigmpro","w1w2","w1w2_err","w1snr","w2snr","nb","na","pmra","pmdec","sigpmra","sigpmdec","pm_masyr","pm_chi2","rchi2_pm","cc_flags","ab_flags"])
wcsv(OUT+"/unwise.csv",uw,["target","status","d","unwise_objid","ra","dec","flux_1","dflux_1","flux_2","dflux_2","w1_vega","w2_vega","w1w2","w1w2_err","fracflux_1","fracflux_2","flags_unwise_1","flags_unwise_2"])
for x in cw: print("CW",x["target"][:25].ljust(25),x["status"],x.get("d",""),x.get("w1mpro",""),x.get("w2mpro",""),"W1-W2=",x.get("w1w2",""),"+-",x.get("w1w2_err",""),"nb",x.get("nb",""),"pm",x.get("pm_masyr",""),"chi2",x.get("pm_chi2",""))
for x in uw: print("UW",x["target"][:25].ljust(25),x["status"],x.get("d",""),x.get("w1_vega",""),x.get("w2_vega",""),"W1-W2=",x.get("w1w2",""),"+-",x.get("w1w2_err",""),"frac",x.get("fracflux_1","")[:5],x.get("fracflux_2","")[:5])
# Euclid PHZ classification
comp=list(csv.DictReader(open(OUT+"/components.csv"))); ph=[]
ids=",".join(c["object_id"] for c in comp)
try:
    r=tap("irsa",f"SELECT object_id,phz_star_prob,phz_gal_prob,phz_qso_prob FROM euclid_dr1_phz_classification_wide WHERE object_id IN ({ids})",timeout=100)
    d={x["object_id"]:x for x in r}
    for c in comp:
        x=d.get(c["object_id"],{}); ph.append({"uid":c["uid"],"comp":"AB"[int(c["comp"])-1],"object_id":c["object_id"],"phz_star_prob":x.get("phz_star_prob","NO_ROW"),"phz_gal_prob":x.get("phz_gal_prob",""),"phz_qso_prob":x.get("phz_qso_prob","")})
    wcsv(OUT+"/euclid_phz.csv",ph)
    for x in ph: print("PHZ",x)
except LookupFailed as e: print("PHZ LOOKUP_FAILED",str(e)[:200])
