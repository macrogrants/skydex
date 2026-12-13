import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, numpy as np, pandas as pd
OUT = "work/muse_gaiadr4bulgepm/tables/roman_tiles_sample.parquet"
parts = []; tot = 0; miss = {}
files = sorted(glob.glob("work/bulge2/tiles/*.npz"))
print(f"tiles={len(files)}", flush=True)
for p in files:
    tile = os.path.basename(p)[:-4]
    # skip _units.csv companions etc: only *_*.npz tile ids like 0_19
    z = np.load(p)
    n = int(z["n"])
    d = pd.DataFrame({"ra": z["ra"].astype(np.float64), "dec": z["dec"].astype(np.float64),
                      "tile": tile})
    for k in ["ref_F213","ref_F184","ref_F062","ref_F146","ref_F087","nn_d","crowd05"]:
        if k in z.files:
            d[k] = z[k].astype(np.float32)
        else:
            d[k] = np.full(n, np.nan, dtype=np.float32); miss[k] = miss.get(k, 0) + 1
    parts.append(d); tot += n
    if len(parts) % 200 == 0: print(f"  {len(parts)} tiles, {tot} rows", flush=True)
R = pd.concat(parts, ignore_index=True); del parts
print(f"TOTAL roman tile rows={len(R)} missing-key tiles={miss}", flush=True)
print(R[["ra","dec","ref_F213","nn_d"]].describe().round(3).to_string(), flush=True)
R.to_parquet(OUT, index=False)
import json
json.dump({"n_rows": int(len(R)), "n_tiles": len(files), "missing_key_tiles": miss,
           "ra_min": float(R.ra.min()), "ra_max": float(R.ra.max()),
           "dec_min": float(R.dec.min()), "dec_max": float(R.dec.max()),
           "n_refF213_finite": int(np.isfinite(R.ref_F213).sum())},
          open("work/muse_gaiadr4bulgepm/tables/roman_sample_summary.json", "w"), indent=1)
print("saved", OUT, flush=True)
