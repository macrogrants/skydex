import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import json
import numpy as np, pandas as pd
RES="work/muse_bcglens/results"
RA0,DEC0=52.7352,-52.4706
cen=json.load(open(f"{RES}/centres.json")); nucleus=cen["nucleus"]; centres=cen["centres"]
l4=pd.read_csv(f"{RES}/l4_rows_within150as.csv")
print("l4 cols have psf_flux:", "psf_flux" in l4, "ra_psf:", "ra_psf" in l4)
def mag(fl): return 31.4-2.5*np.log10(fl) if fl and np.isfinite(fl) and fl>0 else np.nan
rows=[]
for c in centres:
    for filt,g in l4.groupby("_filter"):
        ra=g["ra_psf"].values if "ra_psf" in g else g["ra"].values
        dec=g["dec_psf"].values if "dec_psf" in g else g["dec"].values
        d=np.hypot((ra-c["ra"])*np.cos(np.radians(DEC0)),dec-c["dec"])*3600
        j=int(np.argmin(d))
        if d[j]>3: continue
        r=g.iloc[j]
        rows.append(dict(centre=c["name"],filter=filt,sep_as=float(d[j]),
            ra_psf=float(ra[j]),dec_psf=float(dec[j]),ra_centroid=float(r.get("ra_centroid",np.nan)),
            dec_centroid=float(r.get("dec_centroid",np.nan)),
            psf_flux=float(r["psf_flux"]),psf_mag=mag(float(r["psf_flux"])),
            kron_flux=float(r.get("kron_flux",np.nan)),kron_mag=mag(float(r.get("kron_flux",np.nan))),
            aper16_flux=float(r.get("aper16_flux",np.nan)),aper16_mag=mag(float(r.get("aper16_flux",np.nan))),
            semimajor=float(r.get("semimajor",np.nan)),semiminor=float(r.get("semiminor",np.nan)),
            fwhm=float(r.get("fwhm",np.nan)),sharpness=float(r.get("sharpness",np.nan)),
            is_extended=r.get("is_extended"),image_flags=r.get("image_flags"),psf_flags=r.get("psf_flags"),
            label=r.get("label")))
det=pd.DataFrame(rows)
det.to_csv(f"{RES}/l4_centre_matches.csv",index=False)
pd.set_option("display.width",250)
print(det.to_string(),flush=True)
# BCG nucleus colours from psf_mag pivoted
b=det[det.centre=="BCG"]
if len(b):
    piv=b.pivot_table(index="centre",columns="filter",values="psf_mag")
    print("BCG psf mags:\n",piv.to_string(),flush=True)
    for a,bb in [("f062","f158"),("f106","f158"),("f146","f158"),("f213","f158"),("f158","f146")]:
        if a in piv and bb in piv:
            print(f"BCG {a}-{bb} = {float(piv[a].iloc[0]-piv[bb].iloc[0]):.3f}",flush=True)
# sources within 30as of strand centroid (sample2) for companion test
s2=pd.read_csv(f"{RES}/sample2_within150as.csv")
s2["sep_centroid"]=np.hypot((s2.ra-RA0)*np.cos(np.radians(DEC0)),s2.dec-DEC0)*3600
s2["E"]=(s2.ra-RA0)*np.cos(np.radians(DEC0))*3600; s2["N"]=(s2.dec-DEC0)*3600
near=s2[s2.sep_centroid<60].sort_values("m158")
near.to_csv(f"{RES}/sample2_within60as.csv",index=False)
print("brightest sample2 within 60as of strand centroid:\n",near.head(25)[["ra","dec","m158","C1","sep_centroid","E","N"]].to_string(),flush=True)
# field colour medians
fld=s2[(s2.sep_centroid>60)&(s2.sep_centroid<150)&(s2.sn158>20)]
print("FIELD (60-150as of strand centroid, sn158>20) median C1=%.3f n=%d"%(fld.C1.median(),len(fld)),flush=True)
fld2=s2[(s2.sep_centroid>60)&(s2.sep_centroid<150)&(s2.sn158>20)&(s2.m158.between(18,21))]
print("FIELD bright (m158 18-21) median C1=%.3f n=%d"%(fld2.C1.median(),len(fld2)),flush=True)
print("DONE")
