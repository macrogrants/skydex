#!/usr/bin/env python3
# Sampled _wcs.asdf s_region diagnostic (RULES sec.4): parse + spherical polygon area for 1 detexp/program.
# Reports sampled single-detector footprint ONLY. No unique-sky-area claim (overlaps need spherical union).
import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import asdf, re, math, csv, subprocess
def sph_area_deg2(pts):
    def v(p):
        ra,dec=map(math.radians,p); return (math.cos(dec)*math.cos(ra), math.cos(dec)*math.sin(ra), math.sin(dec))
    def ang(x,y): return math.acos(max(-1,min(1,sum(a*b for a,b in zip(x,y)))))
    def tri(a,b,c):
        A,B,C=v(a),v(b),v(c); sa,sb,sc=ang(B,C),ang(A,C),ang(A,B); s=(sa+sb+sc)/2
        t=math.tan(s/2)*math.tan((s-sa)/2)*math.tan((s-sb)/2)*math.tan((s-sc)/2)
        return 4*math.atan(math.sqrt(max(t,0)))
    return sum(tri(pts[0],pts[i],pts[i+1]) for i in range(1,len(pts)-1))*(180/math.pi)**2
keys={"1018":"roman/public/1018/L2/r0101801003001001001_0001_wfi01_f146_wcs.asdf",
      "1049":"roman/public/1049/L2/r0104901001001001001_0001_wfi01_f062_wcs.asdf",
      "1062":"roman/public/1062/L2/r0106201001001001001_0001_wfi01_f062_wcs.asdf"}
rows=[]
for P,K in keys.items():
    fn=f"work/muse_coverage/sample_{P}_wfi01_wcs.asdf"
    if not os.path.exists(fn):
        subprocess.run(["curl","-sS","-o",fn,"https://stpubdata.s3.amazonaws.com/"+K],check=True)
    with asdf.open(fn) as af:
        meta=af.tree["roman"]["meta"]; sr=str(meta.get("wcsinfo",{}).get("s_region",""))
        exp=meta.get("exposure",{})
        nums=[float(x) for x in re.findall(r"-?\d+\.\d+(?:[eE][-+]?\d+)?",sr)]
        pts=list(zip(nums[0::2],nums[1::2]))
        rows.append(dict(program=P,key=K,s_region_head=sr[:120],n_vertices=len(pts),
            area_deg2_single_detector=sph_area_deg2(pts) if len(pts)>=3 else "",
            start_time=str(exp.get("start_time","")), exposure_type=str(exp.get("type",""))))
    os.remove(fn)
with open("work/muse_coverage/wcs_sample.csv","w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
for r in rows: print(r)
