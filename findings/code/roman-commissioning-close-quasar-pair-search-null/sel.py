"""Selection logic shared by the real search, the controls and the injections (rules of RULES_2026-12-11.md)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd

SNBINS = [20, 50, 100, 300, np.inf]
SEPBINS = [0.07, 0.15, 0.3, 0.6, 1.2, 2.5, 5.0]
PIX = 0.11


def snbin(sn):
    return np.digitize(sn, SNBINS) - 1          # -1 below 20; 0..3


def prep(M):
    M = M.copy()
    M["usable"] = M.ok & (M.nbad_core == 0) & (M.sn >= 20)
    M["bin"] = snbin(M.sn.fillna(0).values)
    M["c2n1"] = M.chi2_1 / M.n_1
    M["c2n2"] = M.c_chi2 / M.c_n
    M["dchi2"] = M.c_chi2_1 - M.c_chi2
    M["mag"] = 31.4 - 2.5 * np.log10((M.f * M.njy_per_dn).clip(lower=1e-6))
    if "c_chi2_ext" not in M:
        M["c_chi2_ext"] = np.nan
    # amendment A7: two point sources must fit better than one resolved source (same box, weights, number of parameters)
    M["twopt"] = M.c_chi2 < M.c_chi2_ext
    return M


CSEP = [0.6, 1.2, 2.2, 4.5]          # close-channel separation bins (px)
DCHI_FLOOR = 30.0


def csepbin(sep):
    return np.digitize(sep, CSEP) - 1          # 0..2 inside, -1 / 3 outside


def thresholds(S, frac=0.025, c2q=0.95, nmin=200):
    """Close-channel thresholds from the control exposures (amendments A2, A5): per filter and primary-S/N bin,
    a dchi2 threshold in each of three separation bins such that at most frac/3 of all control exposures of that
    filter and S/N bin give a detection there; floor DCHI_FLOOR. Falls back to all filters pooled below nmin exposures."""
    S = S[S.usable]
    T = {}

    def one(s):
        c2max = float(np.nanquantile(s.c2n1, c2q))
        pre = (s.c_q >= 0.10) & (s.c2n2 <= c2max) & s.twopt
        sb = csepbin(s.c_sep.fillna(-1).values)
        allowed = int(np.floor(frac / 3 * len(s))); d = []
        for k in range(3):
            v = np.sort(s.dchi2[pre & (sb == k)].dropna().values)[::-1]
            d.append(max(DCHI_FLOOR, float(v[allowed]) if len(v) > allowed else DCHI_FLOOR))
        return dict(n=int(len(s)), c2max=c2max, dchi=d, npre=[int((pre & (sb == k)).sum()) for k in range(3)])

    for b in range(4):
        s = S[S.bin == b]
        T["all|%d" % b] = one(s) if len(s) >= 50 else dict(n=int(len(s)), c2max=np.nan, dchi=[np.inf] * 3, npre=[0, 0, 0])
        for filt, sf in s.groupby("filt"):
            if len(sf) >= nmin:
                T["%s|%d" % (filt, b)] = one(sf)
    return T


def _thr(T, filt, b):
    return T.get("%s|%d" % (filt, b), T.get("all|%d" % b, dict(c2max=np.nan, dchi=[np.inf] * 3)))


def detections(M, W, T):
    """Per-exposure detections (close and wide) of usable exposures: DataFrame cid, ch, dE, dN, sep, q, sn."""
    U = M[M.usable & (M.bin >= 0)]
    sb = csepbin(U.c_sep.fillna(-1).values)
    c2max = np.array([_thr(T, f, b)["c2max"] for f, b in zip(U.filt, U.bin)])
    dth = np.array([_thr(T, f, b)["dchi"][k] if 0 <= k <= 2 else np.inf for f, b, k in zip(U.filt, U.bin, sb)])
    cl = U[(sb >= 0) & (sb <= 2) & (U.c_q.values >= 0.10) & (U.c2n2.values <= c2max) & (U.dchi2.values > dth) & U.twopt.values]
    D1 = pd.DataFrame(dict(cid=cl.cid.values, ch="C", dE=cl.c_dE.values, dN=cl.c_dN.values, q=cl.c_q.values, sn=np.sqrt(cl.dchi2.values.clip(min=0))))
    w = W[W.cid.isin(set(U.cid))]
    w = w[(w.sn >= 6) & (w.q >= 0.03) & (w.chi2 <= w.chi2_broad) & (w.nbad == 0)]
    D2 = pd.DataFrame(dict(cid=w.cid.values, ch="W", dE=w.dE.values, dN=w.dN.values, q=w.q.values, sn=w.sn.values))
    D = pd.concat([D1, D2], ignore_index=True)
    D["sep"] = np.hypot(D.dE, D.dN)
    return D


def confirm(M, D, keycols=("kind", "oid", "filt")):
    """Per object and filter: cluster detections over exposures. Returns (objects table, companions table)."""
    U = M[M.usable]
    D = D.merge(U[["cid"] + list(keycols)], on="cid")
    obj = U.groupby(list(keycols)).agg(n_use=("cid", "size"), sn_med=("sn", "median"), mag_med=("mag", "median"), c2n1_med=("c2n1", "median"),
                                       resfrac_med=("resfrac", "median"), field=("field", "first"), ra=("ra", "first"), dec=("dec", "first"),
                                       ndate=("start", lambda s: s.str[:10].nunique())).reset_index()
    nuse = obj.set_index(list(keycols)).n_use.to_dict()
    comps = []
    for key, g in D.groupby(list(keycols)):
        g = g.copy(); n_use = nuse[key]
        while len(g):
            best = None
            for i in range(len(g)):
                tol = np.where((g.ch.values == "C") & (g.ch.values[i] == "C"), 0.06, 0.08)
                near = np.hypot(g.dE.values - g.dE.values[i], g.dN.values - g.dN.values[i]) <= tol
                ne = g.cid[near].nunique()
                if best is None or ne > best[0]:
                    best = (ne, near)
            near = best[1]; c = g[near]
            qm = c.q.median()
            c = c[(c.q <= 1.6 * qm) & (c.q >= qm / 1.6)]
            c1 = c.sort_values("sn", ascending=False).drop_duplicates("cid")
            n_det = len(c1)
            comps.append(dict(zip(keycols, key), n_use=n_use, n_det=n_det, dE=c1.dE.median(), dN=c1.dN.median(), q=c1.q.median(),
                              q_min=c1.q.min(), q_max=c1.q.max(), ch="".join(sorted(set(c1.ch))), sn_det=c1.sn.median(),
                              confirmed=bool(n_det >= 2 and n_det >= 0.5 * n_use)))
            g = g[~near]
    C = pd.DataFrame(comps)
    if len(C):
        C["sep"] = np.hypot(C.dE, C.dN); C["pa"] = np.degrees(np.arctan2(C.dE, C.dN)) % 360
    return obj, C


def rates(obj, C, snmin=60.0, qmin=0.10):
    """Confirmed companions per object in separation bins, objects with sn_med >= snmin."""
    o = obj[obj.sn_med >= snmin]
    keys = set(map(tuple, o[["kind", "oid", "filt"]].values))
    c = C[C.confirmed & (C.q >= qmin)] if len(C) else C
    c = c[[tuple(k) in keys for k in c[["kind", "oid", "filt"]].values]] if len(c) else c
    h = np.histogram(c.sep.values if len(c) else [], SEPBINS)[0]
    return len(o), h
