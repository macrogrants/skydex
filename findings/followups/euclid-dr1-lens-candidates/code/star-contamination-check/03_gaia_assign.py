"""Step 3: assign Gaia DR3/DR4 sources to pair components, apply the >=3 sigma tests, and run controls.
Tests: parallax/error >= 3 ; proper motion chi2 (2 dof, with pmra-pmdec correlation) >= 11.83 (p < 0.0027, i.e. 3 sigma).
Reliability: RUWE < 1.4 and no second pair component within 1.5" (close pairs corrupt Gaia astrometry).
Controls: (a) known lensed quasars from validation_targets.json (should NOT be flagged);
          (b) faint field Gaia sources (20 < G < 21.3) within 6' of each pair (mostly stars; measures how often a real
              faint star reaches 3 sigma, i.e. the sensitivity of the test)."""
from common import *
CHI3=11.83
comp=list(csv.DictReader(open(OUT+"/components.csv")))
res=[]
for rel in ("dr3","dr4"):
    g=[x for x in csv.DictReader(open(OUT+f"/gaia_{rel}.csv")) if x["status"]=="OK"]
    for x in g:
        t=x["target"]; x["rel"]=rel
        cs=[c for c in comp if c["uid"]==t]
        if cs:
            d=[(sep_arcsec(f(x["ra"]),f(x["dec"]),f(c["ra"]),f(c["dec"])),c) for c in cs]; d.sort(key=lambda z:z[0])
            x["comp"]=("AB"[int(d[0][1]["comp"])-1] if d[0][0]<0.5 else "neighbour"); x["d_comp"]=round(d[0][0],3)
            x["pair_sep"]=d[0][1]["sep_mer"]
        else: x["comp"]="validation"; x["d_comp"]=""; x["pair_sep"]=""
        plx=f(x["plx_sig"]); chi=f(x["pm_chi2"]); ru=f(x["ruwe"])
        x["plx3"]= (plx>=3) if plx==plx else ""
        x["pm3"]= (chi>=CHI3) if chi==chi else ""
        # two-sided Gaussian-equivalent sigma of the 2-dof chi2 tail probability p = exp(-chi2/2)
        if chi==chi:
            pp=math.exp(-chi/2)
            x["pm_sigma_equiv"]=round(-__import__("statistics").NormalDist().inv_cdf(pp/2),2) if 1e-300<pp<1 else (">37" if pp<=1e-300 else 0.0)
        else: x["pm_sigma_equiv"]=""
        x["astrometry_reliable"]= "" if ru!=ru else (ru<1.4 and not (x["pair_sep"]!="" and f(x["pair_sep"])<1.5 and x["comp"]!="neighbour"))
        res.append(x)
cols=["target","rel","comp","d_comp","pair_sep","source_id","phot_g_mean_mag","parallax","parallax_error","plx_sig","pmra","pmra_error","pmdec","pmdec_error","pm_tot","pm_chi2","pm_sigma_equiv","ruwe","astrometric_excess_noise","astrometric_excess_noise_sig","ipd_frac_multi_peak","ipd_gof_harmonic_amplitude","visibility_periods_used","astrometric_params_solved","plx3","pm3","astrometry_reliable"]
wcsv(OUT+"/gaia_components.csv",res,cols)
for x in res:
    print(x["target"][:26].ljust(26),x["rel"],str(x["comp"]).ljust(10),"d=",x["d_comp"],"G=%.2f"%f(x["phot_g_mean_mag"]),"plx/err=",x["plx_sig"],"pm=",x["pm_tot"],"chi2=",x["pm_chi2"],"sig~",x["pm_sigma_equiv"],"ruwe=%.2f"%f(x["ruwe"]),"aen=%.2f"%f(x["astrometric_excess_noise"]),"mp=",x.get("ipd_frac_multi_peak"),"vis=",x.get("visibility_periods_used"),"| plx3",x["plx3"],"pm3",x["pm3"],"reliable",x["astrometry_reliable"])
# control (b)
if "--control" in sys.argv:
    tot=n3=0; rows=[]
    for p in pairs():
        ra,de=f(p["ra"]),f(p["dec"])
        try:
            r=tap("gaia",f"SELECT source_id,phot_g_mean_mag,parallax,parallax_error,pmra,pmra_error,pmdec,pmdec_error,pmra_pmdec_corr,ruwe FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},0.1)) AND phot_g_mean_mag BETWEEN 20.0 AND 21.3 AND pmra IS NOT NULL AND ruwe<1.4")
        except LookupFailed as e: print("control LOOKUP_FAILED",p["uid"],e); continue
        k=0
        for x in r:
            a,ae,d,dd,rho=[f(x[q]) for q in ["pmra","pmra_error","pmdec","pmdec_error","pmra_pmdec_corr"]]
            chi=((a/ae)**2+(d/dd)**2-2*rho*(a/ae)*(d/dd))/(1-rho*rho); ps=f(x["parallax"])/f(x["parallax_error"])
            hit=chi>=CHI3 or ps>=3; k+=hit
            rows.append({"field":p["uid"],"source_id":x["source_id"],"G":x["phot_g_mean_mag"],"pm_chi2":round(chi,2),"plx_sig":round(ps,2),"flag3":hit})
        tot+=len(r); n3+=k; print("control field",p["uid"],"n=",len(r),"flagged>=3sig:",k)
        time.sleep(0.4)
    wcsv(OUT+"/gaia_field_control.csv",rows)
    print(f"FIELD CONTROL: {n3}/{tot} = {n3/max(tot,1):.2f} of 20<G<21.3, RUWE<1.4 Gaia DR4 sources within 6' are flagged at >=3 sigma")
