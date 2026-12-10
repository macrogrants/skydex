"""Step 1: recover the two component positions of each pair from the Euclid DR1 MER catalogue (IRSA TAP).
The parent's catalog.csv gives one position + separation; components are needed for per-component matching."""
from common import *
rows=[]
COLS="object_id,ra,dec,flux_vis_psf,flux_h_templfit,flux_y_templfit,point_like_prob,mumax_minus_mag,gaia_id,gaia_match_quality,spurious_flag,det_quality_flag,tileid"
for p in pairs():
    ra,de=f(p["ra"]),f(p["dec"]); got=None
    # the deep_survey table timed out (>45 s per cone) on 2026-12-10 UT; all 22 pairs resolve in wide_survey
    for tab in ["euclid_dr1_mer_catalogue_wide_survey"]:
        try:
            t0=time.time(); r=tap("irsa",f"SELECT {COLS} FROM {tab} WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},{6/3600}))=1",timeout=45,tries=2)
        except LookupFailed as e:
            print(p["uid"],tab,"LOOKUP FAILED",str(e)[:200],flush=True); continue
        for x in r:
            x["uid"]=p["uid"]; x["table"]=tab; x["d_cat"]=round(sep_arcsec(ra,de,f(x["ra"]),f(x["dec"])),3)
            x["vis_psf_mag"]=round(23.9-2.5*math.log10(f(x["flux_vis_psf"])),2) if f(x["flux_vis_psf"])>0 else ""
        rows+=r
        print(p["uid"],tab.split("_")[-2],"sep_cat",p["sep"],"vis",p["vis1"],p["vis2"],"| n=",len(r))
        for x in sorted(r,key=lambda x:x["d_cat"]): print("    ",x["object_id"],x["ra"],x["dec"],"d=",x["d_cat"],"VISpsf=",x["vis_psf_mag"],"plp=",x["point_like_prob"],"gaia=",x["gaia_id"])
    time.sleep(0.5)
wcsv(OUT+"/euclid_mer_neighbours.csv",rows,["uid","table"]+COLS.split(",")+["d_cat","vis_psf_mag"])
