import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, pyarrow.parquet as pq, json, math
BOXES={"1049":(149.0,151.5,1.2,3.2),"1062":(56.5,61.0,-50.8,-48.0),"1084":(259.5,266.5,71.5,74.5)}
AREA={"1049":0.7938,"1062":0.7301,"1084":2.0688}
rows=[]
for prog,(ra1,ra2,dec1,dec2) in BOXES.items():
    area_box=math.radians(ra2-ra1)*(math.sin(math.radians(dec2))-math.sin(math.radians(dec1)))*(180/math.pi)**2
    # spherical rectangle area in deg2: dRA(rad)*(sin dec2-sin dec1) steradians -> deg2
    area_box=(math.radians(ra2-ra1)*(math.sin(math.radians(dec2))-math.sin(math.radians(dec1))))*(180/math.pi)**2
    gpath=f"work/muse_gaiaorphans/gaia/gaia_{prog}.csv"
    hdr=open(gpath).readline().strip().split(",")
    ng=sum(1 for _ in open(gpath))-1
    rpath=f"work/muse_faintcounts/cat/sources_dedup_{prog}.parquet"
    pf=pq.ParquetFile(rpath)
    rows.append(dict(prog=prog,box_ra1=ra1,box_ra2=ra2,box_dec1=dec1,box_dec2=dec2,
        box_area_deg2=round(area_box,4),roman_f158_area_deg2=AREA[prog],
        coverage_roman_over_box=round(AREA[prog]/area_box,4),
        gaia_box_rows=ng,gaia_cols=";".join(hdr),
        roman_dedup_rows=int(pf.metadata.num_rows),
        roman_cols=";".join([c for c in pf.schema_arrow.names if c in ("ra","dec","m158","sn158","pf158","r50158","fwhm158","kron062","kron062_e","kron106","kron106_e")]),
        gaia_path=gpath,roman_path=rpath))
    print(rows[-1],flush=True)
pd.DataFrame(rows).to_csv("work/muse_fgstars/results/audit_fields.csv",index=False)
print("AUDIT DONE")
