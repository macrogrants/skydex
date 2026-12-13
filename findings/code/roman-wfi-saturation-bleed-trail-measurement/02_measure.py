import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import sys, time, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calio import read_cal
from estimator import profiles, corridor, all_lengths, C
from scipy.spatial import cKDTree
ROOT = "the project root"; W = ROOT + "/work/muse_satbleed/"
TARG = pd.read_csv(W+"targets.csv", dtype={"prog":str,"exp":str})
OUT = W+"measurements.csv"
STAMPDIR = W+"stamps"; os.makedirs(STAMPDIR, exist_ok=True)

# montage stamp set (deterministic, from targets.csv only): per prog, 4 brightest
# catalogue-saturated AB<16 + 2 unsaturated AB 17-18 controls
mont = []
for prog, q in TARG.groupby("prog"):
    a = q[(q.sat)&(q.ab<16)].sort_values("ab").head(4)
    b = q[(~q.sat)&(q.ab>=17)&(q.ab<18)].sort_values("ab").head(2)
    mont.extend(list(a.target_id)+list(b.target_id))
MONT = set(int(x) for x in mont)
print("montage targets:", sorted(MONT), flush=True)

def neighbour_xy(prog, exp, filt, det):
    f = f"{ROOT}/work/transients/cat/{prog}/{exp}_{filt}.parquet"
    if not os.path.exists(f): return np.empty((0,2)), np.empty((0,),int)
    import pyarrow.parquet as pq
    have = set(pq.read_schema(f).names)
    cols = [c for c in ["label","det","x_psf","y_psf"] if c in have]
    t = pd.read_parquet(f, columns=cols); t = t[(t.det==det)&np.isfinite(t.x_psf)&np.isfinite(t.y_psf)]
    return np.c_[t.x_psf.to_numpy(), t.y_psf.to_numpy()], t.label.to_numpy() if "label" in t else np.full(len(t),-1)

def build_mask(shape, cx, cy, nxy, nlab, target_label):
    mask = np.zeros(shape, bool)
    yy0 = cy-260; xx0 = cx-260
    for (x,y), lab in zip(nxy, nlab):
        if lab == target_label and target_label != -1: continue
        nx = int(round(x))-xx0; ny = int(round(y))-yy0
        if -5 <= nx < 526 and -5 <= ny < 526:
            for dy in range(-4,5):
                for dx in range(-4,5):
                    if dx*dx+dy*dy <= 16 and 0 <= ny+dy < 521 and 0 <= nx+dx < 521:
                        mask[ny+dy, nx+dx] = True
    # core within 8 px of centre never masked (RULES)
    yy, xx = np.mgrid[0:521,0:521]
    mask[np.hypot(xx-C, yy-C) < 8] = False
    return mask

jobs = {}
for r in TARG.itertuples():
    jobs.setdefault((str(r.prog), str(r.exp), str(r.filt), int(r.det)), []).append(r)
done = set()
if os.path.exists(OUT):
    d = pd.read_csv(OUT, usecols=["prog","exp","det"])
    done = set(zip(d.prog.astype(str), d.exp.astype(str), d.det.astype(int)))
    print("resume: %d images already done" % len(done), flush=True)
keys = sorted([k for k in jobs if (k[0],k[1],k[3]) not in done])
print("images todo", len(keys), "targets todo", sum(len(jobs[k]) for k in keys), flush=True)

for ik, key in enumerate(keys):
    prog, exp, filt, det = key
    lkey = "roman/public/%s/L2/%s_wfi%02d_%s_cal.asdf" % (prog, exp, det, filt)
    t0 = time.time()
    try:
        arr, meta = read_cal(lkey, names=("data","dq"), nchunk=3)
    except Exception as e:
        print("FAILED", key, repr(e)[:160], flush=True); continue
    data = arr["data"].astype(float); dq = arr["dq"]; njy = float(meta["njy_per_pix"])
    fin = data[np.isfinite(data)]
    sky = float(np.median(fin)); sig = float(1.4826*np.median(np.abs(fin-sky)))
    sky_njy = sky*njy; sig_njy = sig*njy
    nxy, nlab = neighbour_xy(prog, exp, filt, det)
    rows = []
    for r in jobs[key]:
        cx = int(round(float(r.x))); cy = int(round(float(r.y)))
        stamp_raw = data[cy-260:cy+261, cx-260:cx+261]
        dq_stamp = dq[cy-260:cy+261, cx-260:cx+261]
        if stamp_raw.shape != (521,521):
            rows.append(dict(target_id=int(r.target_id), prog=prog, exp=exp, filt=filt, det=det, edge_fail=1))
            continue
        stamp = (stamp_raw - sky) * njy
        mask = build_mask(stamp.shape, cx, cy, nxy, nlab, int(r.label))
        profs = profiles(stamp, mask)
        lens = all_lengths(profs, sig_njy)
        row = dict(target_id=int(r.target_id), prog=prog, exp=exp, filt=filt, det=det,
                   exptime=float(r.exptime), x=float(r.x), y=float(r.y), ra=float(r.ra), dec=float(r.dec),
                   kron=float(r.kron), psf_flux=float(r.psf_flux), ab=float(r.ab), ab_psf=float(r.ab_psf),
                   ab_bin=str(r.ab_bin), sat=bool(r.sat), image_flags=int(r.image_flags), psf_flags=int(r.psf_flags),
                   njy_per_pix=njy, sky_njy=sky_njy, sigma_pix_njy=sig_njy, edge_fail=0)
        for dname in ("yp","ym","xp","xm"):
            s, mf = corridor(stamp, mask, dname)
            row[f"sum_{dname}"] = s; row[f"maskfrac_{dname}"] = mf
            row[f"dqfrac_{dname}"] = float((dq_stamp[np.ix_(np.arange(260+ (9 if dname=="yp" else -260 if dname=="ym" else -2), 260+ (261 if dname=="yp" else -8 if dname=="ym" else 3)), np.arange(258,263) if dname in ("yp","ym") else np.arange(260+(9 if dname=="xp" else -260), 260+(261 if dname=="xp" else -8)))] != 0).mean()) if False else np.nan
        row.update(lens)
        core = stamp[258:263,258:263]; row["peak_njy"] = float(np.nanmax(core)) if np.isfinite(core).any() else np.nan
        row["n_above_100sig_11"] = int(np.sum(core[np.isfinite(core)] > 100*sig_njy)) if False else int(np.sum(stamp[255:266,255:266][np.isfinite(stamp[255:266,255:266])] > 100*sig_njy))
        row["dqfrac_core5"] = float((dq_stamp[258:263,258:263] != 0).mean())
        row["core_nan_frac5"] = float((~np.isfinite(core)).mean())
        rows.append(row)
        if int(r.target_id) in MONT:
            # cropped stamp for montage: cols +/-40, rows +/-260 (float32, sky-subtracted nJy)
            crop = stamp[:, 220:301].astype(np.float32)
            np.save(f"{STAMPDIR}/stamp_{int(r.target_id):05d}.npy", crop)
    # fix dq corridor fractions properly (vectorised, cheap) before writing
    for row in rows:
        if row.get("edge_fail"): continue
        r = TARG.loc[TARG.target_id==row["target_id"]].iloc[0]
        cx = int(round(float(r.x))); cy = int(round(float(r.y)))
        dqs = dq[cy-260:cy+261, cx-260:cx+261]
        yy, xx = np.mgrid[0:521,0:521]; dy = yy-260; dx = xx-260
        row["dqfrac_yp"] = float((dqs[(dy>=9)&(dy<=260)&(np.abs(dx)<=2)] != 0).mean())
        row["dqfrac_ym"] = float((dqs[(dy<=-9)&(dy>=-260)&(np.abs(dx)<=2)] != 0).mean())
        row["dqfrac_xp"] = float((dqs[(dx>=9)&(dx<=260)&(np.abs(dy)<=2)] != 0).mean())
        row["dqfrac_xm"] = float((dqs[(dx<=-9)&(dx>=-260)&(np.abs(dy)<=2)] != 0).mean())
    df = pd.DataFrame(rows)
    df.to_csv(OUT, mode="a", header=not os.path.exists(OUT), index=False)
    print("%d/%d %s %s wfi%02d n=%d %.1fs load=%s" % (ik+1, len(keys), exp, filt, det, len(rows), time.time()-t0, open("/proc/loadavg").read().split()[0]), flush=True)
    del data, dq, arr
print("DONE")
