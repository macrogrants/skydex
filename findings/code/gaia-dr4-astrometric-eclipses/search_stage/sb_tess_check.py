"""Test Gaia-orbit eclipse predictions against TESS FFI light curves (TESS-SPOC, else QLP).
Usage: sb_tess_check.py RANKED.csv OUT.csv [N_TOP] [CACHE_DIR]
For each orbit: find the TIC star, list sectors (tess-point), fetch HLSP light curves by direct URL,
detrend, and box-search every predicted primary/secondary window. Also records the strongest dip
anywhere (blind) and the strongest bump (control)."""
import sys, os, io, time, warnings, urllib.request, urllib.error, concurrent.futures as cf
import numpy as np, pandas as pd, requests
from astropy.io import fits
warnings.filterwarnings("ignore")
from tess_stars2px import tess_stars2px_function_entry as stars2px

RANK, OUT = sys.argv[1], sys.argv[2]
NTOP = int(sys.argv[3]) if len(sys.argv) > 3 else 500
CACHE = sys.argv[4] if len(sys.argv) > 4 else "tess_cache"
os.makedirs(CACHE, exist_ok=True)

def tic_lookup(ra, dec, gid, gmag):
    # VizieR (CfA mirror) TIC v8.2 cone: ~2 s, vs 17-60 s for MAST Catalogs on 2026-12-11
    from astroquery.vizier import Vizier
    from astropy.coordinates import SkyCoord
    import astropy.units as u
    V = Vizier(columns=["TIC", "GAIA", "Tmag", "Rcont", "_r"], row_limit=-1, vizier_server="vizier.cfa.harvard.edu", timeout=90)
    c = None
    for k in range(4):
        try:
            r = V.query_region(SkyCoord(ra, dec, unit="deg"), radius=5 * u.arcsec, catalog="IV/39/tic82")
            c = r[0].to_pandas() if len(r) else pd.DataFrame(columns=["TIC", "GAIA", "Tmag", "Rcont", "_r"]); break
        except Exception:
            time.sleep(5 + 10 * k)
    if c is None or not len(c): return None, np.nan, np.nan
    c["GAIA"] = pd.to_numeric(c["GAIA"], errors="coerce")
    m = c[c.GAIA == gid]
    if not len(m):
        c = c[np.abs(c.Tmag - (gmag - 0.5)) < 1.5]
        if not len(c): return None, np.nan, np.nan
        m = c.sort_values("_r")
    r = m.iloc[0]
    return int(r.TIC), float(r.Tmag), float(r.Rcont) if np.isfinite(r.Rcont) else np.nan

def tic_path(tic):
    s = f"{tic:016d}"
    return s[0:4], s[4:8], s[8:12], s[12:16]

def urls(tic, sec):
    a, b, c, d = tic_path(tic)
    spoc = f"https://archive.stsci.edu/hlsps/tess-spoc/s{sec:04d}/target/{a}/{b}/{c}/{d}/hlsp_tess-spoc_tess_phot_{tic:016d}-s{sec:04d}_tess_v1_lc.fits"
    qlp = f"https://archive.stsci.edu/hlsps/qlp/s{sec:04d}/{a}/{b}/{c}/{d}/hlsp_qlp_tess_ffi_s{sec:04d}-{tic:016d}_tess_v01_llc.fits"
    return [("spoc", spoc), ("qlp", qlp)]

def fetch(tic, sec):
    for kind, u in urls(tic, sec):
        fn = os.path.join(CACHE, f"tic{tic}_s{sec:03d}_{kind}.fits")
        miss = fn + ".404"
        if os.path.exists(fn) and os.path.getsize(fn) > 0: return kind, fn
        if os.path.exists(miss): continue
        for k in range(3):
            try:
                rq = requests.get(u, timeout=(20, 120))
                if rq.status_code == 404: open(miss, "w").close(); break
                rq.raise_for_status()
                open(fn + ".part", "wb").write(rq.content); os.rename(fn + ".part", fn); return kind, fn
            except Exception:
                time.sleep(3 + 5 * k)
    return None, None

def load(kind, fn):
    with fits.open(fn) as h:
        d = h[1].data
        t = np.array(d["TIME"], float)
        f = np.array(d["PDCSAP_FLUX" if kind == "spoc" else "SAP_FLUX"], float)
        q = np.array(d["QUALITY"])
    ok = np.isfinite(t) & np.isfinite(f) & (q == 0)
    t, f = t[ok], f[ok]
    if len(t) < 100: return None
    return t, f / np.nanmedian(f)

def detrend(t, f, win):
    # running median approximated on a grid (win/10 spacing), interpolated back
    step = win / 10
    g = np.arange(t[0], t[-1] + step, step)
    j0 = np.searchsorted(t, g - win / 2); j1 = np.searchsorted(t, g + win / 2)
    med = np.array([np.median(f[a:b]) if b - a > 5 else np.nan for a, b in zip(j0, j1)])
    ok = np.isfinite(med)
    if ok.sum() < 2: return f / np.median(f) - 1
    return f / np.interp(t, g[ok], med[ok]) - 1

def box_series(t, r, w, step):
    cs = np.arange(t[0] + w / 2, t[-1] - w / 2, step)
    j0 = np.searchsorted(t, cs - w / 2); j1 = np.searchsorted(t, cs + w / 2)
    c = np.concatenate([[0], np.cumsum(r)]); n = j1 - j0
    m = np.where(n > 0, (c[j1] - c[j0]) / np.maximum(n, 1), np.nan)
    return cs, m, n

def check(row):
    res = dict(source_id=row.source_id)
    tic, tmag, contr = tic_lookup(row.ra, row.dec, row.source_id, row.phot_g_mean_mag)
    res.update(tic=tic, tmag=tmag, contratio=contr)
    if tic is None: res["status"] = "no_tic"; return res
    try:
        secs = sorted(set(int(s) for s in stars2px(int(tic), row.ra, row.dec)[3]))
    except Exception:
        secs = []
    lcs = []
    for s in secs:
        kind, fn = fetch(tic, s)
        if fn is None: continue
        try:
            lc = load(kind, fn)
        except Exception:
            lc = None
        if lc: lcs.append((s, kind) + lc)
    res["sectors"] = ";".join(f"{s}{k[0]}" for s, k, *_ in lcs)
    if not lcs: res["status"] = "no_lc"; return res
    T = max(min(np.nanmax([row.T_p, row.T_s]), 2.0), 0.04)
    win = max(1.0, 5 * T)
    # per-sector box series; z from the empirical scatter of the box series (absorbs red noise)
    segs = []
    zd = zb = 0.0; npts = 0
    for s, kind, t, f in lcs:
        r = detrend(t, f, win)
        dt = np.median(np.diff(t)); npts += len(t)
        series = []
        for w in sorted(set([max(T, 3 * dt) * k for k in (0.5, 1.0)])):
            cs, m, n = box_series(t, r, w, max(dt, w / 8))
            good = n >= max(3, 0.6 * w / dt)
            if good.sum() < 20: continue
            mm = m[good]; sc = 1.4826 * np.median(np.abs(mm - np.median(mm)))
            z = np.where(good, -(m - np.median(mm)) / sc, np.nan)
            series.append((cs, m, z))
            zd = max(zd, np.nanmax(z)); zb = max(zb, np.nanmax(-z))
        segs.append((s, t, dt, series))
    res.update(z_dip_any=zd, z_bump_any=zb, n_pts=npts)
    # predicted windows
    P = row.period
    sP = row.period_error if np.isfinite(row.period_error) else 1e-3 * P
    sT0 = row.t_periastron_error if np.isfinite(row.t_periastron_error) else 0.05 * P
    sw = np.radians(row.arg_periastron_error) if np.isfinite(row.arg_periastron_error) else 0.1
    e = row.eccentricity if np.isfinite(row.eccentricity) else 0
    hits = []
    for tag in ("p", "s"):
        t0 = row[f"t0_{tag}"]
        for s, t, dt, series in segs:
            for nn in range(int(np.floor((t[0] - t0) / P)) - 1, int(np.ceil((t[-1] - t0) / P)) + 2):
                tc = t0 + nn * P
                st = np.sqrt(sT0 ** 2 + (abs(tc - 936.875 - row.t_periastron) / P * sP) ** 2 + (P / (2 * np.pi) * (1 + e) ** 2 * sw) ** 2)
                hw = min(max(3 * st, 0.3), P / 4) + T / 2
                if not np.any(np.abs(t - tc) < hw): continue
                cov = np.mean([np.any(np.abs(t - x) < 0.5 * dt + 0.02) for x in np.linspace(tc - hw, tc + hw, 25)])
                bz, bt, bd = 0, np.nan, np.nan
                for cs, m, z in series:
                    k = (np.abs(cs - tc) < hw) & np.isfinite(z)
                    if k.any():
                        i = np.flatnonzero(k)[np.argmax(z[k])]
                        if z[i] > bz: bz, bt, bd = z[i], cs[i], -m[i]
                hits.append(dict(tag=tag, n=nn, sec=s, tc=tc, hw=hw, covf=cov, z=bz, t=bt, depth=bd))
    h = pd.DataFrame(hits)
    if len(h):
        res["n_win"] = len(h); res["n_win_good"] = int((h.covf > 0.6).sum())
        for tag in ("p", "s"):
            hh = h[h.tag == tag]
            res[f"n6_{tag}"] = int((hh.z > 6).sum())
            if len(hh):
                b = hh.loc[hh.z.idxmax()]
                res[f"zmax_{tag}"] = b.z; res[f"tbest_{tag}"] = b.t; res[f"depth_{tag}"] = b.depth; res[f"off_{tag}"] = b.t - b.tc
        res["hits"] = ";".join(f"{x.tag}{x.n}:{x.z:.1f}@{x.t:.3f}" for x in h.itertuples() if x.z > 5)
        for tag in ("p", "s"):
            hh = h[(h.tag == tag) & (h.z > 6)]
            res[f"offstd_{tag}"] = float(np.std(hh.t - hh.tc)) if len(hh) > 1 else np.nan
    res["status"] = "ok"
    return res

if __name__ == "__main__":
    rk = pd.read_csv(RANK).head(NTOP)
    done = set()
    if os.path.exists(OUT):
        done = set(pd.read_csv(OUT).source_id)
    rows = [r for _, r in rk.iterrows() if r.source_id not in done]
    print(len(rows), "to check", flush=True)
    out = []
    with cf.ThreadPoolExecutor(8) as ex:
        futs = {ex.submit(check, r): r.source_id for r in rows}
        for i, fu in enumerate(cf.as_completed(futs)):
            try: out.append(fu.result())
            except Exception as e: out.append(dict(source_id=futs[fu], status="err " + repr(e)[:80]))
            if (i + 1) % 25 == 0 or i + 1 == len(rows):
                df = pd.DataFrame(out)
                if os.path.exists(OUT): df = pd.concat([pd.read_csv(OUT), df], ignore_index=True).drop_duplicates("source_id", keep="last")
                df.to_csv(OUT, index=False); out = []
                print(i + 1, "done", flush=True)
