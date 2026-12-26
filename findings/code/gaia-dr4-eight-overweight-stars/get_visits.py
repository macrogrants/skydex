"""get_visits.py FOLDER: how visits.csv was made. FOLDER holds one parquet file per star (SOURCE_ID.parquet), cut out of ESA's public files
https://cdn.gea.esac.esa.int/Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample/ (Gaia DR4 positions on every visit).
One line per visit: mean of the detectors that Gaia's own solution used; visits flagged "blended" are left out.
Positions of both stars of a pair are given from the same zero point, the catalogue place of the heavy star."""
import sys, csv, numpy as np, pandas as pd
YEAR = 365.25 * 86400e9
pairs = list(csv.DictReader(open('pairs.csv'))); out = []
def load(i): return pd.read_parquet(f'{sys.argv[1]}/{i}.parquet').sort_values('transit_id')
for p in pairs:
    H, O = load(p['heavy']), load(p['partner']); ra0, de0 = H.ra0.iloc[0], H.dec0.iloc[0]
    for who, d in (('heavy', H), ('partner', O)):
        dx, dy = (d.ra0.iloc[0] - ra0) * np.cos(np.radians(de0)) * 3.6e6, (d.dec0.iloc[0] - de0) * 3.6e6
        for r in d.itertuples():
            w, e = np.asarray(r.centroid_pos_al, float), np.asarray(r.centroid_pos_error_al, float)
            ok = np.asarray(r.used_by_agis_al, bool) & np.isfinite(w) & np.isfinite(e) & (e > 0); ok[0] = False      # number 0 is the sky mapper
            if r.blended or ok.sum() < 3 or not np.isfinite(r.parallax_factor_al): continue
            t, th = np.asarray(r.obs_time_tcb, float) / YEAR - 7.5, np.radians(np.asarray(r.scan_pos_angle, float))
            c = np.median(w[ok]); mad = 1.4826 * np.median(abs(w[ok] - c)); ok &= abs(w - c) < max(5 * mad, 5 * np.median(e[ok]))
            W = 1 / e[ok] ** 2; m = (w[ok] * W).sum() / W.sum(); s = max(W.sum() ** -.5, w[ok].std(ddof=1) / ok.sum() ** .5 if ok.sum() > 2 else 0)
            a = np.arctan2(np.sin(th[ok]).mean(), np.cos(th[ok]).mean())
            out.append((p['name'], who, round(t[ok].mean(), 6), round(np.degrees(a) % 360, 4), round(r.parallax_factor_al, 5), round(m + dx * np.sin(a) + dy * np.cos(a), 4), round(s, 4)))
with open('visits.csv', 'w', newline='') as f: w = csv.writer(f); w.writerow('name,star,years_from_2017.5,scan_angle_deg,parallax_factor,position_mas,error_mas'.split(',')); w.writerows(out)
print(len(out), 'visits')
