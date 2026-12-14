import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
"""Finalist diagnostics (frozen RULES): lmcvar/bycatch overlap flags, date-A
fixed-frequency test, program-1006 colours + F146 epoch test (diagnostics;
cannot create/rescue a headline row)."""
import sys, warnings, datetime
sys.path.insert(0, "code/muse_lmcebls"); sys.path.insert(0, "code/lmc")
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import blslib2 as B
from common2 import *

fin = pd.read_csv(os.path.join(W, "finalists_E.csv"))
ep = fin[fin.Epass].sort_values(["dchi2", "sid"], ascending=[False, True]).head(20) if len(fin) else fin
if len(ep) == 0:
    ep = fin.sort_values(["dchi2", "sid"], ascending=[False, True]).head(20) if len(fin) else fin
print("diag set", len(ep), flush=True)

def sep_arcsec(ra1, dec1, ra2, dec2):
    ra1, dec1, ra2, dec2 = map(np.radians, (ra1, dec1, ra2, dec2))
    a = np.sin((dec2 - dec1) / 2) ** 2 + np.cos(dec1) * np.cos(dec2) * np.sin((ra2 - ra1) / 2) ** 2
    return np.degrees(2 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))) * 3600

# --- overlap flags
catfiles = {
    "lmcvar_EA": os.path.join(ROOT, "work", "lmcvar", "catalogue", "periodic_ea.csv"),
    "lmcvar_EW": os.path.join(ROOT, "work", "lmcvar", "catalogue", "periodic_ew.csv"),
    "lmcvar_eclipse_events": os.path.join(ROOT, "work", "lmcvar", "catalogue", "eclipse_events.csv"),
    "lmc_bycatch_eclipses": os.path.join(ROOT, "work", "lmc", "results", "bycatch_eclipses.csv"),
}
cats = {}
for k, fn in catfiles.items():
    try:
        d = pd.read_csv(fn); cats[k] = d
        print(k, len(d), list(d.columns)[:8], flush=True)
    except Exception as e:
        print(k, "UNAVAILABLE", repr(e)[:120], flush=True)
ov_rows = []
# lmcebsat (PR1346) matched OGLE-ECL table: exact (det,sid) or <=2arcsec flag
ebsat = None
try:
    ebsat = pd.read_csv(os.path.join(ROOT, "work", "muse_lmcebsat", "matched_ECL_all.csv"))
    print("lmcebsat matched", len(ebsat), flush=True)
except Exception as e:
    print("lmcebsat table unavailable", repr(e)[:120], flush=True)
for rec in ep.itertuples():
    flags = []
    if ebsat is not None and len(ebsat):
        m = ebsat[(ebsat.det.astype(str) == str(rec.det)) & (ebsat.sid.astype(int) == int(rec.sid))]
        if len(m):
            r0 = m.iloc[0]
            flags.append(f"OVERLAP-OGLE-ECL-LMCEBSAT (det,sid) name={r0.get('name','')} P={r0.get('P','')} depth1={r0.get('depth1','')} depth2={r0.get('depth2','')}")
        else:
            s = sep_arcsec(float(rec.ra), float(rec.dec), ebsat.ra.values.astype(float), ebsat.dec.values.astype(float))
            j = int(np.argmin(s))
            if s[j] <= 2.0:
                flags.append(f"OVERLAP-OGLE-ECL-LMCEBSAT sep={s[j]:.2f} name={ebsat.name.values[j]} P={ebsat.P.values[j] if 'P' in ebsat else ''}")
    for k, d in cats.items():
        rcol = "ra" if "ra" in d.columns else ("ra_deg" if "ra_deg" in d.columns else None)
        dcol = "dec" if "dec" in d.columns else ("dec_deg" if "dec_deg" in d.columns else None)
        if rcol is None: continue
        s = sep_arcsec(float(rec.ra), float(rec.dec), d[rcol].values.astype(float), d[dcol].values.astype(float))
        j = int(np.argmin(s))
        if s[j] <= 2.0:
            per = ""
            for pc in ("P_h", "period", "P_d"):
                if pc in d.columns: per = f" P={d[pc].iloc[j]}"; break
            idv = str(d.iloc[j].get("id", d.iloc[j].get("ogle_id", "")))
            flags.append(f"OVERLAP-{k} sep={s[j]:.2f} id={idv}{per}")
    ov_rows.append(dict(det=str(rec.det), sid=int(rec.sid), overlap="; ".join(flags)))
ov = pd.DataFrame(ov_rows); ov.to_csv(os.path.join(W, "overlaps.csv"), index=False)

# --- date-A diagnostic
da_rows = []
for rec in ep.itertuples():
    det = str(rec.det); sid = int(rec.sid)
    st1 = load_stars(det, 1); ra0 = float(st1.ra.values[sid]); dec0 = float(st1.dec.values[sid])
    st0 = load_stars(det, 0)
    s = sep_arcsec(ra0, dec0, st0.ra.values.astype(float), st0.dec.values.astype(float))
    j = int(np.argmin(s))
    out = dict(det=det, sid=sid, dateA_status="NO-MATCH", dateA_sid=-1, dateA_sep=np.nan,
               D1_A=np.nan, sigma_D1_A=np.nan, D2_A=np.nan, n1_A=0, n2_A=0)
    if s[j] <= 0.3 and bool(st0.searched.values[j]):
        mjd0, good0 = load_meta(det, 0); r0 = load_r(det, 0)
        Y = to_mag(np.asarray(r0[j], dtype=np.float64))
        v = good0 & np.isfinite(Y); Y = np.where(v, Y, np.nan)
        sigy = float(sigma_y(np.array([st0.sig.values[j]]))[0])
        w = np.where(v, 1.0 / sigy ** 2, 0.0)
        best = None
        for sb in range(B.NB):
            e = B.exact_single2(mjd0.astype(float), Y, w, float(rec.f_best), float(rec.q), sb / B.NB)
            if best is None or e["dchi2"] > best["dchi2"]: best = e
        out.update(dateA_status="ok", dateA_sid=int(j), dateA_sep=float(s[j]),
                   D1_A=best["D1"], sigma_D1_A=best["sigma_D1"], D2_A=best["D2"], n1_A=best["n1"], n2_A=best["n2"])
    elif s[j] <= 0.3:
        out.update(dateA_status="matched but not searched on date A", dateA_sid=int(j), dateA_sep=float(s[j]))
    da_rows.append(out)
pd.DataFrame(da_rows).to_csv(os.path.join(W, "diag_dateA.csv"), index=False)
print("dateA done", flush=True)

# --- 1006 colours (sibling lmcvar colors.parquet by det,sid)
col_rows = []
try:
    C = pd.read_parquet(os.path.join(ROOT, "work", "lmcvar", "colors.parquet"))
    ckey = {(str(d), int(s)): r for (d, s), r in zip(zip(C.det.astype(str), C.sid.astype(int)), C.itertuples())}
except Exception as e:
    ckey = {}; print("colors unavailable", repr(e)[:120], flush=True)

# --- 1006 F146 epoch test
try:
    from common import read_remote_parquet_columns
    HAVE_REMOTE = True
except Exception as e:
    HAVE_REMOTE = False; print("remote reader unavailable", repr(e)[:160], flush=True)
from astropy.time import Time
from scipy.spatial import cKDTree
K = pd.read_csv(os.path.join(ROOT, "work", "lmc", "ext", "p1006_cat_keys.csv"), dtype=dict(vis=str, exp=str, det=str))
K146 = K[K.filt == "f146"]
log6 = [datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') + "\t1006 diag start"]
for rec in ep.itertuples():
    det = str(rec.det); sid = int(rec.sid); detnum = det[3:]
    st1 = load_stars(det, 1); ra0 = float(st1.ra.values[sid]); dec0 = float(st1.dec.values[sid])
    crow = ckey.get((det, sid))
    cols = ""
    if crow is not None:
        cols = "; ".join(f"{f}={getattr(crow, 'm_' + f):.2f}(n={int(getattr(crow, 'n_' + f))})" for f in
                         ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"] if np.isfinite(getattr(crow, 'm_' + f, np.nan)))
    out = dict(det=det, sid=sid, colours_1006=cols if cols else "NOT MEASURED",
               p1006_status="NOT CHECKED (remote reader unavailable)" if not HAVE_REMOTE else "pending",
               n1006=0, D1_1006=np.nan, sigma_D1_1006=np.nan, D2_1006=np.nan, n1_1006=0, n2_1006=0, label1006="INCONCLUSIVE")
    if HAVE_REMOTE:
        sub = K146[K146.det.astype(str).str.zfill(2) == detnum]
        # comparison stars: searched date-B stars of this detector with finite mag
        sidx = np.where(st1.searched.values & np.isfinite(st1.mag.values))[0]
        cra = st1.ra.values[sidx]; cdec = st1.dec.values[sidx]; cmag = st1.mag.values[sidx].astype(float)
        tree = cKDTree(np.c_[cra * np.cos(np.radians(dec0)), cdec])
        ts = []; ms = []; es = []
        for kk in sub.itertuples():
            try:
                c, meta, _nb = read_remote_parquet_columns(str(kk.key), int(kk.size), ["ra", "dec", "psf_flux", "psf_flux_err"])
            except Exception as e:
                log6.append(f"{det} sid{sid} key {kk.key} FAIL {e!r:.120}"); continue
            fl = c["psf_flux"].astype(float); ok = np.isfinite(fl) & (fl > 0) & np.isfinite(c["ra"]) & np.isfinite(c["dec"])
            if ok.sum() < 100: continue
            catmag = 31.4 - 2.5 * np.log10(fl[ok])
            catxy = np.c_[c["ra"][ok].astype(float) * np.cos(np.radians(dec0)), c["dec"][ok].astype(float)]
            dd, jj = tree.query(catxy, distance_upper_bound=1.0 / 3600)
            m = np.isfinite(dd)
            if m.sum() < 50: continue
            zp = float(np.median(catmag[m] - cmag[jj[m]]))
            # target nearest within 1.5 arcsec
            txy = np.array([[ra0 * np.cos(np.radians(dec0)), dec0]])
            ddt, idt = cKDTree(catxy).query(txy, distance_upper_bound=1.5 / 3600)
            if not np.isfinite(ddt[0]): continue
            i0 = int(idt[0])
            try:
                tt = Time(meta.get("roman.meta.exposure.start_time", "")).mjd + 0.5 * float(meta.get("roman.meta.exposure.exposure_time", 66.0)) / 86400.0
            except Exception:
                continue
            ts.append(float(tt)); ms.append(float(catmag[i0] - zp))
            fe = float(c["psf_flux_err"][ok][i0]); es.append(float(1.0857 * fe / fl[ok][i0]))
        if len(ts) >= 8:
            tarr = np.array(ts); marr = np.array(ms); earr = np.sqrt(np.array(es) ** 2 + 0.01 ** 2)
            y = marr - np.median(marr); w = 1.0 / earr ** 2
            best = None
            for sb in range(B.NB):
                e = B.exact_single2(tarr, y, w, float(rec.f_best), float(rec.q), sb / B.NB)
                if best is None or e["dchi2"] > best["dchi2"]: best = e
            lab = "INCONCLUSIVE"
            if best["D1"] > 0.10 and best["D1"] / best["sigma_D1"] >= 3: lab = "CONFIRMS"
            elif best["D1"] < 0 and best["D1"] / best["sigma_D1"] <= -2: lab = "CONTRADICTS"
            out.update(p1006_status="ok", n1006=len(ts), D1_1006=best["D1"], sigma_D1_1006=best["sigma_D1"],
                       D2_1006=best["D2"], n1_1006=best["n1"], n2_1006=best["n2"], label1006=lab)
        else:
            out.update(p1006_status=f"only {len(ts)} matched 1006 F146 epochs (need >=8)")
    col_rows.append(out)
    log6.append(f"{det} sid{sid} {out['p1006_status']} {out['label1006']}")
    print(out, flush=True)
pd.DataFrame(col_rows).to_csv(os.path.join(W, "diag_1006.csv"), index=False)
open(os.path.join(W, "diag_1006.log"), "w").write("\n".join(log6))
print("DONE05b")
