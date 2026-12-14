import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np
EDGES_PIX = np.array([0,5,10,15,20,30,40,60,80,120,160,220,300,400,550,750,1000], dtype=float)
HALF = 1000
NB = len(EDGES_PIX)-1
_g = {}
def grids():
    if _g: return _g
    yy, xx = np.mgrid[-HALF:HALF+1, -HALF:HALF+1]
    dx = xx.astype(np.int16); dy = yy.astype(np.int16)
    r = np.hypot(xx.astype(np.float32), yy.astype(np.float32))
    b = np.searchsorted(EDGES_PIX, r, side="right")-1
    b = np.where(r < EDGES_PIX[-1], b, NB).astype(np.int16)
    quad = ((dy >= 0).astype(np.uint8)*2 + (dx >= 0).astype(np.uint8))
    order = np.argsort(b.ravel(), kind="stable").astype(np.int64)
    counts = np.bincount(b.ravel(), minlength=NB+1)
    starts = np.concatenate([[0], np.cumsum(counts)])
    _g.update(dx=dx, dy=dy, r=r, bin=b, quad=quad, order=order, starts=starts, counts=counts)
    return _g
def profile_stamp(vals, valid, theta_rot=None):
    g = grids(); b = g["bin"].ravel(); q = g["quad"].ravel()
    vf = vals.ravel(); vm0 = valid.ravel() & (b < NB)
    idx = b[vm0]
    sums = np.bincount(idx, weights=vf[vm0].astype(float), minlength=NB)
    cnts = np.bincount(idx, minlength=NB).astype(float)
    mean = np.where(cnts > 0, sums/np.maximum(cnts,1), np.nan)
    med = np.full(NB, np.nan)
    vs = vf[g["order"]]; ms = vm0[g["order"]]
    for i in range(NB):
        s = vs[g["starts"][i]:g["starts"][i+1]]; m = ms[g["starts"][i]:g["starts"][i+1]]
        if m.any(): med[i] = float(np.median(s[m]))
    comb = (b[vm0].astype(int)*4 + q[vm0].astype(int))
    qs = np.bincount(comb, weights=vf[vm0].astype(float), minlength=NB*4)
    qc = np.bincount(comb, minlength=NB*4).astype(float)
    quad_mean = np.where(qc > 0, qs/np.maximum(qc,1), np.nan).reshape(NB,4)
    out = dict(mean=mean, median=med, n_good=cnts, quad=quad_mean)
    if theta_rot is not None:
        ct, st = float(np.cos(theta_rot)), float(np.sin(theta_rot))
        dxr = g["dx"].astype(float)*ct - g["dy"].astype(float)*st
        dyr = g["dx"].astype(float)*st + g["dy"].astype(float)*ct
        qr = ((dyr >= 0).astype(np.uint8)*2 + (dxr >= 0).astype(np.uint8)).ravel()
        comb2 = (b[vm0].astype(int)*4 + qr[vm0].astype(int))
        qs2 = np.bincount(comb2, weights=vf[vm0].astype(float), minlength=NB*4)
        qc2 = np.bincount(comb2, minlength=NB*4).astype(float)
        out["quad_rot"] = np.where(qc2>0, qs2/np.maximum(qc2,1), np.nan).reshape(NB,4)
    return out
