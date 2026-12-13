import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Step-zero ONLY (Roman/footprint alone, NO Gaia NSS counts, NO matching):
# footprint_grid union stats + Roman tile colour locus by F213 bin.
# Roman sample read-only: work/muse_gaiadr4bulgepm/tables/roman_tiles_sample.parquet (bulge2 tiles, sibling product).
import numpy as np, pandas as pd, json
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4bulgenss"); RES=os.path.join(W,"results"); os.makedirs(RES,exist_ok=True)
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
z=np.load(os.path.join(ROOT,"work/bulge2/footprint_grid.npz"))
ra=z["ra"]; dec=z["dec"]
layers=[k for k in z.files if k not in ("ra","dec")]
union=np.zeros((len(dec),len(ra)),dtype=bool)
per={}
for k in layers:
    a=z[k]>0; per[k]=int(a.sum()); union|=a
dra=float(np.median(np.diff(ra))); ddec=float(np.median(np.diff(dec)))
cell_area=dra*ddec  # deg2 per cell centre grid
p("grid ra %d dec %d dra=%.6f ddec=%.6f cell_area_deg2=%.3e"%(len(ra),len(dec),dra,ddec,cell_area))
p("union cells=%d / %d frac=%.4f area_deg2=%.3f"%(int(union.sum()),union.size,float(union.mean()),float(union.sum()*cell_area)))
p("per-layer cells=%s"%per)
# union bbox in cell coords
ii,jj=np.where(union)
p("union ra range %.4f..%.4f dec range %.4f..%.4f"%(ra[jj.min()],ra[jj.max()],dec[ii.min()],dec[ii.max()]))
summary=dict(grid_ra_n=int(len(ra)),grid_dec_n=int(len(dec)),dra=dra,ddec=ddec,cell_area_deg2=cell_area,
 union_cells=int(union.sum()),grid_cells=int(union.size),union_frac=float(union.mean()),
 union_area_deg2=float(union.sum()*cell_area),per_layer=per,
 union_ra_min=float(ra[jj.min()]),union_ra_max=float(ra[jj.max()]),
 union_dec_min=float(dec[ii.min()]),union_dec_max=float(dec[ii.max()]))
# Roman locus (read sibling parquet, columns subset)
PARQ=os.path.join(ROOT,"work/muse_gaiadr4bulgepm/tables/roman_tiles_sample.parquet")
cols=["ra","dec","ref_F213","ref_F184","ref_F062","ref_F146","ref_F087","nn_d","crowd05"]
rom=pd.read_parquet(PARQ,columns=cols)
p("roman rows=%d ra %.4f..%.4f dec %.4f..%.4f"%(len(rom),rom.ra.min(),rom.ra.max(),rom.dec.min(),rom.dec.max()))
for c in ["ref_F213","ref_F184","ref_F062","ref_F146","ref_F087"]:
    v=rom[c].values; p("%s finite=%d frac=%.3f p01=%.2f p05=%.2f median=%.2f p95=%.2f p99=%.2f"%(
        c,int(np.isfinite(v).sum()),float(np.isfinite(v).mean()),
        float(np.nanpercentile(v,1)),float(np.nanpercentile(v,5)),float(np.nanmedian(v)),
        float(np.nanpercentile(v,95)),float(np.nanpercentile(v,99))))
p("nn_d median=%.3f p05=%.3f frac<0.4=%.4f crowd05 median=%.1f"%(
    float(np.nanmedian(rom.nn_d.values)),float(np.nanpercentile(rom.nn_d.values,5)),
    float((rom.nn_d.values<0.4).mean()),float(np.nanmedian(rom.crowd05.values))))
# colour locus by 1-mag F213 bin (finite colours only)
rom["c062_213"]=rom.ref_F062.values-rom.ref_F213.values
rom["c184_213"]=rom.ref_F184.values-rom.ref_F213.values
rom["c146_213"]=rom.ref_F146.values-rom.ref_F213.values
rom["c087_213"]=rom.ref_F087.values-rom.ref_F213.values
rows=[]
for lo in range(12,26):
    m=(rom.ref_F213.values>=lo)&(rom.ref_F213.values<lo+1)
    if m.sum()<200: continue
    r=dict(lo=lo,n=int(m.sum()))
    for cc in ["c062_213","c184_213","c146_213","c087_213"]:
        v=rom[cc].values[m]; v=v[np.isfinite(v)]
        if len(v)>=100:
            r[cc+"_n"]=int(len(v)); r[cc+"_med"]=float(np.median(v))
            r[cc+"_q05"]=float(np.percentile(v,5)); r[cc+"_q95"]=float(np.percentile(v,95))
        else:
            r[cc+"_n"]=int(len(v))
    rows.append(r)
locus=pd.DataFrame(rows)
locus.to_csv(os.path.join(RES,"colour_locus_by_magbin.csv"),index=False)
p(locus.to_string())
summary["roman_rows"]=int(len(rom))
summary["roman_ra_min"]=float(rom.ra.min()); summary["roman_ra_max"]=float(rom.ra.max())
summary["roman_dec_min"]=float(rom.dec.min()); summary["roman_dec_max"]=float(rom.dec.max())
for c in ["ref_F213","ref_F184","ref_F062"]:
    v=rom[c].values; summary[c+"_finite_frac"]=float(np.isfinite(v).mean())
    summary[c+"_p01"]=float(np.nanpercentile(v,1)); summary[c+"_median"]=float(np.nanmedian(v))
summary["nn_d_frac_lt0p4"]=float((rom.nn_d.values<0.4).mean())
summary["nn_d_median"]=float(np.nanmedian(rom.nn_d.values))
json.dump(summary,open(os.path.join(RES,"stepzero_summary.json"),"w"),indent=1)
open(os.path.join(W,"00_stepzero.log.txt"),"w").write("\n".join(L)+"\n")
print("DONE00")
