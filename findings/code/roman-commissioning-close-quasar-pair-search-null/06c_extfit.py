"""Amendment A7 post-pass for cutouts measured before the resolved-source fit was part of psfphot.analyse:
for every measured exposure that meets the pre-conditions of a close detection (sep 0.6-4.5 px, q >= 0.10,
dchi2 > 30) and has no c_chi2_ext yet, re-run the close channel with the resolved-source fit.
usage: 06c_extfit.py <cutdir> <measprefix> <k> <n> --sysfile json     -> <measprefix>_ext<k>.parquet (cid, c_chi2_ext, c_ext_sa, c_ext_sb, c_chi2_re)"""
import os, sys, glob, json, time, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qlib import *
from psfphot import *
import pandas as pd
warnings.simplefilter("ignore"); os.chdir(ROOT)
cutdir, pre, wk, wn = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
SYSF = json.load(open(sys.argv[sys.argv.index("--sysfile") + 1]))
M = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(pre + "_[0-9]*.parquet")) if not f.endswith("_wide.parquet")], ignore_index=True)
if "c_chi2_ext" not in M: M["c_chi2_ext"] = np.nan
M = M[M.ok & (M.c_sep >= 0.6) & (M.c_sep <= 4.5) & (M.c_q >= 0.10) & (M.c_chi2_1 - M.c_chi2 > 30) & M.c_chi2_ext.isna()]
M["base"] = M.cid.str.split(":").str[0]; M["i"] = M.cid.str.split(":").str[1].astype(int)
bases = sorted(M.base.unique()); bases = [b for j, b in enumerate(bases) if j % wn == wk]
_psf = {}; rows = []; t0 = time.time()
for b in bases:
    z = np.load(cutdir + "/" + b + ".npz"); Mt = pd.read_parquet(cutdir + "/" + b + ".parquet")
    for r in M[M.base == b].itertuples():
        m = Mt.iloc[r.i]
        if m.psf not in _psf:
            zz = np.load(WORK + "/crds/" + m.psf.replace(".asdf", ".npz")); _psf[m.psf] = (zz["grid"], zz["px"], zz["py"])
        psf = PSF(*_psf[m.psf], m.xdet, m.ydet)
        o = analyse(psf, z["data"][r.i].astype(float), z["err"][r.i].astype(float), z["bad"][r.i].astype(bool), 48.0, 48.0, rid=2.0, sys=SYSF.get(m.filt, SYSF["default"]), do_wide=False)
        rows.append(dict(cid=r.cid, c_chi2_ext=o.get("c_chi2_ext", np.nan), c_ext_sa=o.get("c_ext_sa", np.nan), c_ext_sb=o.get("c_ext_sb", np.nan), c_chi2_re=o.get("c_chi2", np.nan)))
    print("  %s  %d rows  %.0f s" % (b, len(rows), time.time() - t0), flush=True)
pd.DataFrame(rows if rows else [dict(cid="", c_chi2_ext=np.nan, c_ext_sa=np.nan, c_ext_sb=np.nan, c_chi2_re=np.nan)]).to_parquet("%s_ext%d.parquet" % (pre, wk))
print("done", len(rows), "in %.0f s" % (time.time() - t0), flush=True)
