"""Pick the two Euclid MER sources that form each pair: the two-source combination within 4" of the
catalogue position whose separation best matches the parent's `sep` and whose midpoint is closest to it."""
from common import *
import itertools
nb=list(csv.DictReader(open(OUT+"/euclid_mer_neighbours.csv")))
out=[]
for p in pairs():
    ra,de,sep=f(p["ra"]),f(p["dec"]),f(p["sep"])
    c=[x for x in nb if x["uid"]==p["uid"] and f(x["d_cat"])<4.0]
    best=None
    for a,b in itertools.combinations(c,2):
        s=sep_arcsec(f(a["ra"]),f(a["dec"]),f(b["ra"]),f(b["dec"]))
        mra,mde=(f(a["ra"])+f(b["ra"]))/2,(f(a["dec"])+f(b["dec"]))/2
        cost=abs(s-sep)+sep_arcsec(ra,de,mra,mde)
        if best is None or cost<best[0]: best=(cost,s,a,b)
    if best is None or best[0]>0.3:
        print(p["uid"],"NO CLEAN PAIR in MER; best cost",best and round(best[0],2),"n within 4\":",len(c))
    cost,s,a,b=best
    a,b=sorted([a,b],key=lambda x:-f(x["flux_vis_psf"]) if f(x["flux_vis_psf"])==f(x["flux_vis_psf"]) else 0)
    for lab,x in (("1",a),("2",b)):
        out.append({"uid":p["uid"],"comp":lab,"object_id":x["object_id"],"ra":x["ra"],"dec":x["dec"],"vis_psf_mag":x["vis_psf_mag"],
                    "point_like_prob":x["point_like_prob"],"mumax_minus_mag":x["mumax_minus_mag"],"euclid_gaia_id":x["gaia_id"],
                    "sep_mer":round(s,3),"sep_parent":sep,"match_cost":round(cost,3)})
    print(p["uid"],"sep parent",sep,"MER",round(s,3),"cost",round(cost,3),"| VIS",a["vis_psf_mag"],b["vis_psf_mag"],"(parent",p["vis1"],p["vis2"],") plp",a["point_like_prob"][:6],b["point_like_prob"][:6],"gaia_id",a["gaia_id"] or "-",b["gaia_id"] or "-")
wcsv(OUT+"/components.csv",out)
