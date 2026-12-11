"""VVV VIRAC2 Ks time series (ESO TAP, safcat.VVVX_VIRAC_V2_LC, 2010-2019) of the final candidates that have a VIRAC2
counterpart: saves <id>_virac_lc.csv and summary statistics (number of epochs, robust scatter, the largest brightening of
a 30-day median above the overall median, i.e. evidence for earlier outbursts or long-period variation).
Usage: 18_virac_lc.py s3_table.csv final.csv out_summary.csv"""
import os, sys, io, time, numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
H = {"User-Agent": "astro-catalog-client/1.0"}; OUT = os.path.join(WORK, os.environ.get("CAND_OUT_DIR", "cand")); os.makedirs(OUT, exist_ok=True)


def lc(sid):
    q = f"SELECT mjdobs, filter, mag, emag, seeing, chi, phot_flag, ambiguous_match FROM safcat.VVVX_VIRAC_V2_LC WHERE sourceid = {int(sid)}"
    for k in range(3):
        try:
            r = requests.post("https://archive.eso.org/tap_cat/sync", data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=H, timeout=180)
            if r.status_code == 200 and r.text.startswith("mjdobs"):
                return pd.read_csv(io.StringIO(r.text))
        except Exception:
            pass
        time.sleep(5)
    return None


if __name__ == "__main__":
    T = pd.read_csv(sys.argv[1], low_memory=False); F = pd.read_csv(sys.argv[2]); rows = []
    T = T[T.id.isin(F.id) & (T.virac == "match")]
    for t in T.itertuples():
        r = dict(id=t.id, sourceid=int(t.sourceid)); L = lc(t.sourceid)
        if L is None:
            r["status"] = "FAILED"; rows.append(r); continue
        L.to_csv(os.path.join(OUT, f"{t.id}_virac_lc.csv"), index=False)
        K = L[L["filter"].astype(str).str.strip().str.lower().isin(["ks", "k"]) & np.isfinite(L.mag)].sort_values("mjdobs")
        r.update(status="ok", n_ks=len(K))
        if len(K) >= 10:
            med = K.mag.median(); r.update(ks_median=med, ks_robust_sd=1.4826 * np.median(np.abs(K.mag - med)), mjd_first=K.mjdobs.min(), mjd_last=K.mjdobs.max(), median_emag=K.emag.median())
            b = (K.mjdobs // 30).astype(int); g = K.groupby(b).mag.agg(["median", "size"]); g = g[g["size"] >= 3]
            if len(g):
                r.update(n_30d_bins=len(g), brightest_30d_bin_minus_median=float(g["median"].min() - med), faintest_30d_bin_minus_median=float(g["median"].max() - med),
                         sd_of_30d_bins=float(g["median"].std()) if len(g) > 2 else np.nan)
            # linear trend (mag per year)
            p = np.polyfit((K.mjdobs - K.mjdobs.mean()) / 365.25, K.mag, 1); r["trend_mag_per_yr"] = float(p[0])
        rows.append(r); print(r, flush=True)
    pd.DataFrame(rows).to_csv(sys.argv[3], index=False)
