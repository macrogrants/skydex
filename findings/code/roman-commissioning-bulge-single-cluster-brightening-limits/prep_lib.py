"""Prep + single-cluster screen for muse_bulgesn.
Prep copied read-only from muse_eclipse 02_bulge.prep (itself occulters
02_bulge.prep; RULES sec.1). Screen implements work/muse_bulgesn/RULES.md
sec.3 frozen 2026-12-13T05:11Z, identically for real/inverted/shuffled/
injected data. Thread env MUST be set by entry script before numpy."""
import numpy as np

BAD_PFLAG = (1 << 1) | (1 << 12)


def prep(F, Fap, cm_fixed=None):
    n, ne = F.shape
    with np.errstate(all="ignore"):
        med = np.nanmedian(F, axis=1)
    nval = np.isfinite(F).sum(1)
    usable = (nval >= 0.6 * ne) & np.isfinite(med) & (med > 0)
    with np.errstate(all="ignore"):
        r = (F / med[:, None] - 1).astype("f4")
    r[~usable] = np.nan
    if cm_fixed is None:
        with np.errstate(all="ignore"):
            cm = np.nanmedian(r, axis=0)
    else:
        cm = cm_fixed
    r = (r - cm[None, :]).astype("f4")
    r -= np.nanmedian(r, axis=1, keepdims=True)
    with np.errstate(all="ignore"):
        rc = r - np.nanmedian(r, axis=1, keepdims=True)
        sig = 1.4826 * np.nanmedian(np.abs(rc), axis=1)
    meda = np.nanmedian(Fap, axis=1)
    with np.errstate(all="ignore"):
        ra = (Fap / meda[:, None] - 1).astype("f4") - cm[None, :]
    ra[~usable] = np.nan
    ra -= np.nanmedian(np.where(np.isfinite(ra), ra, np.nan), axis=1, keepdims=True)
    with np.errstate(all="ignore"):
        rac = ra - np.nanmedian(ra, axis=1, keepdims=True)
        siga = 1.4826 * np.nanmedian(np.abs(rac), axis=1)
    return dict(r=r, rap=ra, med=med, meda=meda, sig=sig, siga=siga,
                usable=usable, cm=cm)


def clusters_of(mjd):
    lab = np.zeros(len(mjd), dtype=int)
    if len(mjd) > 1:
        lab[1:] = np.cumsum(np.diff(mjd) > (10.0 / 1440.0))
    out = []
    for k in range(lab.max() + 1 if len(lab) else 0):
        out.append(np.nonzero(lab == k)[0])
    return lab, out


def cluster_medians(mat, clist):
    """mat (n,ne) -> med, mean, nvalid, nelev(>=0.15) per cluster: each (n,ncl)."""
    n = mat.shape[0]; ncl = len(clist)
    med = np.full((n, ncl), np.nan, "f8"); mean = np.full((n, ncl), np.nan, "f8")
    nv = np.zeros((n, ncl), "i4"); nelev = np.zeros((n, ncl), "i4")
    for j, idx in enumerate(clist):
        sub = mat[:, idx]
        with np.errstate(all="ignore"):
            med[:, j] = np.nanmedian(sub, axis=1)
            mean[:, j] = np.nanmean(sub, axis=1)
        fin = np.isfinite(sub)
        nv[:, j] = fin.sum(1)
        nelev[:, j] = (fin & (sub >= 0.15)).sum(1)
    return med, mean, nv, nelev


def screen(r, rap, sig, dx, dy, clist, searched):
    """RULES sec.3. Returns list of row dicts for stars/clusters passing
    C1-C3 (with all later cut values recorded). searched: bool (n,)."""
    n, ne = r.shape
    med, mean, nv, nelev = cluster_medians(r, clist)
    meda, mean_a, nva, _ = cluster_medians(rap, clist)
    multi = [j for j, idx in enumerate(clist) if len(idx) >= 3]
    rows = []
    sig_safe = np.where(np.isfinite(sig) & (sig > 0), sig, np.nan)
    for c in multi:
        idx = clist[c]
        mc = med[:, c]
        with np.errstate(all="ignore"):
            S = mean[:, c] * np.sqrt(nv[:, c]) / sig_safe
            frac = np.where(nv[:, c] > 0, nelev[:, c] / np.maximum(nv[:, c], 1), 0.0)
        cand = np.nonzero(searched & np.isfinite(mc) & (mc >= 0.30) &
                          np.isfinite(S) & (S >= 8.0) & (nv[:, c] >= 3) &
                          (nelev[:, c] >= 3) & (frac >= 0.5))[0]
        if cand.size == 0:
            continue
        prev_c = c - 1 if c > 0 else -1
        next_c = c + 1 if c + 1 < len(clist) else -1
        for i in cand:
            mci = float(mc[i])
            others = [med[i, j] for j in range(len(clist)) if j != c and np.isfinite(med[i, j]) and nv[i, j] >= 1]
            other_max = max(others) if others else np.nan
            m_prev = float(med[i, prev_c]) if prev_c >= 0 and nv[i, prev_c] >= 1 else np.nan
            m_next = float(med[i, next_c]) if next_c >= 0 and nv[i, next_c] >= 1 else np.nan
            am = float(meda[i, c]) if nv[i, c] >= 1 else np.nan
            c4 = bool(np.isfinite(m_prev) and np.isfinite(m_next) and
                      m_prev < 0.35 * mci and m_next < 0.35 * mci)
            c5 = bool(np.isfinite(other_max) and other_max < 0.50 * mci)
            c6 = bool(np.isfinite(am) and am >= 0.15 and am >= 0.40 * mci)
            # C7 centroid: in-cluster points vs all other finite points
            xi = dx[i, idx]; yi = dy[i, idx]
            othermask = np.ones(ne, bool); othermask[idx] = False
            xo = dx[i, othermask]; yo = dy[i, othermask]
            def shift_sig(a_in, a_out):
                a_in = a_in[np.isfinite(a_in)]; a_out = a_out[np.isfinite(a_out)]
                if a_in.size < 2 or a_out.size < 5:
                    return np.nan, np.nan
                so = 1.4826 * np.median(np.abs(a_out - np.median(a_out))) + 1e-3
                sh = float(np.abs(np.mean(a_in) - np.median(a_out)))
                sg = sh / np.sqrt(so * so / a_in.size + so * so / a_out.size)
                return sh, float(sg)
            shx, sgx = shift_sig(xi, xo); shy, sgy = shift_sig(yi, yo)
            c7 = bool(np.isfinite(sgx) and np.isfinite(sgy) and sgx < 3.0 and sgy < 3.0 and
                      np.isfinite(shx) and np.isfinite(shy) and shx < 0.25 and shy < 0.25)
            rows.append(dict(sid=int(i), cluster=int(c), cluster_exp_idx=";".join(map(str, idx)),
                             n_valid_c=int(nv[i, c]), m_c=mci, S_c=float(S[i]),
                             n_elev=int(nelev[i, c]), frac_elev=float(frac[i]),
                             m_prev=m_prev, m_next=m_next, other_max=float(other_max),
                             aper_m_c=am, dx_shift_px=float(shx), dy_shift_px=float(shy),
                             dx_shift_sig=float(sgx), dy_shift_sig=float(sgy),
                             C1=int(mci >= 0.30), C2=int(S[i] >= 8.0),
                             C3=int(nelev[i, c] >= 3 and frac[i] >= 0.5),
                             C4=int(c4), C5=int(c5), C6=int(c6), C7=int(c7),
                             pass_C1_C6=int(c4 and c5 and c6),
                             pass_all_cat=int(c4 and c5 and c6 and c7 and c >= 1)))
    return rows
