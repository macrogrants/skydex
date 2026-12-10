"""Download the Gaia DR4 epoch photometry of the three stars and write gaia_dr4_epoch.csv.

Usage:  uv run --with duckdb --with pandas --with numpy --with requests python fetch_gaia_dr4.py [out.csv]
Dependencies: duckdb (reads the remote parquet files with its httpfs extension, installed on first use),
pandas, numpy, requests. Network access to cdn.gea.esac.esa.int and gea.esac.esa.int is needed.
Takes about a minute.

Step 1. The public Gaia file server holds DR4 epoch photometry as parquet files, one folder per HEALPix
region. The server's manifest (_MD5SUM.txt) lists every file. For each source the level-12 HEALPix index
(source_id >> 35) picks the region, and each candidate file is queried for that source_id until it is found.
Step 2. Field of view (1 = preceding, 2 = following) of every transit. The Gaia archive table
gaiadr4.commanded_scan_law (attitude every 10 s) is queried in a +-0.03 d window around each transit time; the
crossing of the star's position through each field of view is interpolated, and the crossing whose barycentric
time is nearest to the transit's g_obs_time is taken (it must lie within 300 s and across-scan offset <= 0.42 deg;
otherwise fov is left empty). The commanded attitude differs from the real one by up to about 30 arcsec.

Columns: time_tcb_d = g_obs_time, days since 2010-01-01 TCB (barycentric); decimal_year = 2010 + time_tcb_d / 365.25.
Other columns are copied unchanged from the archive file.
"""
import re
import sys
import time
import numpy as np
import pandas as pd
import requests
import duckdb

BASE = "https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry"
MANIFEST = BASE + "/_MD5SUM.txt"
TAP = "https://gea.esac.esa.int/tap-server/tap"
STARS = {  # source_id: (name, ra, dec) in degrees
    4841120770494891520: ("MCT 0413-4029", 63.915916, -40.375669),
    4417843183603168640: ("PG 1526+014", 232.164330, 1.216744),
    4685207753933299968: ("WD J001303.61-751841.87", 3.266086, -75.311406),
}
OUT_COLS = ["source_id", "transit_id", "time_tcb_d", "decimal_year", "g_mag", "g_flux", "g_flux_error",
            "bp_mag", "rp_mag", "g_n_obs", "transit_acq_flags", "transit_proc_flags", "phot_ccd_proc_flags",
            "xp_ccd_info_flags", "fov"]


def hpx12(source_id):
    """Region folder name (face letter + 12 base-4 digits) of a source_id, as in the file names."""
    h = int(source_id) >> 35
    face, rem = h >> 24, h & ((1 << 24) - 1)
    digits = []
    for _ in range(12):
        digits.append(str(rem & 3))
        rem >>= 2
    return f"{face:X}" + "".join(reversed(digits))


def fetch_epoch_photometry():
    text = requests.get(MANIFEST, timeout=300).text
    files = [ln.split()[1].lstrip("./") for ln in text.splitlines() if ln.strip().endswith(".parquet")]
    con = duckdb.connect()
    con.execute("INSTALL httpfs; LOAD httpfs; SET http_timeout=120000;")
    frames = []
    for sid, (name, _, _) in STARS.items():
        h = hpx12(sid)
        cand = [f for f in files if h.startswith(re.search(r"region=([0-9A-B]+)/", f).group(1))]
        for f in cand:
            df = con.execute(f"SELECT * FROM read_parquet('{BASE}/{f}') WHERE source_id={sid}").df()
            if len(df):
                print(name, sid, len(df), "transits in", f, flush=True)
                frames.append(df)
                break
        else:
            raise RuntimeError(f"source {sid} not found")
    return pd.concat(frames, ignore_index=True)


# ---- field of view from the commanded scan law ------------------------------------------------------
def unit(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    return np.array([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])


def scan_frame(ra, dec, psi):
    """FoV centre u, along-scan direction a, spin axis z = u x a (rows = samples)."""
    ra, dec, psi = (np.radians(np.asarray(x, float)) for x in (ra, dec, psi))
    u = np.column_stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
    north = np.column_stack([-np.sin(dec) * np.cos(ra), -np.sin(dec) * np.sin(ra), np.cos(dec)])
    east = np.column_stack([-np.sin(ra), np.cos(ra), np.zeros_like(ra)])
    a = np.cos(psi)[:, None] * north + np.sin(psi)[:, None] * east
    return u, a, np.cross(u, a)


def tap_csv(query):
    r = requests.post(TAP + "/async", allow_redirects=False, timeout=60,
                      data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "PHASE": "RUN",
                            "QUERY": query, "MAXREC": "2000000"})
    job = r.headers["Location"]
    while True:
        phase = requests.get(job + "/phase", timeout=60).text.strip()
        if phase == "COMPLETED":
            break
        if phase in ("ERROR", "ABORTED"):
            raise RuntimeError("TAP job failed: " + requests.get(job + "/error", timeout=60).text[-300:])
        time.sleep(3)
    import io
    return pd.read_csv(io.StringIO(requests.get(job + "/results/result", timeout=600).text))


def fov_of_transits(times, ra, dec, half_window=0.03, tol_s=300.0):
    """FoV (1/2) for each transit time (barycentric days since 2010-01-01), NaN if not matched."""
    cond = " OR ".join(f"(jd_time>={t - half_window:.5f} AND jd_time<={t + half_window:.5f})" for t in times)
    q = ("SELECT jd_time,bjd_fov1,bjd_fov2,ra_fov1,dec_fov1,scan_angle_fov1,ra_fov2,dec_fov2,scan_angle_fov2 "
         f"FROM gaiadr4.commanded_scan_law WHERE {cond}")
    c = tap_csv(q).drop_duplicates("jd_time").sort_values("jd_time").reset_index(drop=True)
    s = unit(ra, dec)
    cross = []  # (fov, barycentric time of crossing, zeta deg)
    for f in (1, 2):
        u, a, z = scan_frame(c[f"ra_fov{f}"], c[f"dec_fov{f}"], c[f"scan_angle_fov{f}"])
        eta = np.arctan2(a @ s, u @ s)
        zs = z @ s
        bjd = c[f"bjd_fov{f}"].to_numpy()
        ok = (np.abs(np.diff(c.jd_time.to_numpy()) - 10 / 86400) < 1e-3) & (eta[:-1] > 0) & (eta[1:] <= 0) \
            & (eta[:-1] - eta[1:] < 0.01)
        for k in np.flatnonzero(ok):
            w = eta[k] / (eta[k] - eta[k + 1])
            zeta = np.degrees(np.arcsin(np.clip(zs[k] + w * (zs[k + 1] - zs[k]), -1, 1)))
            if abs(zeta) <= 0.42:
                cross.append((f, bjd[k] + w * (bjd[k + 1] - bjd[k]), zeta))
    cross = pd.DataFrame(cross, columns=["fov", "t", "zeta"])
    out, dts = [], []
    for t in times:
        d = (cross.t - t).abs() * 86400 if len(cross) else pd.Series(dtype=float)
        if len(d) and d.min() <= tol_s:
            j = d.idxmin()
            out.append(int(cross.fov[j]))
            dts.append(float((cross.t[j] - t) * 86400))
        else:
            out.append(np.nan)
    print(f"  fov matched {np.sum(np.isfinite(out))}/{len(out)}; time offset median {np.median(dts):.1f} s, "
          f"scatter {1.4826 * np.median(np.abs(np.array(dts) - np.median(dts))):.1f} s", flush=True)
    return out


def main(out_path="gaia_dr4_epoch.csv"):
    raw = fetch_epoch_photometry()
    raw["time_tcb_d"] = raw["g_obs_time"].astype(float)
    raw["decimal_year"] = 2010.0 + raw["time_tcb_d"] / 365.25
    raw["fov"] = np.nan
    for sid, (name, ra, dec) in STARS.items():
        m = raw.source_id == sid
        print("field of view:", name, flush=True)
        raw.loc[m, "fov"] = fov_of_transits(raw.loc[m, "time_tcb_d"].to_numpy(), ra, dec)
    raw["fov"] = raw["fov"].astype("Int64")
    for c in ("phot_ccd_proc_flags", "xp_ccd_info_flags"):
        raw[c] = raw[c].map(lambda v: " ".join(str(int(x)) for x in v))
    raw["source_id"] = raw["source_id"].astype("int64")
    order = {sid: i for i, sid in enumerate(STARS)}
    raw = raw.assign(_o=raw.source_id.map(order)).sort_values(["_o", "time_tcb_d"])
    raw[OUT_COLS].to_csv(out_path, index=False)
    print("wrote", out_path, len(raw), "rows")


if __name__ == "__main__":
    main(*sys.argv[1:2])
