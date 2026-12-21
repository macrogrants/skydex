"""Run python check.py from any directory with Python 3.10 or later.

Recompute radial RMS, D101 generalized chi-square and satellite separations
from the attached tables. The orbit integrations are separate.
"""
import csv
import math
from pathlib import Path

def read(name):
    with (Path(__file__).parent/name).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))

def angle(r):
    a,b,c,d=[math.radians(float(r[k])) for k in
             ('observed_ra_deg','observed_dec_deg','predicted_ra_deg','predicted_dec_deg')]
    s=math.sin((b-d)/2)**2+math.cos(b)*math.cos(d)*math.sin((a-c)/2)**2
    return math.degrees(2*math.asin(math.sqrt(s)))*3600

def chi2(rows):
    idx={(r["row_id"],q):2*i+j for i,r in enumerate(rows) for j,q in enumerate("EN")}
    v=[float(r[k]) for r in rows for k in ("oc_east_as","oc_north_as")]
    n=len(v)
    m=[[0.0]*n for _ in range(n)]
    for r in read("d101_covariance.csv"):
        i=idx[r["row1"],r["axis1"]]
        j=idx[r["row2"],r["axis2"]]
        m[i][j]=m[j][i]=float(r["covariance_arcsec2"])
    # Eliminate the covariance matrix in place. Whiten the residuals in the same order.
    out=0.
    for i in range(n):
        assert m[i][i]>0
        out+=v[i]*v[i]/m[i][i]
        for j in range(i+1,n):
            f=m[j][i]/m[i][i]
            v[j]-=f*v[i]
            for k in range(i+1,n):
                m[j][k]-=f*m[i][k]
    return out

obs=read("astrometry.csv")
screen=read("satellites.csv")
cat=read("catalog.csv")
assert len(cat)==4 and len(obs)==44 and len(screen)==1160
for item in cat:
    name=item["tracklet"]
    rows=[r for r in obs if r["tracklet"]==name and r["fit"]=="1"]
    assert len(rows)==10 and sum(float(r["mjd_utc"])<60000 for r in rows)==6
    radii=[math.hypot(float(r["oc_east_as"]),float(r["oc_north_as"]))for r in rows]
    rms=math.sqrt(sum(v*v for v in radii)/len(rows))
    assert abs(rms-float(item["rms_as"]))<1.e-7
    dist=[]
    for r in rows:
        test=[t for t in screen if t["candidate"]==name and abs(float(r["mjd_utc"])-float(t["mjd_utc"]))<2e-8]
        assert len(test)==len(set(t["naif_id"] for t in test))==29
        for t in test:
            assert abs(float(t["observed_ra_deg"])-float(r["ra_deg"]))<1.e-7
            assert abs(float(t["observed_dec_deg"])-float(r["dec_deg"]))<1.e-7
            value=angle(t)
            assert abs(value-float(t["separation_arcsec"]))<0.0001
            dist.append(value)
    print(name,"radial RMS %.6f arcsec, nearest moon %.3f arcsec"%(rms,min(dist)))
    if name=="u24108b":
        s=chi2(rows)
        assert abs(s-6.92188237)<1.e-6
        print("D101 chi-square %.6f (14 dof)"%s)
    else:
        for r in [x for x in obs if x["tracklet"]==name and x["fit"]=="0"]:
            print("  withheld",r["station"],r["mjd_utc"],"%.3f arcsec"%math.hypot(float(r["oc_east_as"]),float(r["oc_north_as"])))
variants=read("comparison.csv")
print("D101 smaller linkage penalty in %d/%d variants"%(sum(float(r["D101_added_chi2"])<float(r["D31_added_chi2"]) for r in variants),len(variants)))
