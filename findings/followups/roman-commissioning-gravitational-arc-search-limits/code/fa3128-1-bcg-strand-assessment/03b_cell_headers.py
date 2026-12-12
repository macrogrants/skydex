import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, re
import numpy as np, pandas as pd
sys.path.insert(0,"code/muse_bcglens")
import l3io
BCG=(52.737216,-52.470283)  # SIMBAD BCG row (02_checks)
def parse_wcsinfo(y):
    i=y.find("\n    wcsinfo:"); seg=y[i:i+4000]
    def f(name):
        m=re.search(rf"\b{name}: ([-+0-9.eE]+)",seg); return float(m.group(1))
    m=re.search(r"rotation_matrix:\s*-\s*\[([^\]]*)\]\s*-\s*\[([^\]]*)\]",seg)
    pc=np.array([[float(v) for v in m.group(1).split(",")],[float(v) for v in m.group(2).split(",")]])
    return f("ra_ref"),f("dec_ref"),f("x_ref"),f("y_ref"),f("pixel_scale_ref"),pc
def world2pix(ra,dec,W):
    ra0,dec0,xr,yr,ps,pc=W; d0=np.radians(dec0); cd=np.radians(ps)
    r=np.radians(np.atleast_1d(ra).astype(float)); d=np.radians(np.atleast_1d(dec).astype(float))
    dra=(r-np.radians(ra0)+np.pi)%(2*np.pi)-np.pi
    den=np.sin(d)*np.sin(d0)+np.cos(d)*np.cos(d0)*np.cos(dra)
    xi=np.cos(d)*np.sin(dra)/den; eta=(np.sin(d)*np.cos(d0)-np.cos(d)*np.sin(d0)*np.cos(dra))/den
    u=np.linalg.inv(pc)@np.vstack([xi/cd,eta/cd])
    return u[0]+xr,u[1]+yr
# test points: BCG and +-40as compass ring
pts={"BCG":BCG}
for nm,(e,n) in dict(E=(40,0),W=(-40,0),N=(0,40),S=(0,-40),NE=(28,28),SW=(-28,-28),NW=(-28,28),SE=(28,-28)).items():
    pts[nm]=(BCG[0]+e/(3600*np.cos(np.radians(BCG[1]))),BCG[1]+n/3600)
cells=pd.read_csv("work/muse_jellyfish/results/cells_1061.csv",dtype=str)
rows=[]
for cell in ["054m53x62y39","054m53x62y40","054m53x62y41","054m53x63y39","054m53x63y40","054m53x63y41","054m53x64y39","054m53x64y40","054m53x61y39","054m53x61y40","054m53x62y38","054m53x63y38"]:
    sub=cells[(cells.cell==cell)&(cells.key.str.contains("_f158_"))]
    if not len(sub): print(cell,"no f158 key in cells csv"); continue
    key=str(sub.key.iloc[0])
    try:
        ytxt,offs,fb,size=l3io.header(key); W=parse_wcsinfo(ytxt)
    except Exception as ex:
        print(cell,"header FAIL",ex); continue
    inside=[]
    for nm,(ra,dec) in pts.items():
        x,y=world2pix([ra],[dec],W); x,y=float(x[0]),float(y[0])
        if 0<=x<5000 and 0<=y<5000: inside.append(nm)
    rows.append(dict(cell=cell,key=key,inside=",".join(inside),n=len(inside)))
    print(cell,"inside:",inside,flush=True)
pd.DataFrame(rows).to_csv("work/muse_bcglens/results/neighbour_cells.csv",index=False)
print("DONE")
