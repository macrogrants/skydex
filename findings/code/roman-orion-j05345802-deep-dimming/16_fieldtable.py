"""Field table: per field the Roman filters, exposures, dates, area, 5-sigma depth, bright limits and the archival
surveys compared.  usage: 16_fieldtable.py <field> [<field> ...]  -> work/irvar/field_table.csv (appends/replaces rows), prints"""
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pandas as pd
from matplotlib.path import Path
rows = []
for field in sys.argv[1:]:
    ix = pd.read_csv(os.path.join(W, "l4", field + "_index.csv"))
    P = [np.array(s.replace("POLYGON ICRS", "").split(), float).reshape(-1, 2) for s in ix["wcsinfo.s_region"]]
    allp = np.vstack(P); dec0 = allp[:, 1].mean(); cd = np.cos(np.radians(dec0))
    cal = {os.path.basename(f).split("_")[1]: json.load(open(f)) for f in sorted(glob.glob(os.path.join(W, "calib", field + "_*_calib.json")))}
    mp = os.path.join(W, "master", field + "_master.parquet")
    for filt, g in ix.groupby("instrument.optical_element"):
        f = filt.lower(); idx = g.index.values
        # area: rasterise the union of detector footprints on a 0.004 deg grid, per sky-separated group
        cen = np.array([P[i].mean(0) for i in idx]); area = 0.0
        key = np.round(cen[:, 0] / 3.0).astype(int) * 1000 + np.round(cen[:, 1] / 3.0).astype(int)
        for k in np.unique(key):
            ii = idx[key == k]; pp = np.vstack([P[i] for i in ii]); st = 0.004
            gx, gy = np.meshgrid(np.arange(pp[:, 0].min(), pp[:, 0].max(), st / cd), np.arange(pp[:, 1].min(), pp[:, 1].max(), st))
            pts = np.c_[gx.ravel(), gy.ravel()]; cov = np.zeros(len(pts), bool)
            for i in ii: cov |= Path(P[i]).contains_points(pts)
            area += cov.sum() * st * st
        depth = np.nan; nsrc = 0
        if os.path.exists(mp):
            M = pd.read_parquet(mp, columns=["f_" + f, "e_" + f, "nexp_" + f])
            ok = (M["nexp_" + f].values >= 2) & (M["f_" + f].values > 0) & (M["e_" + f].values > 0); nsrc = int(ok.sum())
            snr = M["f_" + f].values[ok] / M["e_" + f].values[ok]; m = ab(M["f_" + f].values[ok].astype(float))
            s = (snr > 4) & (snr < 6); depth = float(np.median(m[s])) if s.sum() > 50 else np.nan
        bl = "; ".join("%s %s<%.1f" % (sv, b, c["bands"][b]["m_bright"]) for sv, c in cal.items() for b in c["bands"] if c["bands"][b].get("one", {}).get("f") == f and "m_bright" in c["bands"][b])
        rows.append(dict(field=field, program=FIELDS[field]["prog"], filter=filt, n_det_exposures=len(g), n_exposures=g["exposure.start_time"].nunique(),
                         exptime_s=round(float(g["exposure.effective_exposure_time"].median()), 1), first=g["exposure.start_time"].min()[:16], last=g["exposure.start_time"].max()[:16],
                         area_deg2=round(area, 3), depth5sig_AB=round(depth, 2), n_sources_2exp=nsrc, bright_limit_Vega_in_archival_band=bl,
                         archival_surveys=", ".join(cal.keys())))
T = pd.DataFrame(rows); out = os.path.join(W, "field_table.csv")
if os.path.exists(out):
    old = pd.read_csv(out); T = pd.concat([old[~old.field.isin(T.field.unique())], T], ignore_index=True)
T.to_csv(out, index=False); pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 60); print(T.to_string(index=False))
