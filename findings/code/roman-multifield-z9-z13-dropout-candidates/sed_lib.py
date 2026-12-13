#!/usr/bin/env python3
"""Synthetic photometry, IGM transmission (Inoue et al. 2014), dust attenuation
(Calzetti et al. 2000 & CCM89), galaxy/quasar/brown-dwarf template grids, and
template-fitting photo-z / contaminant chi-square engine for gal_extreme_z.

Covers z = 0.05 .. 14.0 across all 8 Roman WFI bands (F062..F213) plus Euclid,
DECam/PS1 optical, and WISE/Spitzer mid-IR bands.
"""
from __future__ import annotations

import os
for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "BLIS_NUM_THREADS",
):
    os.environ[_k] = "1"

import hashlib
import pathlib
import numpy as np
import pandas as pd
from astropy.io import fits
from scipy.optimize import nnls

HERE = pathlib.Path(__file__).resolve().parent
WORK = HERE.parent / "work"
EXT = WORK / "ext"

ROMAN_BANDS = ["F062", "F087", "F106", "F129", "F146", "F158", "F184", "F213"]
ROMAN_LOWER = [b.lower() for b in ROMAN_BANDS]

_FILT_CACHE: dict[str, tuple[np.ndarray, np.ndarray]] = {}


def load_filter(name: str) -> tuple[np.ndarray, np.ndarray]:
    """Return (wavelength_A, throughput_norm) from SVO ASCII file."""
    key = name.upper() if name.upper() in ROMAN_BANDS else name
    if key in ROMAN_BANDS:
        fname = f"Roman_WFI.{key}"
    else:
        fname = name.replace("/", "_")
    if fname not in _FILT_CACHE:
        p = EXT / "filters" / f"{fname}.dat"
        w, t = np.loadtxt(p, unpack=True, comments="#")
        o = np.argsort(w)
        w, t = w[o], np.clip(t[o], 0.0, None)
        if t.max() > 0:
            t = t / t.max()
        keep = t > 1e-4
        i0 = max(int(np.argmax(keep)) - 1, 0)
        i1 = min(len(keep) - int(np.argmax(keep[::-1])) + 1, len(keep))
        _FILT_CACHE[fname] = (w[i0:i1], t[i0:i1])
    return _FILT_CACHE[fname]


def pivot_um(name: str) -> float:
    w, t = load_filter(name)
    piv_a = float(np.sqrt(np.trapezoid(t * w, w) / np.trapezoid(t / w, w)))
    return piv_a / 1e4


def synth_fnu(w: np.ndarray, fl: np.ndarray, filt_name: str) -> float:
    """Photon-weighted mean f_nu of f_lambda(w [Angstrom]) through filt_name."""
    fw, ft = load_filter(filt_name)
    if w[0] > fw[0] + 0.02 * (fw[-1] - fw[0]) or w[-1] < fw[-1] - 0.02 * (fw[-1] - fw[0]):
        inside = (fw >= w[0]) & (fw <= w[-1])
        if not inside.any() or np.trapezoid(ft[inside], fw[inside]) < 0.98 * np.trapezoid(ft, fw):
            return float("nan")
    lo, hi = max(float(w[0]), float(fw[0])), min(float(w[-1]), float(fw[-1]))
    ws = w[(w > lo) & (w < hi)]
    grid = np.unique(np.concatenate([fw[(fw >= lo) & (fw <= hi)], ws])) if len(ws) < 20000 else ws
    f_i = np.interp(grid, w, fl)
    t_i = np.interp(grid, fw, ft)
    num = np.trapezoid(f_i * grid * t_i, grid)
    den = np.trapezoid(t_i * 2.99792458e18 / grid, grid)
    return float(num / den) if den > 0 else float("nan")


class Inoue14IGM:
    """Inoue et al. (2014) intergalactic medium Lyman-series + Lyman-continuum transmission."""

    def __init__(self) -> None:
        _, lam, a1, a2, a3 = np.loadtxt(EXT / "templates" / "eazy" / "LAFcoeff.txt", unpack=True)
        self.lam = lam[:, None]
        self.alaf1 = a1[:, None]
        self.alaf2 = a2[:, None]
        self.alaf3 = a3[:, None]
        _, _, d1, d2 = np.loadtxt(EXT / "templates" / "eazy" / "DLAcoeff.txt", unpack=True)
        self.adla1 = d1[:, None]
        self.adla2 = d2[:, None]

    def tau_ls_laf(self, zs: float, lobs: np.ndarray) -> np.ndarray:
        z1, z2 = 1.2, 4.7
        l2 = self.lam
        x0 = lobs < l2 * (1.0 + zs)
        x1 = x0 & (lobs < l2 * (1.0 + z1))
        x2 = x0 & (lobs >= l2 * (1.0 + z1)) & (lobs < l2 * (1.0 + z2))
        x3 = x0 & (lobs >= l2 * (1.0 + z2))
        v = np.zeros_like(lobs * l2)
        v[x1] += ((self.alaf1 / l2 ** 1.2) * lobs ** 1.2)[x1]
        v[x2] += ((self.alaf2 / l2 ** 3.7) * lobs ** 3.7)[x2]
        v[x3] += ((self.alaf3 / l2 ** 5.5) * lobs ** 5.5)[x3]
        return v.sum(axis=0)

    def tau_ls_dla(self, zs: float, lobs: np.ndarray) -> np.ndarray:
        z1 = 2.0
        l2 = self.lam
        v = np.zeros_like(lobs * l2)
        x0 = (lobs < l2 * (1.0 + zs)) & (lobs < l2 * (1.0 + z1))
        x1 = (lobs < l2 * (1.0 + zs)) & ~(lobs < l2 * (1.0 + z1))
        v[x0] += ((self.adla1 / l2 ** 2) * lobs ** 2)[x0]
        v[x1] += ((self.adla2 / l2 ** 3) * lobs ** 3)[x1]
        return v.sum(axis=0)

    @staticmethod
    def tau_lc_dla(zs: float, lobs: np.ndarray) -> np.ndarray:
        z1, laml = 2.0, 911.8
        v = np.zeros_like(lobs)
        x0 = lobs < laml * (1.0 + zs)
        if zs < z1:
            v[x0] = (
                0.2113 * (1.0 + zs) ** 2.0
                - 0.07661 * (1.0 + zs) ** 2.3 * (lobs[x0] / laml) ** (-0.3)
                - 0.1347 * (lobs[x0] / laml) ** 2.0
            )
        else:
            x1 = lobs >= laml * (1.0 + z1)
            v[x0 & x1] = (
                0.04696 * (1.0 + zs) ** 3.0
                - 0.01779 * (1.0 + zs) ** 3.3 * (lobs[x0 & x1] / laml) ** (-0.3)
                - 0.02916 * (lobs[x0 & x1] / laml) ** 3.0
            )
            v[x0 & ~x1] = (
                0.6340
                + 0.04696 * (1.0 + zs) ** 3.0
                - 0.01779 * (1.0 + zs) ** 3.3 * (lobs[x0 & ~x1] / laml) ** (-0.3)
                - 0.1347 * (lobs[x0 & ~x1] / laml) ** 2.0
                - 0.2905 * (lobs[x0 & ~x1] / laml) ** (-0.3)
            )
        return v

    @staticmethod
    def tau_lc_laf(zs: float, lobs: np.ndarray) -> np.ndarray:
        z1, z2, laml = 1.2, 4.7, 911.8
        v = np.zeros_like(lobs)
        x0 = lobs < laml * (1.0 + zs)
        if zs < z1:
            v[x0] = 0.3248 * ((lobs[x0] / laml) ** 1.2 - (1.0 + zs) ** (-0.9) * (lobs[x0] / laml) ** 2.1)
        elif zs < z2:
            x1 = lobs >= laml * (1.0 + z1)
            v[x0 & x1] = 2.545e-2 * ((1.0 + zs) ** 1.6 * (lobs[x0 & x1] / laml) ** 2.1 - (lobs[x0 & x1] / laml) ** 3.7)
            v[x0 & ~x1] = (
                2.545e-2 * (1.0 + zs) ** 1.6 * (lobs[x0 & ~x1] / laml) ** 2.1
                + 0.3248 * (lobs[x0 & ~x1] / laml) ** 1.2
                - 0.2496 * (lobs[x0 & ~x1] / laml) ** 2.1
            )
        else:
            x1 = lobs > laml * (1.0 + z2)
            x2 = (lobs >= laml * (1.0 + z1)) & (lobs <= laml * (1.0 + z2))
            x3 = lobs < laml * (1.0 + z1)
            v[x0 & x1] = 5.221e-4 * ((1.0 + zs) ** 3.4 * (lobs[x0 & x1] / laml) ** 2.1 - (lobs[x0 & x1] / laml) ** 5.5)
            v[x0 & x2] = (
                5.221e-4 * (1.0 + zs) ** 3.4 * (lobs[x0 & x2] / laml) ** 2.1
                + 0.2182 * (lobs[x0 & x2] / laml) ** 2.1
                - 2.545e-2 * (lobs[x0 & x2] / laml) ** 3.7
            )
            v[x0 & x3] = (
                5.221e-4 * (1.0 + zs) ** 3.4 * (lobs[x0 & x3] / laml) ** 2.1
                + 0.3248 * (lobs[x0 & x3] / laml) ** 1.2
                - 3.140e-2 * (lobs[x0 & x3] / laml) ** 2.1
            )
        return v

    def transmission(self, z: float, lobs: np.ndarray) -> np.ndarray:
        lobs_a = np.asarray(lobs, dtype=float)
        tau = (
            self.tau_lc_laf(z, lobs_a)
            + self.tau_lc_dla(z, lobs_a)
            + self.tau_ls_laf(z, lobs_a)
            + self.tau_ls_dla(z, lobs_a)
        )
        # Add neutral-IGM Ly-alpha damping wing approximation at z > 7 (Miralda-Escude 1998)
        if z > 7.0:
            x_neutral = min(1.0, max(0.0, (z - 7.0) / 3.0))
            lya_obs = 1215.67 * (1.0 + z)
            red = lobs_a > lya_obs
            if red.any():
                dl = (lobs_a[red] - lya_obs) / lya_obs
                # Small damping-wing optical depth on the red side of Ly-alpha
                tau_dw = 2.1e-3 * x_neutral * ((1.0 + z) / 8.0) ** 1.5 / np.clip(dl, 1e-4, None)
                tau[red] += np.clip(tau_dw, 0.0, 20.0)
        return np.exp(-np.clip(tau, 0.0, 100.0))


_IGM_SINGLETON: Inoue14IGM | None = None


def igm_trans(z: float, lobs: np.ndarray) -> np.ndarray:
    global _IGM_SINGLETON
    if _IGM_SINGLETON is None:
        _IGM_SINGLETON = Inoue14IGM()
    return _IGM_SINGLETON.transmission(z, lobs)


def calzetti_k_over_rv(w_ang: np.ndarray) -> np.ndarray:
    """Calzetti et al. (2000) k(lambda)/R_V (R_V = 4.05) for extragalactic dust attenuation."""
    um = np.clip(np.asarray(w_ang, dtype=float) / 1e4, 0.10, 3.0)
    rv = 4.05
    k = np.zeros_like(um)
    lo = um < 0.63
    hi = ~lo
    k[lo] = 2.659 * (-2.156 + 1.509 / um[lo] - 0.198 / um[lo] ** 2 + 0.011 / um[lo] ** 3) + rv
    k[hi] = 2.659 * (-1.857 + 1.040 / um[hi]) + rv
    return np.clip(k / rv, 0.0, None)


def load_eazy_templates() -> list[tuple[str, np.ndarray, np.ndarray]]:
    out = []
    for i in range(1, 13):
        w, f = np.loadtxt(EXT / "templates" / "eazy" / f"tweak_fsps_QSF_12_v3_{i:03d}.dat", unpack=True)
        out.append((f"EAZY_{i:02d}", w, f))
    # Also load high-EW young starburst template erb2010_highEW.dat
    p_erb = EXT / "templates" / "eazy" / "erb2010_highEW.dat"
    if p_erb.exists():
        w, f = np.loadtxt(p_erb, unpack=True)
        out.append(("Erb2010_highEW", w, f))
    return out


def load_qso_template() -> tuple[np.ndarray, np.ndarray]:
    d = np.loadtxt(EXT / "templates" / "qso" / "Selsing2015.dat")
    w, f = d[:, 0], d[:, 1]
    lvl = float(f[(w >= 1000) & (w <= 1040)].mean())
    wb = np.arange(300.0, w[0], 2.0)
    # Extend redward above 11000 A rest as power-law f_lambda ~ lambda^-1.5 so F184/F213 covered at all z
    wr = np.arange(w[-1] + 10.0, 30000.0, 20.0)
    fr_lvl = float(f[(w >= w[-1] - 400) & (w <= w[-1])].mean())
    fr = fr_lvl * (wr / w[-1]) ** (-1.5)
    return np.concatenate([wb, w, wr]), np.concatenate([np.full(len(wb), lvl), f, fr])


def load_stellar_templates() -> list[dict]:
    """Load SpeX M6-T9 empirical brown dwarfs, ATMO 2020 T/Y models (250-2000 K), and BT-Settl stars."""
    out = []
    p_spex = EXT / "templates" / "spex" / "picked.csv"
    if p_spex.exists():
        df = pd.read_csv(p_spex)
        for r in df[df["ok"]].itertuples():
            fp = EXT / "templates" / "spex" / r.file
            if not fp.exists():
                continue
            with fits.open(fp) as hdul:
                arr = np.asarray(hdul[0].data, dtype=float)
            w, f = arr[0] * 1e4, arr[1]
            ok = np.isfinite(w) & np.isfinite(f) & (w > 0)
            o = np.argsort(w[ok])
            out.append({
                "name": f"SpeX_{r.spex_type}_{r.file.split('.')[0]}",
                "subtype": str(r.spex_type),
                "kind": "spex_dwarf",
                "w": w[ok][o],
                "f": f[ok][o],
            })
    for sub, kind_tag in (("atmo2020", "atmo2020_ty"), ("btsettl", "btsettl_star")):
        p_csv = EXT / "templates" / sub / "picked.csv"
        if not p_csv.exists():
            continue
        df = pd.read_csv(p_csv)
        for r in df[df["ok"]].itertuples():
            npy = EXT / "templates" / sub / (r.file[:-4] + "_R600.npy")
            txt = EXT / "templates" / sub / r.file
            if npy.exists():
                arr = np.load(npy)
                w, f = arr[0], arr[1]
            elif txt.exists():
                d = np.loadtxt(txt, comments="#", usecols=(0, 1))
                w, f = d[:, 0], d[:, 1]
            else:
                continue
            out.append({
                "name": f"{sub.upper()}_T{int(r.teff)}_g{r.logg:.1f}",
                "subtype": f"T{int(r.teff)}K",
                "kind": kind_tag,
                "teff": int(r.teff),
                "w": w,
                "f": f,
            })
    # Add dusty reddened stars (A_V = 2, 4, 6, 8)
    bt_list = [t for t in out if t["kind"] == "btsettl_star" and t.get("teff") in (2600, 3200, 3800, 5000)]
    for t in bt_list:
        for av in (2.0, 4.0, 6.0, 8.0):
            f_red = t["f"] * (10.0 ** (-0.4 * av * calzetti_k_over_rv(t["w"])))
            out.append({
                "name": f"{t['name']}_AV{int(av)}",
                "subtype": f"RedStar_AV{int(av)}",
                "kind": "reddened_star",
                "w": t["w"],
                "f": f_red,
            })
    return out


def build_sed_grids(filters: list[str], zgrid: np.ndarray | None = None) -> dict:
    """Build or load cached synthetic f_nu grids for:
      - EAZY 12 FSPS + Erb2010 templates (z = 0.05..14.0)
      - Extra heavy-dusty low-z templates (EAZY 1, 6, 7, 9 attenuated by A_V = 2, 4, 6 at z <= 6)
      - Quiescent subset (EAZY 04, 05, 06: D4000 >= 1.80, negligible [OIII] emission)
      - Quasar composite (Selsing+16)
      - M/L/T/Y dwarfs and reddened stars
    """
    if zgrid is None:
        zgrid = np.round(
            np.concatenate([
                np.arange(0.05, 5.50, 0.05),
                np.arange(5.50, 14.05, 0.05),
            ]),
            3,
        )
    cache_dir = WORK / "sed_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    key = hashlib.md5(("|".join(filters) + f"|nz={len(zgrid)}|v1").encode()).hexdigest()[:12]
    cp = cache_dir / f"sed_grid_{key}.npz"
    if cp.exists():
        d = np.load(cp, allow_pickle=True)
        return {k: d[k] for k in d.files}

    eazy = load_eazy_templates()  # 13 templates (12 EAZY + Erb2010)
    # Also construct explicit heavy-dust low-z templates (A_V = 2, 4, 6 on templates 0, 5, 6, 8)
    dusty_extra = []
    for base_idx in (0, 5, 6, 8):
        nm, w0, f0 = eazy[base_idx]
        for av in (2.0, 4.0, 6.0):
            f_att = f0 * (10.0 ** (-0.4 * av * calzetti_k_over_rv(w0)))
            dusty_extra.append((f"{nm}_AV{int(av)}", w0, f_att))

    all_gal = eazy + dusty_extra
    gal_names = [x[0] for x in all_gal]
    n_base = len(eazy)  # first 13 templates used at all z; dusty_extra used in low-z dusty interloper tests
    wq, fq = load_qso_template()

    nf = len(filters)
    nz = len(zgrid)
    nt = len(all_gal)
    G = np.zeros((nz, nt, nf), dtype=np.float64)
    Q = np.zeros((nz, nf), dtype=np.float64)

    for iz, z in enumerate(zgrid):
        for it, (_, w, f) in enumerate(all_gal):
            wo = w * (1.0 + z)
            keep = (wo >= 2500.0) & (wo <= 70000.0)
            fo = f[keep] * igm_trans(float(z), wo[keep])
            for jf, fn in enumerate(filters):
                G[iz, it, jf] = synth_fnu(wo[keep], fo, fn)
        wo_q = wq * (1.0 + z)
        kq = (wo_q >= 2500.0) & (wo_q <= 70000.0)
        fo_q = fq[kq] * igm_trans(float(z), wo_q[kq])
        for jf, fn in enumerate(filters):
            Q[iz, jf] = synth_fnu(wo_q[kq], fo_q, fn)

    stars = load_stellar_templates()
    star_names = np.array([s["name"] for s in stars], dtype=object)
    star_kinds = np.array([s["kind"] for s in stars], dtype=object)
    star_subtypes = np.array([s["subtype"] for s in stars], dtype=object)
    SF = np.zeros((len(stars), nf), dtype=np.float64)
    for ist, s in enumerate(stars):
        for jf, fn in enumerate(filters):
            SF[ist, jf] = synth_fnu(s["w"], s["f"], fn)

    out = {
        "zgrid": zgrid,
        "filters": np.array(filters, dtype=object),
        "gal_names": np.array(gal_names, dtype=object),
        "n_base": np.array(n_base),
        "G": G,
        "Q": Q,
        "star_names": star_names,
        "star_kinds": star_kinds,
        "star_subtypes": star_subtypes,
        "SF": SF,
    }
    np.savez_compressed(cp, **out)
    return out


def fit_sed_all_models(
    filters: list[str],
    flux_nJy: np.ndarray,
    err_nJy: np.ndarray,
    sys_frac: float = 0.08,
) -> dict:
    """Quantitative chi-square comparison across:
      1. High-z Lyman-break galaxy (z >= 8.0, non-negative combination of EAZY + Erb2010 templates + Inoue14 IGM)
      2. Intermediate-z (6.0 <= z < 8.0) galaxy
      3. Low-z dusty / Balmer-break galaxy (z < 6.0, including explicit A_V = 0..6 dusty templates!)
      4. Quiescent massive galaxy (2.3 <= z <= 5.2, quiescent low-sSFR templates EAZY_04, EAZY_05, EAZY_06 ONLY)
      5. Dusty starburst / star-forming galaxy at any z < 6 (excluding pure quiescent templates, or A_V >= 2 templates)
      6. M/L/T/Y ultracool brown dwarf & reddened star templates
      7. High-z quasar composite
    """
    grids = build_sed_grids(filters)
    zg = grids["zgrid"]
    G = grids["G"]
    Q = grids["Q"]
    n_base = int(grids["n_base"])
    SF = grids["SF"]
    s_names = list(grids["star_names"])
    s_kinds = list(grids["star_kinds"])
    s_sub = list(grids["star_subtypes"])

    fl = np.asarray(flux_nJy, dtype=float)
    er = np.asarray(err_nJy, dtype=float)
    ok = np.isfinite(fl) & np.isfinite(er) & (er > 0)
    nb = int(ok.sum())
    if nb < 3:
        return {"nband": nb, "valid": False}

    eff_e = np.sqrt(er ** 2 + (sys_frac * np.clip(fl, 0.0, None)) ** 2)
    f_ok = fl[ok]
    e_ok = eff_e[ok]

    nz = len(zg)
    chi2_gal_base = np.full(nz, np.inf)
    chi2_gal_full_dusty = np.full(nz, np.inf)
    chi2_quiescent = np.full(nz, np.inf)
    chi2_dusty_sf = np.full(nz, np.inf)
    chi2_qso = np.full(nz, np.inf)

    coef_base = np.zeros((nz, n_base))
    coef_dusty = np.zeros((nz, G.shape[1]))
    coef_quies = np.zeros((nz, 3))  # EAZY_04, 05, 06 (indices 3, 4, 5)
    quies_idx = [3, 4, 5]
    sf_dusty_idx = [0, 1, 2, 6, 7, 8, 9, 10, 11] + list(range(n_base, G.shape[1]))

    def _nnls_chi2(mat_t_b: np.ndarray) -> tuple[float, np.ndarray]:
        if not np.isfinite(mat_t_b).all():
            good_t = np.isfinite(mat_t_b).all(axis=1)
            if not good_t.any():
                return float("inf"), np.zeros(mat_t_b.shape[0])
            sub = mat_t_b[good_t]
            A = (sub / e_ok).T
            sc = np.sqrt((A ** 2).sum(axis=0))
            sc[sc == 0] = 1.0
            c_sub, rn = nnls(A / sc, f_ok / e_ok)
            c_full = np.zeros(mat_t_b.shape[0])
            c_full[good_t] = c_sub / sc
            return float(rn ** 2), c_full
        A = (mat_t_b / e_ok).T
        sc = np.sqrt((A ** 2).sum(axis=0))
        sc[sc == 0] = 1.0
        c, rn = nnls(A / sc, f_ok / e_ok)
        return float(rn ** 2), c / sc

    for iz in range(nz):
        c2_b, cb = _nnls_chi2(G[iz, :n_base][:, ok])
        chi2_gal_base[iz] = c2_b
        coef_base[iz] = cb

        # Full template set including A_V = 2..6 dusty grids
        c2_fd, cfd = _nnls_chi2(G[iz, :][:, ok])
        chi2_gal_full_dusty[iz] = c2_fd
        coef_dusty[iz] = cfd

        # Pure quiescent templates (D4000 = 1.83..2.03, sSFR < 1e-11 yr^-1)
        c2_q, cq = _nnls_chi2(G[iz, quies_idx][:, ok])
        chi2_quiescent[iz] = c2_q
        coef_quies[iz] = cq

        # Star-forming + dusty non-quiescent templates
        c2_sf, _ = _nnls_chi2(G[iz, sf_dusty_idx][:, ok])
        chi2_dusty_sf[iz] = c2_sf

        # Quasar single template
        qm = Q[iz, ok]
        if np.isfinite(qm).all() and (qm > 0).any():
            qw = qm / e_ok
            amp = max(0.0, float((qw * (f_ok / e_ok)).sum() / max(float((qw ** 2).sum()), 1e-300)))
            chi2_qso[iz] = float(((f_ok / e_ok - amp * qw) ** 2).sum())

    # Stellar / brown dwarf templates
    cs = np.full(len(s_names), np.inf)
    s_amp = np.zeros(len(s_names))
    s_nb = np.zeros(len(s_names), dtype=int)
    for i in range(len(s_names)):
        k = ok & np.isfinite(SF[i])
        if k.sum() < max(3, nb - 2) or not (SF[i, k] > 0).any():
            continue
        qw = SF[i, k] / eff_e[k]
        amp = max(0.0, float((qw * (fl[k] / eff_e[k])).sum() / float((qw ** 2).sum())))
        cs[i] = float(((fl[k] / eff_e[k] - amp * qw) ** 2).sum())
        s_amp[i] = amp
        s_nb[i] = int(k.sum())

    # Posterior P(z) under flat z prior on base templates
    cmin = float(np.nanmin(chi2_gal_base))
    pz_raw = np.exp(-0.5 * np.clip(chi2_gal_base - cmin, 0.0, 200.0))
    dz = np.gradient(zg)
    pz = pz_raw * dz
    pz = pz / max(float(pz.sum()), 1e-300)
    cdf = np.cumsum(pz)

    z16 = float(zg[min(len(zg) - 1, int(np.searchsorted(cdf, 0.16)))])
    z50 = float(zg[min(len(zg) - 1, int(np.searchsorted(cdf, 0.50)))])
    z84 = float(zg[min(len(zg) - 1, int(np.searchsorted(cdf, 0.84)))])

    m_z8 = zg >= 8.0
    m_z85 = zg >= 8.5
    m_z10 = zg >= 10.0
    m_low6 = zg < 6.0
    m_low4 = zg <= 4.5
    m_quies_z = (zg >= 2.3) & (zg <= 5.2)
    m_verylow = zg < 2.0

    iz_best = int(np.argmin(chi2_gal_base))
    iz_hi8 = int(np.argmin(np.where(m_z8, chi2_gal_base, np.inf)))
    iz_lo6 = int(np.argmin(np.where(m_low6, chi2_gal_full_dusty, np.inf)))
    iz_lo4 = int(np.argmin(np.where(m_low4, chi2_gal_full_dusty, np.inf)))
    iz_quies = int(np.argmin(np.where(m_quies_z, chi2_quiescent, np.inf)))
    iz_vlow = int(np.argmin(np.where(m_verylow, chi2_gal_full_dusty, np.inf)))

    dwarf_mask = np.array([k in ("spex_dwarf", "atmo2020_ty") for k in s_kinds])
    cs_dwarf = np.where(dwarf_mask, cs, np.inf)
    ist_all = int(np.argmin(cs))
    ist_dw = int(np.argmin(cs_dwarf))

    return {
        "valid": True,
        "nband": nb,
        "z_best": float(zg[iz_best]),
        "chi2_best": float(chi2_gal_base[iz_best]),
        "z16": round(z16, 2),
        "z50": round(z50, 2),
        "z84": round(z84, 2),
        "z_hi8": float(zg[iz_hi8]),
        "chi2_hi8": float(chi2_gal_base[iz_hi8]),
        "p_z_gt8": float(pz[m_z8].sum()),
        "p_z_gt85": float(pz[m_z85].sum()),
        "p_z_gt10": float(pz[m_z10].sum()),
        "z_low6": float(zg[iz_lo6]),
        "chi2_low6_dusty": float(chi2_gal_full_dusty[iz_lo6]),
        "z_low4": float(zg[iz_lo4]),
        "chi2_low4_dusty": float(chi2_gal_full_dusty[iz_lo4]),
        "dchi2_low6_minus_hi8": float(chi2_gal_full_dusty[iz_lo6] - chi2_gal_base[iz_hi8]),
        "z_quies": float(zg[iz_quies]),
        "chi2_quies": float(chi2_quiescent[iz_quies]),
        "chi2_dusty_sf_at_zquies": float(np.min(chi2_dusty_sf[m_quies_z])),
        "chi2_zlt2": float(chi2_gal_full_dusty[iz_vlow]),
        "z_zlt2": float(zg[iz_vlow]),
        "p_z_2p3_5p2": float(pz[m_quies_z].sum()),
        "dwarf_best": s_names[ist_dw],
        "dwarf_subtype": s_sub[ist_dw],
        "chi2_dwarf": float(cs_dwarf[ist_dw]),
        "dchi2_dwarf_minus_hi8": float(cs_dwarf[ist_dw] - chi2_gal_base[iz_hi8]),
        "star_best": s_names[ist_all],
        "star_kind": s_kinds[ist_all],
        "chi2_star": float(cs[ist_all]),
        "star_nband": int(s_nb[ist_all]),
        "zgrid": zg,
        "chi2_z": chi2_gal_base,
        "chi2_dusty_z": chi2_gal_full_dusty,
        "chi2_quies_z": chi2_quiescent,
        "pz": pz / np.clip(dz, 1e-6, None),
        "model_best": (coef_base[iz_best][:, None] * G[iz_best, :n_base]).sum(axis=0),
        "model_hi8": (coef_base[iz_hi8][:, None] * G[iz_hi8, :n_base]).sum(axis=0),
        "model_low6": (coef_dusty[iz_lo6][:, None] * G[iz_lo6, :]).sum(axis=0),
        "model_quies": (coef_quies[iz_quies][:, None] * G[iz_quies, quies_idx]).sum(axis=0),
        "model_dwarf": s_amp[ist_dw] * SF[ist_dw],
    }
