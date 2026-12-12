"""Per-exposure geometry model from clean star measurements (a,b,t_ref,k,sig,logK).
For each exposure (detector frame), take the median of the clean star measurements.
Usage: build_fieldmodel() -> spec/fieldmodel.json"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, json, numpy as np, pandas as pd
W = "spec/"
def clean(G):
    return G[(~G.wedge) & (G.scat < 0.7) & (G.wrms < 0.25) & (G.in_strip) & np.isfinite(G.a) & np.isfinite(G.b) & np.isfinite(G.t_ref) & np.isfinite(G.k) & np.isfinite(G.sig) & np.isfinite(G.K)]
def build():
    files = [f for f in glob.glob(W + "geom/*.csv") if sum(1 for _ in open(f)) > 1]
    G = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    G = clean(G)
    G["exposure_id"] = G.exposure.str.split("_wfi").str[0]
    G["det"] = G.exposure.str.extract(r"_wfi(\d\d)_")[0].astype(int)
    out = {}
    for (det, exposure_id), g in G.groupby(["det", "exposure_id"]):
        if len(g) < 3: continue
        med = g[["a", "b", "t_ref", "k", "sig", "K"]].median()
        logK = float(np.log(max(med["K"], 1e-9)))
        out["%s_%02d" % (exposure_id, det)] = dict(
            a=float(med["a"]), b=float(med["b"]), t_ref=float(med["t_ref"]), k=float(med["k"]),
            sig=float(med["sig"]), logK=logK, nstars=int(len(g)), clean=True,
            med_y0=float(g.y0.median()), med_x0=float(g.x0.median()))
    json.dump(out, open(W + "fieldmodel.json", "w"), indent=1)
    print("field model:", len(out), "frames")
    # summary
    rows = []
    for (det, exposure_id), g in G.groupby(["det", "exposure_id"]):
        m = out.get("%s_%02d" % (exposure_id, det))
        if m is None: continue
        rows.append(dict(exposure=exposure_id, detector=det, n_stars=m["nstars"], a=round(m["a"],1), b=round(m["b"],4),
                         t_ref=round(m["t_ref"],1), k=round(m["k"],3), sig=round(m["sig"],2), logK=round(m["logK"],3)))
    pd.DataFrame(rows).to_csv(W + "fieldmodel_summary.csv", index=False)
if __name__ == "__main__":
    build()
