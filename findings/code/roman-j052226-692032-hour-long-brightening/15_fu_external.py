#!/usr/bin/env python
"""Follow-up step 15 (task 2): external catalogues at the follow-up positions.

Read-only cone queries (generic User-Agent, coordinates only) of
  VMC DR7 (ESO catalogue TAP: PSF source table, aperture source table with epochs, proper-motion table),
  SMASH DR2, DELVE DR2, NSC DR2, DES DR2 (NOIRLab Data Lab TAP), SAGE IRAC catalogue + archive, CatWISE2020,
  unWISE (IRSA TAP), Hubble Source Catalog v3 + MAST CAOM footprint search (HST, JWST), Gaia DR3 (ESA TAP).

For each catalogue: all rows within 60 arcsec are fetched (proof of coverage: a failed query or zero rows in
the wide cone is recorded and is NOT a non-detection); the catalogue is registered locally onto the Roman
1018 date-B reference positions with the stars in common (median offset, scatter); the nearest catalogue
source to the target in that frame is reported with the chance-alignment expectation from the local source
density; a bright isolated Roman star within 45 arcsec is the positive control of the same query path.

Outputs (work/lmc/followup/): ext_{name}_{cat}.csv (rows within 60 arcsec with offsets in the Roman frame),
ext_summary.csv, ext_querylog.csv, ext_mast_{name}.csv
"""
import os, sys, io, json, time, re, argparse, datetime, warnings
import numpy as np, pandas as pd, requests
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from scipy.spatial import cKDTree

FU = os.path.join(WORK, "followup"); SEARCH = os.path.join(WORK, "search")
RULES = json.load(open(os.path.join(os.path.dirname(__file__), "followup_rules.json")))
H = {"User-Agent": "python-requests"}
R_WIDE = 60.0
TAP = dict(eso="https://archive.eso.org/tap_cat/sync", noirlab="https://datalab.noirlab.edu/tap/sync", irsa="https://irsa.ipac.caltech.edu/TAP/sync",
           gaia="https://gea.esac.esa.int/tap-server/tap/sync")
# name, service, table, ra column, dec column
CATS = [("vmc_psf", "eso", "safcat.vmc_dr7_yjks_psfSrc_V5", "RA2000", "DEC2000"),
        ("vmc_src", "eso", "safcat.vmc_dr7_ksjy_V6", "RA2000", "DEC2000"),
        ("vmc_pm", "eso", "safcat.vmc_dr7_yjks_pm_V1", "RA2000", "DEC2000"),
        ("smash_dr2", "noirlab", "smash_dr2.object", "ra", "dec"),
        ("delve_dr2", "noirlab", "delve_dr2.objects", "ra", "dec"),
        ("nsc_dr2", "noirlab", "nsc_dr2.object", "ra", "dec"),
        ("des_dr2", "noirlab", "des_dr2.main", "ra", "dec"),
        ("sage_cat", "irsa", "sagecatiracv2", "ra", "dec"),
        ("sage_arc", "irsa", "sagearciracv2", "ra", "dec"),
        ("catwise", "irsa", "catwise_2020", "ra", "dec"),
        ("unwise", "irsa", "unwise_2019", "ra", "dec"),
        ("gaia_dr3", "gaia", "gaiadr3.gaia_source", "ra", "dec")]
LOG = []


def tap(service, q, timeout=150, tries=2):
    err = ""
    for k in range(tries):
        t0 = time.time()
        try:
            r = requests.post(TAP[service], data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=H, timeout=timeout)
            if r.status_code == 200 and not r.text.lstrip().startswith("<"):
                return pd.read_csv(io.StringIO(r.text)), "ok"
            err = f"HTTP {r.status_code}: " + r.text[:160].replace("\n", " ")
        except Exception as e:
            err = repr(e)[:160]
        time.sleep(3)
    return None, "FAILED " + err


def cone(cat, ra, dec, radius):
    name, service, table, rc, dc = cat
    q = f"SELECT * FROM {table} WHERE CONTAINS(POINT('ICRS',{rc},{dc}),CIRCLE('ICRS',{ra:.6f},{dec:.6f},{radius / 3600:.6f}))=1"
    if service == "noirlab":            # the Data Lab TAP rejects POINT('ICRS',...); it accepts the q3c function
        q = f"SELECT * FROM {table} WHERE q3c_radial_query({rc},{dc},{ra:.6f},{dec:.6f},{radius / 3600:.6f})"
    T, status = tap(service, q)
    LOG.append(dict(utc=datetime.datetime.utcnow().isoformat(timespec="seconds"), cat=name, service=TAP[service], table=table, ra=round(ra, 5), dec=round(dec, 5), radius_arcsec=radius,
                    status=status, nrows=None if T is None else len(T)))
    return T, status


def roman_frame(T):
    st = pd.read_parquet(os.path.join(SEARCH, f"{T['det']}_d1_stars.parquet"))
    c = np.cos(np.radians(T["dec"])); st = st.assign(xi=(st.ra - T["ra"]) * c * 3600, eta=(st.dec - T["dec"]) * 3600)
    st["r"] = np.hypot(st.xi, st.eta)
    return st[st.r < R_WIDE + 5].reset_index(drop=True)


def register(C, rc, dc, T, st, rmatch=0.5, maglim=21.0):
    """Offsets of catalogue rows from the target (arcsec) in the Roman frame: catalogue minus median offset of common stars."""
    c = np.cos(np.radians(T["dec"])); xi = (C[rc].values - T["ra"]) * c * 3600; eta = (C[dc].values - T["dec"]) * 3600
    b = st[st.mag < maglim]; out = dict(n_common=0, off_xi=0.0, off_eta=0.0, rms_xi=np.nan, rms_eta=np.nan)
    if len(b) >= 3 and len(C) >= 3:
        tr = cKDTree(np.c_[xi, eta]); off = np.zeros(2)
        for it, rm in enumerate((1.0, rmatch, rmatch)):
            d, j = tr.query(np.c_[b.xi + off[0], b.eta + off[1]]); g = d < rm
            # mutual nearest neighbours only
            tb = cKDTree(np.c_[b.xi + off[0], b.eta + off[1]]); d2, i2 = tb.query(np.c_[xi[j[g]], eta[j[g]]]); g2 = np.where(g)[0][i2 == np.where(g)[0]] if g.sum() else []
            if len(g2) < 3: break
            dx = xi[j[g2]] - b.xi.values[g2]; dy = eta[j[g2]] - b.eta.values[g2]; off = np.array([np.median(dx), np.median(dy)])
            out = dict(n_common=int(len(g2)), off_xi=float(off[0]), off_eta=float(off[1]), rms_xi=float(1.4826 * np.median(np.abs(dx - off[0]))), rms_eta=float(1.4826 * np.median(np.abs(dy - off[1]))))
    C = C.assign(xi_r=xi - out["off_xi"], eta_r=eta - out["off_eta"]); C["r_r"] = np.hypot(C.xi_r, C.eta_r)
    return C, out


def mast_footprints(ra, dec, radius_deg=0.02):
    req = dict(service="Mast.Caom.Cone", params=dict(ra=ra, dec=dec, radius=radius_deg), format="json", pagesize=5000, page=1, removenullcolumns=True)
    try:
        r = requests.post("https://mast.stsci.edu/api/v0/invoke", data={"request": json.dumps(req)}, headers=H, timeout=180)
        if r.status_code != 200: return None, f"FAILED HTTP {r.status_code}"
        return pd.DataFrame(r.json().get("data", [])), "ok"
    except Exception as e:
        return None, "FAILED " + repr(e)[:160]


def in_region(s, ra, dec):
    """Point-in-polygon / circle test of a CAOM s_region string."""
    if not isinstance(s, str): return False
    c = np.cos(np.radians(dec)); ok = False
    for kind, body in re.findall(r"(POLYGON|CIRCLE)\s+(?:ICRS\s+)?([-+0-9.eE\s]+)", s.upper()):
        v = [float(x) for x in body.split()]
        if kind == "CIRCLE" and len(v) >= 3:
            ok |= np.hypot((v[0] - ra) * c, v[1] - dec) < v[2]
        elif kind == "POLYGON" and len(v) >= 6:
            P = np.array(v[:len(v) // 2 * 2]).reshape(-1, 2); x = (P[:, 0] - ra) * c; y = P[:, 1] - dec; n = len(x); inside = False
            for i in range(n):
                j = (i + 1) % n
                if (y[i] > 0) != (y[j] > 0) and (0 < (x[j] - x[i]) * (0 - y[i]) / (y[j] - y[i]) + x[i]): inside = not inside
            ok |= inside
    return bool(ok)


def hsc(ra, dec, radius_deg):
    try:
        r = requests.get("https://catalogs.mast.stsci.edu/api/v0.1/hsc/v3/summary.json", params=dict(ra=ra, dec=dec, radius=radius_deg, pagesize=5000), headers=H, timeout=120)
        if r.status_code != 200: return None, f"FAILED HTTP {r.status_code}"
        j = r.json(); return pd.DataFrame(j.get("data", [])), "ok"
    except Exception as e:
        return None, "FAILED " + repr(e)[:160]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--names", default="c46793,c8186,c11128"); ap.add_argument("--cats", default="", help="comma list: only these catalogues (results merged into ext_summary.csv)"); a = ap.parse_args()
    rows = []
    if a.cats: CATS[:] = [c for c in CATS if c[0] in a.cats.split(",")]
    # control of the two MAST query paths at a position with known HST coverage (SN 1987A)
    skip_mast = bool(a.cats) and "hsc_v3" not in a.cats and "mast_caom" not in a.cats
    Hc, s1 = (None, "skipped") if skip_mast else hsc(83.86675, -69.26974, 0.003); Mc, s2 = (None, "skipped") if skip_mast else mast_footprints(83.86675, -69.26974, 0.005)
    ctrl_hsc = dict(status=s1, n=None if Hc is None else len(Hc)); ctrl_mast = dict(status=s2, n_hst=None if Mc is None else int((Mc.get("obs_collection", pd.Series(dtype=str)) == "HST").sum()))
    print("query-path controls at SN 1987A: HSC", ctrl_hsc, "; MAST CAOM", ctrl_mast, flush=True)
    for name in a.names.split(","):
        T = RULES["targets"][name]; st = roman_frame(T)
        tmag = float(st.loc[st.sid == T["sid"], "mag"].iloc[0])
        pc = st[(st.r < 45) & (st.r > 3) & (st.mag > 16.5) & (st.mag < 18.5)].sort_values("nn", ascending=False)
        pc = pc.iloc[0] if len(pc) else st[(st.r > 3) & (st.r < 45)].sort_values("mag").iloc[0]
        print(f"== {name}: F146 {tmag:.2f}; positive-control star sid {int(pc.sid)} F146 {pc.mag:.2f} at ({pc.xi:.1f}, {pc.eta:.1f}) arcsec, nn {pc.nn:.2f}", flush=True)
        for cat in CATS:
            C, status = cone(cat, T["ra"], T["dec"], R_WIDE)
            row = dict(name=name, cat=cat[0], status=status, n_wide=None if C is None else len(C))
            if C is not None and len(C):
                C, reg = register(C, cat[3], cat[4], T, st); row.update(reg)
                C.to_csv(os.path.join(FU, f"ext_{name}_{cat[0]}.csv"), index=False)
                dens = len(C) / (np.pi * R_WIDE ** 2); k = int(np.argmin(C.r_r.values)); row.update(density_per_arcsec2=dens, nearest_arcsec=float(C.r_r.values[k]),
                    chance_within_nearest=float(1 - np.exp(-dens * np.pi * C.r_r.values[k] ** 2)), n_within_0p5=int((C.r_r < 0.5).sum()), n_within_1=int((C.r_r < 1.0).sum()))
                dpc = np.hypot(C.xi_r - pc.xi, C.eta_r - pc.eta); row.update(control_nearest_arcsec=float(dpc.min()), control_recovered=bool(dpc.min() < 0.3))
            rows.append(row); print("  ", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in row.items() if k != "name"}, flush=True)
        if a.cats and "hsc_v3" not in a.cats and "mast_caom" not in a.cats: continue
        # Hubble Source Catalog and MAST footprints
        Hs, s1 = hsc(T["ra"], T["dec"], 0.02)
        row = dict(name=name, cat="hsc_v3", status=s1 + f" (control query: {ctrl_hsc})", n_wide=None if Hs is None else len(Hs))
        if Hs is not None and len(Hs):
            Hs.columns = [c.lower() for c in Hs.columns]; rc = "matchra" if "matchra" in Hs.columns else "ra"; dc = "matchdec" if "matchdec" in Hs.columns else "dec"
            Hs, reg = register(Hs, rc, dc, T, st); row.update(reg); Hs.to_csv(os.path.join(FU, f"ext_{name}_hsc_v3.csv"), index=False)
            row.update(nearest_arcsec=float(Hs.r_r.min()), n_within_0p5=int((Hs.r_r < 0.5).sum()), n_within_1=int((Hs.r_r < 1.0).sum()))
        rows.append(row); print("  ", row, flush=True)
        M, s2 = mast_footprints(T["ra"], T["dec"], 0.02)
        row = dict(name=name, cat="mast_caom", status=s2 + f" (control query: {ctrl_mast})", n_wide=None if M is None else len(M))
        if M is not None and len(M):
            M["covers"] = [in_region(s, T["ra"], T["dec"]) for s in M.get("s_region", [None] * len(M))]
            keep = [c for c in ("obs_collection", "instrument_name", "filters", "target_name", "obs_id", "t_min", "t_max", "t_exptime", "dataproduct_type", "calib_level", "proposal_id", "s_ra", "s_dec", "covers") if c in M.columns]
            M[keep].to_csv(os.path.join(FU, f"ext_mast_{name}.csv"), index=False)
            cov = M[M.covers & (M.get("dataproduct_type", "image") == "image")] if "dataproduct_type" in M.columns else M[M.covers]
            row["covering"] = "; ".join(f"{k}: {v}" for k, v in cov.obs_collection.value_counts().items())
            row["covering_hst_jwst"] = int(cov.obs_collection.isin(["HST", "JWST", "HLA"]).sum())
        rows.append(row); print("  ", row, flush=True)
    R = pd.DataFrame(rows); Lg = pd.DataFrame(LOG); fs, fl = os.path.join(FU, "ext_summary.csv"), os.path.join(FU, "ext_querylog.csv")
    if a.cats and os.path.exists(fs):
        old = pd.read_csv(fs); key = set(zip(R.name, R.cat)); old = old[[(n, c) not in key for n, c in zip(old.name, old.cat)]]; R = pd.concat([old, R], ignore_index=True)
        if os.path.exists(fl): Lg = pd.concat([pd.read_csv(fl), Lg], ignore_index=True)
    R.to_csv(fs, index=False); Lg.to_csv(fl, index=False)
