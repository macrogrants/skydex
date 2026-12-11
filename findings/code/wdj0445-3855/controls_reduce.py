"""Control stars: how much does the G brightness of every other white dwarf of the sample change over the same window?

Usage:  uv run --with duckdb --with pandas --with numpy --with pyarrow python controls_reduce.py EPOCH_PARQUET_GLOB SAMPLE_FILE [OUT_DIR]
  EPOCH_PARQUET_GLOB  Gaia DR4 epoch-photometry parquet files of the sample stars (public file server, see fetch_gaia_dr4.py for
                      where they come from), for example 'epoch_A/part-*.parquet'; the glob must be quoted.
  SAMPLE_FILE         parquet or CSV with columns source_id, phot_g_mean_mag, bp_rp (Gaia DR4) of the sample. The sample used here
                      is every star with Pwd > 0.75 and G < 17.5 in the Gentile Fusillo et al. (2021) Gaia white-dwarf catalogue,
                      matched to its Gaia DR4 source_id through the Gaia DR3 -> DR4 neighbourhood table (12,668 stars).
Writes OUT_DIR/controls.csv (the target and the stars matched to it) and OUT_DIR/controls_sample_summary.csv.
Dependencies: duckdb, pandas, numpy, pyarrow. Only local files are read.

Window shift of a star: the median G magnitude of its visits after 2017.55 minus the median G magnitude of its visits before 2017.55
(at least 5 visits on each side); error = 1.2533 x sqrt(sd_in^2 / n_in + sd_out^2 / n_out). Visits are groups of usable transits at most
1 day apart (visit_metrics.py quality mask; visit magnitude = median of the transit magnitudes, visit year = median of the transit years).
The window start 2017.55 is the onset seen in the target and was fixed before the controls were looked at; it is applied unchanged to every
control. Matched controls: G within 0.5 mag and BP-RP within 0.15 of the target, the target itself excluded.
"""
import glob
import sys
import os

import duckdb
import numpy as np
import pandas as pd

from visit_metrics import g_quality

TARGET = 4818044770206932864
WINDOW_START = 2017.55
COLS = ("source_id, g_obs_time, g_mag, g_flux, g_flux_over_error, g_n_obs, transit_proc_flags, phot_ccd_proc_flags, "
        "xp_ccd_info_flags")


def visit_table(files):
    con = duckdb.connect()
    parts = []
    for f in files:
        raw = con.execute(f"SELECT {COLS} FROM read_parquet('{f}')").df()
        ok = g_quality(raw)
        d = pd.DataFrame({"source_id": np.asarray(raw.source_id.tolist(), dtype=np.int64)[ok], "t": raw.g_obs_time.to_numpy(float)[ok],
                          "g": raw.g_mag.to_numpy(float)[ok]})
        parts.append(d)
        print(os.path.basename(f), len(raw), "transits", flush=True)
    df = pd.concat(parts).sort_values(["source_id", "t"]).reset_index(drop=True)
    df["yr"] = 2010 + df.t / 365.25
    df["v"] = (df.groupby("source_id").t.diff().fillna(99) > 1.0).groupby(df.source_id).cumsum()
    return df.groupby(["source_id", "v"]).agg(yr=("yr", "median"), g=("g", "median")).reset_index()


def window_shift(V, lo):
    V = V.assign(inside=V.yr > lo)
    gi, go = V[V.inside].groupby("source_id").g, V[~V.inside].groupby("source_id").g
    r = pd.DataFrame({"mi": gi.median(), "ni": gi.size(), "si": gi.std(), "mo": go.median(), "no": go.size(), "so": go.std()}).dropna(subset=["mi", "mo"])
    r = r[(r.ni >= 5) & (r.no >= 5)].copy()
    r["shift"] = r.mi - r.mo
    r["err"] = 1.2533 * np.sqrt(r.si ** 2 / r.ni + r.so ** 2 / r.no)
    return r


def main(epoch_glob, sample_file, out_dir="."):
    files = sorted(glob.glob(epoch_glob))
    s = pd.read_parquet(sample_file) if sample_file.endswith(".parquet") else pd.read_csv(sample_file)
    s = s.set_index("source_id")[["phot_g_mean_mag", "bp_rp"]].rename(columns={"phot_g_mean_mag": "G"})
    r = window_shift(visit_table(files), WINDOW_START).join(s)
    me = r.loc[TARGET]
    o = r.drop(TARGET)
    matched = o[((o.G - me.G).abs() < 0.5) & ((o.bp_rp - me.bp_rp).abs() < 0.15)]
    keep = pd.concat([r.loc[[TARGET]].assign(is_target=1), matched.assign(is_target=0)])
    keep = keep.reset_index().rename(columns={"index": "source_id", "ni": "n_visits_after", "no": "n_visits_before",
                                              "mi": "median_G_after", "mo": "median_G_before", "shift": "window_shift", "err": "window_shift_err"})
    keep = keep[["source_id", "is_target", "G", "bp_rp", "n_visits_before", "n_visits_after", "median_G_before", "median_G_after",
                 "window_shift", "window_shift_err"]].round({"G": 3, "bp_rp": 3, "median_G_before": 5, "median_G_after": 5, "window_shift": 5,
                                                             "window_shift_err": 5})
    keep.to_csv(os.path.join(out_dir, "controls.csv"), index=False)
    summ = pd.DataFrame([dict(window_start_year=WINDOW_START, n_stars_with_shift=len(r), n_other_stars=len(o),
                              other_median_shift=round(float(o["shift"].median()), 4),
                              other_robust_sd=round(float(1.4826 * np.median(np.abs(o["shift"] - o["shift"].median()))), 4),
                              n_matched=len(matched), matched_max_shift=round(float(matched["shift"].max()), 5),
                              n_matched_at_least_target=int((matched["shift"] >= me["shift"]).sum()))])
    summ.to_csv(os.path.join(out_dir, "controls_sample_summary.csv"), index=False)
    print(summ.T)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(*sys.argv[1:4])
