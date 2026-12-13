import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
import pyarrow.parquet as pq
ROOT="the project root"; OUT=ROOT+"/work/muse_astromdistort"
os.makedirs(OUT,exist_ok=True)
FIELDS={
 "1049":dict(name="cosmos", det="work/pm/cosmos/roman_det.parquet", exp="work/pm/cosmos/exposures.csv", gaia="work/pm/ext/gaia_cosmos.csv", master="work/pm/cosmos/roman_master.parquet", pm="work/pm/cosmos/pm_all.parquet"),
 "1062":dict(name="edfs1062", det="work/pm/edfs1062/roman_det.parquet", exp="work/pm/edfs1062/exposures.csv", gaia="work/pm/ext/gaia_edfs1062.csv", master="work/pm/edfs1062/roman_master.parquet", pm="work/pm/edfs1062/pm_all.parquet"),
}
rows=[]; notes=[]
for prog,cfg in FIELDS.items():
    r={"program":prog,"name":cfg["name"]}
    for key in ("det","exp","gaia","master","pm"):
        p=ROOT+"/"+cfg[key]; ok=os.path.exists(p); r[key+"_exists"]=ok; r[key+"_path"]=cfg[key]
        if not ok: r[key+"_rows"]=""; continue
        if p.endswith(".parquet"): r[key+"_rows"]=pq.ParquetFile(p).metadata.num_rows
        else: r[key+"_rows"]=sum(1 for _ in open(p))-1
    r["in_scope"]=bool(all(r[k+"_exists"] for k in ("det","exp","gaia")))
    rows.append(r)
    if not r["in_scope"]: continue
    # exposures counts (counts only)
    ex=pd.read_csv(ROOT+"/"+cfg["exp"])
    notes.append(f"{prog} exposures: rows={len(ex)} ie_range={ex.ie.min()}-{ex.ie.max()} filt={ex.filt.value_counts().to_dict()} mjd_range={ex.mjd.min():.2f}-{ex.mjd.max():.2f}")
    # gaia counts after frozen cuts (no residuals)
    g=pd.read_csv(ROOT+"/"+cfg["gaia"])
    notes.append(f"{prog} gaia rows={len(g)} cols_sample={list(g.columns)[:12]}")
    gm=g[np.isfinite(g.ra)&np.isfinite(g.dec)&np.isfinite(g.pmra)&np.isfinite(g.pmdec)&np.isfinite(g.pmra_error)&np.isfinite(g.pmdec_error)&g.astrometric_params_solved.isin([31,95])&g.phot_g_mean_mag.between(16.0,20.0)]
    notes.append(f"{prog} gaia frozen_sample_G16-20_5_6param={len(gm)} Gmin={gm.phot_g_mean_mag.min():.2f} Gmax={gm.phot_g_mean_mag.max():.2f}")
    # roman_det schema/counts via column projection (counts only, no residual stats)
    cols=["ie","det","filt","x_psf","y_psf","mag","sn","sharpness","is_extended","nn_distance","edge","psf_flags","image_flags"]
    d=pd.read_parquet(ROOT+"/"+cfg["det"],columns=cols)
    notes.append(f"{prog} roman_det rows={len(d)} det_values={sorted(d.det.unique().tolist())} n_ie={d.ie.nunique()} filt={d.filt.value_counts().to_dict()}")
    notes.append(f"{prog} x_psf_range={float(np.nanmin(d.x_psf)):.1f}-{float(np.nanmax(d.x_psf)):.1f} y_psf_range={float(np.nanmin(d.y_psf)):.1f}-{float(np.nanmax(d.y_psf)):.1f}")
    cut=(~d.is_extended)&(d.sn>=30)&(d.mag>=17.0)&(d.psf_flags<=1)&(d.edge>=50)&(d.nn_distance>2.5)
    sharp_ok=d.sharpness.isna()|d.sharpness.between(0.3,1.7)
    notes.append(f"{prog} roman_det pass_frozen_cuts={int((cut&sharp_ok).sum())} of {len(d)}; sharpness_NaN={int(d.sharpness.isna().sum())}; OTHER_BAD_PIXEL(bit30)_frac_pass={float(((d.image_flags.values[cut&sharp_ok]>>30)&1).mean()) if (cut&sharp_ok).any() else np.nan:.4f}")
    notes.append(f"{prog} cells(ie,det) total={(d.groupby(['ie','det']).ngroups)} pass={(d[cut&sharp_ok].groupby(['ie','det']).ngroups)}")
    # per-detector pass counts (counts only)
    vc=d[cut&sharp_ok].groupby("det").size()
    notes.append(f"{prog} pass_rows_per_det={vc.to_dict()}")
    del d
df=pd.DataFrame(rows); df.to_csv(OUT+"/audit_fields.csv",index=False)
open(OUT+"/audit.txt","w").write("\n".join(notes)+"\nFINAL SCOPE: "+",".join(df.loc[df.in_scope,"program"].astype(str))+"\n")
print(df.to_string(index=False)); print("\n".join(notes))
print("FINAL SCOPE:",",".join(df.loc[df.in_scope,"program"].astype(str)))
