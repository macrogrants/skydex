import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import warnings, glob, csv, re, time
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, pyarrow.parquet as pq
from astropy.time import Time
import sys
sys.path.insert(0, "code")
from s3util import get
W = "work/muse_1007pmroman"
os.makedirs(W + "/cat_scratch", exist_ok=True)
RA0, RA1, DEC0, DEC1 = 293.70, 295.05, 46.00, 46.75
t0 = time.time()
def log(s):
    print("%.1fs %s" % (time.time() - t0, s), flush=True)
COLS = ["ra_psf", "dec_psf", "x_psf", "y_psf", "psf_flux", "psf_flux_err", "sharpness", "is_extended", "det"]
def extract(df, exp, det_fallback, mjd, prog):
    fl = df.psf_flux.values.astype(float); fe = df.psf_flux_err.values.astype(float)
    with np.errstate(divide="ignore", invalid="ignore"):
        snr = fl / fe; mag = 31.4 - 2.5 * np.log10(np.where(fl > 0, fl, np.nan))
    ra = df.ra_psf.values.astype(float); dec = df.dec_psf.values.astype(float)
    sharp = df.sharpness.values.astype(float)
    ext = df.is_extended.values.astype(bool) if "is_extended" in df else np.zeros(len(df), bool)
    good = (fl > 0) & (fe > 0) & np.isfinite(snr) & (snr >= 10) & np.isfinite(mag) & (mag <= 21.5)         & (sharp >= 0.3) & (sharp <= 1.3) & (~ext) & np.isfinite(ra) & np.isfinite(dec)         & (ra >= RA0) & (ra <= RA1) & (dec >= DEC0) & (dec <= DEC1)
    if not good.any(): return None
    detv = df.det.values.astype(int) if "det" in df else np.full(len(df), det_fallback)
    return pd.DataFrame(dict(
        ra=ra[good], dec=dec[good], mjd=np.full(int(good.sum()), float(mjd)),
        exp=exp, det=detv[good].astype(np.int16), mag=mag[good].astype(np.float32),
        snr=snr[good].astype(np.float32), sharp=sharp[good].astype(np.float32),
        x=df.x_psf.values.astype(float)[good], y=df.y_psf.values.astype(float)[good],
        prog=np.int16(prog)))
def mid_mjd(meta):
    s = meta.get(b"roman.meta.exposure.start_time", b"").decode()
    e = meta.get(b"roman.meta.exposure.end_time", b"").decode()
    return 0.5 * (Time(s, format="isot").mjd + Time(e, format="isot").mjd)
def do_1087():
    if os.path.exists(W + "/det_1087.done"): log("1087 skip done"); return
    fp = pd.read_csv("work/pm/kepler1087/footprint_det.csv", usecols=["exp", "mjd"])
    mj = dict(zip(fp.exp.values, fp.mjd.values))
    files = sorted(glob.glob("work/pm/kepler1087/roman/*_f146.parquet"))
    parts = []
    for i, fn in enumerate(files):
        exp = os.path.basename(fn).split("_f146")[0]
        if exp not in mj: continue
        df = pd.read_parquet(fn)
        det_fb = int(re.search(r"_wfi(\d+)_", os.path.basename(fn)).group(1)) if "_wfi" in fn else 0
        if "det" not in df: df["det"] = det_fb
        r = extract(df, exp, det_fb, mj[exp], 1087)
        if r is not None: parts.append(r)
        if i % 200 == 0: log("1087 cat %d/%d kept %d" % (i, len(files), sum(len(p) for p in parts)))
    out = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
    out.to_parquet(W + "/det_1087.parquet", index=False)
    open(W + "/det_1087.done", "w").write("rows %d\n" % len(out)); log("1087 done rows %d" % len(out))
def fetch_keys(prog, keys, done_name):
    if os.path.exists(W + "/" + done_name): log("%s skip done" % prog); return
    parts = []
    for i, k in enumerate(keys):
        dest = W + "/cat_scratch/tmp_cat.parquet"
        if os.path.exists(dest): os.remove(dest)
        get(k, dest)
        pf = pq.ParquetFile(dest); mjd = mid_mjd(pf.metadata.metadata or {})
        df = pd.read_parquet(dest)
        fn = k.split("/")[-1]; exp = fn.split("_wfi")[0]
        det_fb = int(re.search(r"_wfi(\d+)_", fn).group(1))
        r = extract(df, exp, det_fb, mjd, prog)
        if r is not None: parts.append(r)
        os.remove(dest)
        if i % 100 == 0: log("%s cat %d/%d kept %d" % (prog, i, len(keys), sum(len(p) for p in parts)))
    out = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
    out.to_parquet(W + "/det_%d.parquet" % prog, index=False)
    open(W + "/" + done_name, "w").write("rows %d\n" % len(out)); log("%d done rows %d" % (prog, len(out)))
def keys_for(prog, expset=None):
    out = []
    for line in open("data/index/keys.tsv"):
        k = line.split("\t")[0]; p = k.split("/")
        if len(p) >= 5 and p[2] == str(prog) and p[3] == "L4" and "_wfi" in p[4] and p[4].endswith("_f146_cat.parquet"):
            if expset is None or p[4].split("_wfi")[0] in expset: out.append(k)
    return sorted(out)
do_1087()
fetch_keys(1007, keys_for(1007), "det_1007.done")
sel = pd.read_csv(W + "/exposures_1043_f146.csv")
expset = set(sel.loc[sel.group.isin(["EARLY", "LATE"]), "exp"].values)
log("1043 selected exposures %d" % len(expset))
fetch_keys(1043, keys_for(1043, expset), "det_1043.done")
log("FETCH DONE")
