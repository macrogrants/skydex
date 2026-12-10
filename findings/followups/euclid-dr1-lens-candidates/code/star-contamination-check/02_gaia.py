"""Step 2: Gaia DR3 + DR4 cone (5") around each pair position and around validation objects.
Writes out/gaia_dr3.csv, out/gaia_dr4.csv. A failed lookup is recorded as LOOKUP_FAILED, not as zero rows."""
from common import *
C3="source_id,ra,dec,ref_epoch,phot_g_mean_mag,bp_rp,parallax,parallax_error,pmra,pmra_error,pmdec,pmdec_error,pmra_pmdec_corr,ruwe,astrometric_excess_noise,astrometric_excess_noise_sig,astrometric_params_solved,ipd_frac_multi_peak,ipd_gof_harmonic_amplitude,duplicated_source,visibility_periods_used"
VAL=json.load(open(HERE+"/validation_targets.json"))
tg=[(p["uid"],f(p["ra"]),f(p["dec"])) for p in pairs()]+[(v["name"],v["ra"],v["dec"]) for v in VAL]
def cols(svc_table):
    return {x["column_name"] for x in tap("gaia",f"SELECT column_name FROM tap_schema.columns WHERE table_name='{svc_table}'")}
for rel,tab in [("dr3","gaiadr3.gaia_source"),("dr4","gaiadr4.gaia_source")]:
    have=cols(tab); use=[c for c in C3.split(",") if c in have]; miss=[c for c in C3.split(",") if c not in have]
    print(rel,"missing cols:",miss)
    out=[]
    for name,ra,de in tg:
        try:
            r=tap("gaia",f"SELECT {','.join(use)} FROM {tab} WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},{5/3600}))")
            status="OK"
        except LookupFailed as e:
            r=[]; status="LOOKUP_FAILED"; print(name,rel,e)
        if not r: out.append({"target":name,"status":status if status!="OK" else "NO_SOURCE"})
        for x in r:
            x["target"]=name; x["status"]="OK"; x["d_cat"]=round(sep_arcsec(ra,de,f(x["ra"]),f(x["dec"])),3)
            plx,pe=f(x.get("parallax")),f(x.get("parallax_error"))
            x["plx_sig"]=round(plx/pe,2) if pe==pe and pe>0 else ""
            a,ae,d,dd,rho=[f(x.get(k)) for k in ["pmra","pmra_error","pmdec","pmdec_error","pmra_pmdec_corr"]]
            if ae==ae and ae>0:
                # chi2 with covariance (2 dof); pm_sig = equivalent 1-D sigma via sqrt(chi2) is NOT used; we report chi2 and p-value based sigma
                det=1-rho*rho
                chi2=((a/ae)**2+(d/dd)**2-2*rho*(a/ae)*(d/dd))/det
                x["pm_chi2"]=round(chi2,2); x["pm_p"]=math.exp(-chi2/2)
                x["pm_tot"]=round(math.hypot(a,d),3)
            out.append(x)
        time.sleep(0.4)
    wcsv(OUT+f"/gaia_{rel}.csv",out,["target","status","d_cat"]+use+["plx_sig","pm_tot","pm_chi2","pm_p"])
    for x in out:
        print(rel,x["target"],x["status"],x.get("d_cat",""),x.get("source_id",""),"G=",x.get("phot_g_mean_mag","")[:6],"plx_sig=",x.get("plx_sig",""),"pm=",x.get("pm_tot",""),"chi2=",x.get("pm_chi2",""),"ruwe=",x.get("ruwe","")[:5],"aen_sig=",x.get("astrometric_excess_noise_sig","")[:6],"solved=",x.get("astrometric_params_solved",""))
