"""Gaia DR4's own spurious-signal table: how unusual is the target's scan-direction astrometric signal?

Gaia DR4 publishes, per source, the amplitude and significance of a position bias that depends on the scan
direction (3rd and 5th harmonics of the scan angle). An unresolved or half-resolved neighbour produces such a
bias. The target's values are compared with the comparison white dwarfs that lie in the same bulk-store region
file (SpuriousSignal, region 32123), and with all sources of similar brightness in that file.

Usage: python gaia_spurious_compare.py <SpuriousSignal parquet> <GaiaSource parquet dir> <gaia_controls.csv> <out.json>
"""
import csv, glob, json, os, sys
import numpy as np
import pyarrow.parquet as pq

SID = 2080412755816404224
COLS = ["source_id", "astro_n_obs", "astro_scanangle_ampl35", "astro_scanangle_sig35", "astro_scanangle_red_chi2", "astro_scanangle_f2"]


def main():
    sp, gdir, cc, outp = sys.argv[1:5]
    t = pq.read_table(sp, columns=COLS)
    d = {c: t[c].to_numpy(zero_copy_only=False) for c in COLS}
    g = pq.read_table(sorted(glob.glob(os.path.join(gdir, "GaiaSource_32123_*.parquet")))[0], columns=["source_id", "phot_g_mean_mag", "ruwe"])
    gm = dict(zip(g["source_id"].to_pylist(), zip(g["phot_g_mean_mag"].to_pylist(), g["ruwe"].to_pylist())))
    i = int(np.where(d["source_id"] == SID)[0][0])
    tgt = {c: float(d[c][i]) for c in COLS[1:]}
    ctrl_ids = {int(r["source_id"]) for r in csv.DictReader(open(cc))}
    is_ctrl = np.array([int(s) in ctrl_ids for s in d["source_id"]])
    mag = np.array([gm.get(int(s), (np.nan, np.nan))[0] or np.nan for s in d["source_id"]], float)
    ruwe = np.array([gm.get(int(s), (np.nan, np.nan))[1] or np.nan for s in d["source_id"]], float)
    sim = (np.abs(mag - 19.79) < 0.3) & (ruwe < 1.25) & (d["source_id"] != SID)
    out = {"target": tgt}
    for name, m in (("comparison_white_dwarfs_in_region", is_ctrl), ("all_sources_G_19.5_to_20.1_ruwe_below_1.25", sim)):
        s = d["astro_scanangle_sig35"][m].astype(float); s = s[np.isfinite(s)]
        a = d["astro_scanangle_ampl35"][m].astype(float); a = a[np.isfinite(a)]
        out[name] = {"n": int(len(s)), "fraction_with_significance_at_least_target": float((s >= tgt["astro_scanangle_sig35"]).mean()),
                     "median_significance": float(np.median(s)), "fraction_with_amplitude_at_least_target": float((a >= tgt["astro_scanangle_ampl35"]).mean()),
                     "median_amplitude_mas": float(np.median(a))}
    json.dump(out, open(outp, "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
