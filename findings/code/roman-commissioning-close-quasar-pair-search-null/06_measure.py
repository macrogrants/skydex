"""Run the companion search (psfphot.analyse) on harvested cutouts. Offline, re-runnable.
usage: 06_measure.py <cutdir> <outprefix> <worker k> <of n> [--sys 0.04] [--sysfile json] [--kind S|P] [--max N] [--list file] [--ctrlfrac N]
The output prefix must be <dir>/<name>[.<part>] for cutouts in work/qsopair/cut_<name> (07_select.py rebuilds the cutout ids from it).
Writes <outprefix>_<k>.parquet (one row per cutout) and <outprefix>_<k>_wide.parquet (one row per wide detection)."""
import os, sys, glob, time, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qlib import *
from psfphot import *
import pandas as pd
warnings.simplefilter("ignore")
os.chdir(ROOT)
cutdir, outp, wk, wn = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
SYS = float(sys.argv[sys.argv.index("--sys") + 1]) if "--sys" in sys.argv else 0.04
KIND = sys.argv[sys.argv.index("--kind") + 1] if "--kind" in sys.argv else None
MAXN = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else None
SYSF = None
import zlib
CTRLFRAC = int(sys.argv[sys.argv.index("--ctrlfrac") + 1]) if "--ctrlfrac" in sys.argv else 1
if "--sysfile" in sys.argv:
    import json
    SYSF = json.load(open(sys.argv[sys.argv.index("--sysfile") + 1]))
_psf = {}


def psf_grid(name):
    if name not in _psf:
        z = np.load(WORK + "/crds/" + name.replace(".asdf", ".npz"))
        _psf[name] = (z["grid"], z["px"], z["py"])
    return _psf[name]


def measure_one(d, e, bad, m, sys_=SYS):
    g, px, py = psf_grid(m["psf"])
    psf = PSF(g, px, py, m["xdet"], m["ydet"])
    if SYSF is not None:
        sys_ = SYSF.get(m["filt"], SYSF.get("default", SYS))
    return analyse(psf, d.astype(float), e.astype(float), bad.astype(bool), 48.0, 48.0, rid=2.0, sys=sys_), psf


def flatten(o, m, idx):
    row = dict(cid=idx, ok=o["ok"], why=o.get("why", ""))
    for k in ("bkg", "sky_sd", "escale", "x", "y", "f", "sn", "nbad_core", "peakpix", "chi2_1", "n_1", "resfrac",
              "c_x1", "c_y1", "c_f1", "c_x2", "c_y2", "c_f2", "c_chi2", "c_n", "c_chi2_1", "c_sep", "c_chi2_ext", "c_ext_sa", "c_ext_sb"):
        row[k] = o.get(k, np.nan)
    wide = []
    if o["ok"]:
        J = np.array([[m["j00"], m["j01"]], [m["j10"], m["j11"]]])
        if np.isfinite(row["c_x2"]):
            dE, dN = J @ np.array([row["c_x2"] - row["c_x1"], row["c_y2"] - row["c_y1"]])
            row.update(c_dE=dE, c_dN=dN, c_q=row["c_f2"] / row["c_f1"])
        for w in o.get("wide", []):
            dE, dN = J @ np.array([w["x"] - o["x"], w["y"] - o["y"]])
            wide.append(dict(cid=idx, dE=dE, dN=dN, sep_px=w["sep"], q=w["f"] / o["f"], f=w["f"], sn=w["sn"], chi2=w["chi2"], n=w["n"], chi2_broad=w["chi2_broad"], nbad=w["nbad"]))
    return row, wide


if __name__ == "__main__":
    shards = sorted(glob.glob(cutdir + "/cut_*.npz"))
    if "--list" in sys.argv:                      # explicit shard list (base names), for measuring while the harvest still runs
        want = set(open(sys.argv[sys.argv.index("--list") + 1]).read().split())
        shards = [s for s in shards if os.path.basename(s)[:-4] in want]
    shards = [s for i, s in enumerate(shards) if i % wn == wk]
    rows, wides = [], []; t0 = time.time(); n = 0
    for s in shards:
        M = pd.read_parquet(s.replace(".npz", ".parquet"))
        z = np.load(s)
        D, Er, B = z["data"], z["err"], z["bad"]
        base = os.path.basename(s)[:-4]
        for i in range(len(M)):
            m = M.iloc[i]
            if KIND and m["kind"] != KIND:
                continue
            if CTRLFRAC > 1 and m["kind"] != "P" and zlib.crc32(str(m["oid"]).encode()) % CTRLFRAC:
                continue                      # deterministic subsample of the control objects (same objects in every exposure)
            idx = "%s:%d" % (base, i)
            try:
                o, _ = measure_one(D[i], Er[i], B[i], m)
            except Exception as ex:
                o = dict(ok=False, why="exc:" + repr(ex)[:80])
            r, w = flatten(o, m, idx)
            for k in ("kind", "oid", "role", "field", "prog", "exp", "det", "filt", "start", "exptime", "ra", "dec", "rid", "xdet", "ydet", "sn_cat", "G", "njy_per_dn", "frac_in"):
                r[k] = m[k]
            rows.append(r); wides += w; n += 1
            if MAXN and n >= MAXN:
                break
        if MAXN and n >= MAXN:
            break
        print("  %s  %d cutouts  %.0f s" % (base, n, time.time() - t0), flush=True)
    pd.DataFrame(rows).to_parquet("%s_%d.parquet" % (outp, wk))
    pd.DataFrame(wides if wides else [dict(cid="", dE=np.nan, dN=np.nan, sep_px=np.nan, q=np.nan, f=np.nan, sn=np.nan, chi2=np.nan, n=0, chi2_broad=np.nan, nbad=0)]).to_parquet("%s_%d_wide.parquet" % (outp, wk))
    print("done %d cutouts in %.0f s" % (n, time.time() - t0), flush=True)
