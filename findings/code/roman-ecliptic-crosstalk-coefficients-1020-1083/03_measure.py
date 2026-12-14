import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
"""03 measure: forced L2 aperture photometry at crosstalk victim positions for the
bright isolated sources of 02_select.py (frozen RULES.md). Per selected exposure:
load all 18 detector images once (data+dq by HTTP range), measure each source,
build INTRA (same/mirror channel) and INTER (same/flipx/flipy/flipboth) victim
jobs, keep catalogue-empty victims with an eligible shifted control, measure
victim and shifted apertures, write one resumable chunk csv per exposure."""
import sys, os, time
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calio import read_cal
from loadgate import load1, gate
from xtalklib import measure

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
W = os.path.join(ROOT, "work", "muse_eclipticcrosstalk") + "/"
os.makedirs(W + "chunks", exist_ok=True)

SEL = pd.read_csv(W + "selected_exposures.csv", dtype={"prog": str, "exp": str})
T = pd.read_csv(W + "targets.csv", dtype={"prog": str, "exp": str})

for it in SEL.itertuples():
    stratum, prog, exp, filt = str(it.stratum), str(it.prog), str(it.exp), str(it.filt)
    chunk = f"{W}chunks/{stratum}_{exp}.csv"
    if os.path.exists(chunk) and os.path.getsize(chunk) > 0:
        print("skip done", chunk, flush=True); continue
    gate()
    t0 = time.time()
    imgs = {}
    for det in range(1, 19):
        gate()
        key = f"roman/public/{prog}/L2/{exp}_wfi{det:02d}_{filt}_cal.asdf"
        arr, meta = read_cal(key, names=("data", "dq"), nchunk=3)
        imgs[det] = (arr["data"], arr["dq"], float(meta["njy_per_pix"]))
    print(f"{stratum} {exp} {filt} images loaded {time.time()-t0:.0f}s load={load1():.1f}", flush=True)
    trees = {}
    for det in range(1, 19):
        f = f"{W}catxy/{prog}_{exp}_{filt}_wfi{det:02d}.npy"
        xy = np.load(f).astype(float) if os.path.exists(f) else np.empty((0, 2))
        trees[det] = cKDTree(xy) if len(xy) else None

    tt = T[(T.prog == prog) & (T.exp == exp)]
    jobs = []  # victim jobs before emptiness filter
    for r in tt.itertuples():
        sdet = int(r.det); data, dq, njy = imgs[sdet]
        sx, sy = int(round(r.x)), int(round(r.y))
        ms = measure(data, dq, sx, sy, njy)
        if not np.isfinite(ms["flux02"]) or ms["flux02"] <= 0:
            continue
        base = dict(stratum=stratum, prog=prog, exp=exp, filt=filt, source_id=int(r.source_id),
                    source_det=sdet, sx=sx, sy=sy, source_flux02=ms["flux02"], source_peak=ms["peak"],
                    source_sat=bool(r.sat), source_kron=float(r.kron), source_ab=float(r.ab),
                    source_ndq=int(ms["ndq"]))
        raw = sx + 4; c0, o = raw // 128, raw % 128
        for c in range(32):
            if c == c0: continue
            for kind, vx in (("same", 128*c + o - 4), ("mirror", 128*c + (127 - o) - 4)):
                jobs.append(dict(base, family="INTRA", pair=f"ch{c0:02d}->ch{c:02d}_{kind}", kind=kind,
                                 chan_sep=abs(c - c0), victim_det=sdet, vx=int(vx), vy=sy))
        for vd in range(1, 19):
            if vd == sdet: continue
            for trname, (vx, vy) in (("same", (sx, sy)), ("flipx", (4087 - sx, sy)),
                                     ("flipy", (sx, 4087 - sy)), ("flipboth", (4087 - sx, 4087 - sy))):
                jobs.append(dict(base, family="INTER", pair=f"wfi{sdet:02d}->wfi{vd:02d}_{trname}",
                                 kind=trname, chan_sep=-1, victim_det=vd, vx=int(vx), vy=int(vy)))
    print(f"{stratum} {exp} victim jobs raw {len(jobs)} sources used {tt.shape[0]} {time.time()-t0:.0f}s", flush=True)

    # emptiness + bounds, batched per victim detector
    J = pd.DataFrame(jobs)
    if len(J) == 0:
        J.to_csv(chunk, index=False); print("empty chunk", chunk, flush=True); continue
    J["ax"] = J.vx + 37; J["ay"] = J.vy - 29; J["bx"] = J.vx - 29; J["by"] = J.vy + 41
    def inb(x, y):
        return (x >= 40) & (x <= 4047) & (y >= 40) & (y <= 4047)
    J["vic_inb"] = inb(J.vx, J.vy); J["a_inb"] = inb(J.ax, J.ay); J["b_inb"] = inb(J.bx, J.by)
    for col in ("dvic", "da", "db"):
        J[col] = np.nan
    for vd, idx in J.groupby("victim_det").groups.items():
        tree = trees[int(vd)]
        if tree is None: continue
        g = J.loc[idx]
        pts = np.c_[np.r_[g.vx.values, g.ax.values, g.bx.values], np.r_[g.vy.values, g.ay.values, g.by.values]]
        d = tree.query(pts)[0]
        n = len(g)
        J.loc[idx, "dvic"] = d[:n]; J.loc[idx, "da"] = d[n:2*n]; J.loc[idx, "db"] = d[2*n:]
    J["a_ok"] = J.a_inb & (J.da > 18); J["b_ok"] = J.b_inb & (J.db > 18)
    keep = J[J.vic_inb & (J.dvic > 18) & (J.a_ok | J.b_ok)].copy()
    print(f"{stratum} {exp} victims kept {len(keep)} of {len(J)} {time.time()-t0:.0f}s", flush=True)

    rows = []
    for vd, g in keep.groupby("victim_det"):
        data, dq, njy = imgs[int(vd)]
        for r in g.itertuples():
            mv = measure(data, dq, int(r.vx), int(r.vy), njy)
            shifts = []
            ma = mb = None
            if r.a_ok:
                ma = measure(data, dq, int(r.ax), int(r.ay), njy); shifts.append(ma)
            if r.b_ok:
                mb = measure(data, dq, int(r.bx), int(r.by), njy); shifts.append(mb)
            sflux = [s["flux02"] for s in shifts if np.isfinite(s["flux02"])]
            if not np.isfinite(mv["flux02"]) or len(sflux) == 0:
                continue
            shmean = float(np.mean(sflux))
            serr = float(np.sqrt(np.sum([s["err02"]**2 for s in shifts if np.isfinite(s["err02"])])) / len(sflux)) if shifts else np.nan
            fcorr = mv["flux02"] - shmean
            src = r.source_flux02
            rows.append(dict(stratum=r.stratum, prog=r.prog, exp=r.exp, filt=r.filt, source_id=int(r.source_id),
                             source_det=int(r.source_det), sx=int(r.sx), sy=int(r.sy), source_flux02=src,
                             source_peak=float(r.source_peak), source_sat=bool(r.source_sat),
                             source_kron=float(r.source_kron), source_ab=float(r.source_ab), source_ndq=int(r.source_ndq),
                             family=r.family, pair=r.pair, kind=r.kind, chan_sep=int(r.chan_sep),
                             victim_det=int(r.victim_det), vx=int(r.vx), vy=int(r.vy),
                             victim_flux02=float(mv["flux02"]), victim_err02=float(mv["err02"]), victim_ndq=int(mv["ndq"]),
                             shiftA_flux02=(float(ma["flux02"]) if ma else np.nan), shiftA_ndq=(int(ma["ndq"]) if ma else -9),
                             shiftB_flux02=(float(mb["flux02"]) if mb else np.nan), shiftB_ndq=(int(mb["ndq"]) if mb else -9),
                             nshift=len(sflux), flux_corr=float(fcorr),
                             err_corr=float(np.sqrt(mv["err02"]**2 + serr**2)),
                             coeff=float(fcorr / src), coeff_ctrl=float(shmean / src), coeff_raw=float(mv["flux02"] / src),
                             dvic=float(r.dvic)))
    R = pd.DataFrame(rows)
    R.to_csv(chunk, index=False)
    print(f"{stratum} {exp} DONE rows {len(R)} {time.time()-t0:.0f}s load={load1():.1f}", flush=True)
    del imgs, J, keep
print("DONE measure", flush=True)
