"""Slow-moving bodies in public Roman Space Telescope data (per-exposure L4 source catalogues).

Standalone reproduction script for the Skydex entry roman-1020-kbo-candidates.
    pip install numpy scipy astropy requests pyarrow asdf lz4
    python3 roman_kbo_search.py --program 1020 --ra 156.5 --dec 10.0 --cache ./cache [--stamps]
Reads s3://stpubdata/roman/public over HTTPS (no credentials). About 1 GB of downloads and 3-6 minutes per field.
Method: align exposures on the stars, drop every source that stays in place, link the rest into straight tracks,
repeat with shuffled exposure times as a null control, keep tracks whose motion fits a distant bound orbit,
compare with known bodies (IMCCE SkyBoT).
"""
import argparse, sys
TR = {
    "r_align": "aligned on the stars to {a:.0f} \u00d7 {b:.0f} mas",
    "r_down": "{n} exposures of this field over {h:.1f} h, {d} detections",
    "r_known": "{k} known, {u} not in the catalogue",
    "r_link": "{a} straight tracks, {g} pass the quality cut",
    "r_null": "{n} runs with shuffled times: {g} false tracks pass",
    "r_plan": "{n} exposures in this programme",
    "r_stamps": "{n} cut-outs from the real images",
    "r_still": "{n} of {t} detections do not stay in place"
}
UA = {"User-Agent": "SkyHunter/0.6 (citizen science)"}


def emit(*a, **k):
    pass


def img(*a, **k):
    pass


def log(msg, level="info"):
    print(msg, flush=True)


def stage(sid, state, label=None, p=None, detail=None):
    if state == "done":
        print(f"[{sid}] {detail}", flush=True)


def tr(key, **kw):
    return TR[key].format(**kw)


def skybot(ra, dec, jd, radius_arcsec):
    """Known Solar System bodies in a cone at an epoch (geocentric). Returns None if the service did not answer properly."""
    import requests
    url = "https://ssp.imcce.fr/webservices/skybot/api/conesearch.php"
    p = {"-ep": jd, "-ra": ra, "-dec": dec, "-rd": radius_arcsec / 3600, "-mime": "json", "-output": "basic",
         "-observer": "500", "-loc": "500", "-filter": 0, "-objFilter": 111, "-refsys": "EQJ2000", "-from": "SkyHunter"}
    r = requests.get(url, params=p, timeout=90, headers=UA)
    if r.status_code != 200:
        return None
    if not r.text.strip().startswith("["):
        return [] if "No solar system object" in r.text else None
    return [{"name": f"{o.get('Num') or ''} {o.get('Name')}".strip(), "class": o.get("Class"), "V": o.get("VMag (mag)"), "sep_arcsec": o.get("d (arcsec)"),
             "rate": [o.get("dRA (arcsec/h)"), o.get("dDEC (arcsec/h)")], "dist_au": o.get("dg (ua)")} for o in r.json()]



import io, json, os, re, struct, time
import numpy as np, requests
from concurrent.futures import ThreadPoolExecutor
from scipy.spatial import cKDTree
from astropy.time import Time
from astropy.coordinates import SkyCoord, BarycentricMeanEcliptic, CartesianRepresentation, get_body_barycentric_posvel
import astropy.units as u

S3 = "https://stpubdata.s3.amazonaws.com/"
_S = requests.Session(); _S.mount("https://", requests.adapters.HTTPAdapter(pool_connections=4, pool_maxsize=40, max_retries=3))
KEYS = (b"roman.meta.exposure.start_time", b"roman.meta.exposure.end_time", b"roman.meta.pointing.target_ra", b"roman.meta.pointing.target_dec",
        b"roman.meta.instrument.optical_element", b"roman.meta.exposure.effective_exposure_time", b"roman.meta.program.title")
COLS = ["x_psf", "y_psf", "ra_psf", "dec_psf", "ra_centroid", "dec_centroid", "psf_flux", "psf_flux_err", "kron_abmag", "is_extended"]


def _get(key, rng=None, timeout=120):
    h = {"Range": f"bytes={rng[0]}-{rng[1]}"} if rng else {}
    for i in range(4):
        try:
            r = _S.get(S3 + key, headers=h, timeout=timeout)
            if r.status_code in (200, 206):
                return r.content
        except Exception:
            pass
        time.sleep(1 + i)
    raise IOError("cannot read " + key)


def _ls(prefix):
    out, tok = [], None
    while True:
        p = {"list-type": "2", "max-keys": "1000", "prefix": prefix}
        if tok:
            p["continuation-token"] = tok
        x = _S.get(S3, params=p, timeout=120).text
        out += [(k, int(s)) for k, s in re.findall(r"<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>", x)]
        m = re.search(r"<NextContinuationToken>([^<]+)", x)
        if not m:
            return out
        tok = m.group(1)


def _footer(key, size):
    """Exposure metadata from the parquet footer only (two small range requests)."""
    n = struct.unpack("<I", _get(key, (size - 8, size - 5)))[0]
    buf = _get(key, (size - 8 - n, size - 9)); out = {}
    for k in KEYS:
        i = buf.find(k + b"\x18")
        if i < 0:
            continue
        j = i + len(k) + 1; ln = sh = 0
        while True:
            c = buf[j]; j += 1; ln |= (c & 0x7F) << sh; sh += 7
            if c < 0x80:
                break
        out[k.decode().split("meta.")[1]] = buf[j:j + ln].decode("utf8", "replace")
    return out


def programs():
    x = _S.get(S3, params={"list-type": "2", "prefix": "roman/public/", "delimiter": "/"}, timeout=60).text
    return re.findall(r"<Prefix>roman/public/(\d+)/</Prefix>", x)


def index(prog, cache, max_exposures=4000):
    """All exposures of a programme: time, filter, where the telescope pointed."""
    p = os.path.join(cache, f"roman_index_{prog}.json")
    if os.path.exists(p):
        return json.load(open(p))
    keys = [(k, s) for k, s in _ls(f"roman/public/{prog}/L4/r0{prog}0") if k.endswith("_cat.parquet") and "_wfi01_" in k]
    step = max(1, len(keys) // max_exposures)   # very long time series: sample
    keys = keys[::step]
    def one(ks):
        try:
            m = _footer(*ks)
            return dict(key=ks[0], start=m["exposure.start_time"], end=m["exposure.end_time"], filt=m["instrument.optical_element"],
                        ra=float(m["pointing.target_ra"]), dec=float(m["pointing.target_dec"]), texp=float(m.get("exposure.effective_exposure_time", 0) or 0), title=m.get("program.title", ""))
        except Exception:
            return None
    with ThreadPoolExecutor(24) as ex:
        rows = [r for r in ex.map(one, keys) if r]
    rows.sort(key=lambda r: r["start"])
    os.makedirs(cache, exist_ok=True); json.dump(dict(step=step, exposures=rows), open(p, "w"))
    return dict(step=step, exposures=rows)


def fields(prog, cache, link_deg=0.15):
    """Group exposures by sky position."""
    idx = index(prog, cache); out = []
    for e in idx["exposures"]:
        for f in out:
            if abs(e["dec"] - f["dec"]) < link_deg and abs(e["ra"] - f["ra"]) * np.cos(np.radians(e["dec"])) < link_deg:
                f["exp"].append(e); break
        else:
            out.append(dict(ra=e["ra"], dec=e["dec"], exp=[e]))
    res = []
    for f in out:
        t = Time([e["start"] for e in f["exp"]]).mjd
        b = SkyCoord(f["ra"] * u.deg, f["dec"] * u.deg).transform_to(BarycentricMeanEcliptic()).lat.deg
        nights = sorted(set(e["start"][:10] for e in f["exp"]))
        # longest run of exposures without a gap of more than 3 hours
        ts = np.sort(t); runs = np.split(ts, np.where(np.diff(ts) * 24 > 3)[0] + 1); best = max(runs, key=len)
        res.append(dict(program=prog, title=f["exp"][0]["title"], ra=round(f["ra"], 4), dec=round(f["dec"], 4), ecl_lat=round(float(b), 2), n_exp=len(f["exp"]) * idx["step"],
                        span_h=round(float(t.max() - t.min()) * 24, 2), days=len(nights), first=f["exp"][0]["start"][:16], run_n=len(best) * idx["step"], run_h=round(float(best[-1] - best[0]) * 24, 2),
                        filters=sorted(set(e["filt"] for e in f["exp"])), texp=round(float(np.median([e["texp"] for e in f["exp"]])), 0)))
    return res


def _fetch(prog, ra, dec, cache, link_deg=0.15, t_from=None, t_to=None, progress=None):
    idx = index(prog, cache)
    sel = [e for e in idx["exposures"] if abs(e["dec"] - dec) < link_deg and abs(e["ra"] - ra) * np.cos(np.radians(dec)) < link_deg
           and (t_from is None or e["start"] >= t_from) and (t_to is None or e["start"] <= t_to)]
    if idx["step"] > 1:
        raise ValueError("programme sampled; run not supported yet")
    d = os.path.join(cache, f"roman_{prog}_{ra:.3f}_{dec:+.3f}"); os.makedirs(d, exist_ok=True)
    import pyarrow.parquet as pq
    jobs = [(re.sub(r"_wfi01_", f"_wfi{det:02d}_", e["key"]), ei, det) for ei, e in enumerate(sel) for det in range(1, 19)]
    done = [0]
    def one(job):
        key, ei, det = job; p = f"{d}/e{ei:03d}_{det:02d}.npz"
        if not os.path.exists(p):
            try:
                t = pq.read_table(io.BytesIO(_get(key)), columns=COLS)
                np.savez_compressed(p, **{c: np.asarray(t.column(c).to_numpy(zero_copy_only=False)) for c in COLS})
            except Exception:
                return
        done[0] += 1
        if progress and done[0] % 40 == 0:
            progress(done[0] / len(jobs))
    with ThreadPoolExecutor(20) as ex:
        list(ex.map(one, jobs))
    return sel, d


def _load(sel, d):
    tm = (Time([e["start"] for e in sel]).mjd + Time([e["end"] for e in sel]).mjd) / 2
    C = {k: [] for k in ("ra", "dec", "e", "det", "mag", "snr", "ext", "x", "y")}
    for ei in range(len(sel)):
        for det in range(1, 19):
            p = f"{d}/e{ei:03d}_{det:02d}.npz"
            if not os.path.exists(p):
                continue
            z = np.load(p, allow_pickle=True)
            ext = np.asarray(z["is_extended"]).astype(bool)
            ra = np.asarray(z["ra_psf"], float); dec = np.asarray(z["dec_psf"], float)
            bad = ~np.isfinite(ra) | ext; ra[bad] = np.asarray(z["ra_centroid"], float)[bad]; dec[bad] = np.asarray(z["dec_centroid"], float)[bad]
            with np.errstate(all="ignore"):
                snr = np.asarray(z["psf_flux"], float) / np.asarray(z["psf_flux_err"], float)
            n = len(ra)
            for k, v in (("ra", ra), ("dec", dec), ("e", np.full(n, ei)), ("det", np.full(n, det)), ("mag", np.asarray(z["kron_abmag"], float)), ("snr", snr), ("ext", ext),
                         ("x", np.asarray(z["x_psf"], float)), ("y", np.asarray(z["y_psf"], float))):
                C[k].append(v)
    D = {k: np.concatenate(v) for k, v in C.items()}
    ok = np.isfinite(D["ra"]) & np.isfinite(D["dec"]); D = {k: v[ok] for k, v in D.items()}
    D["ra0"], D["dec0"] = float(np.median(D["ra"])), float(np.median(D["dec"]))
    D["xi"] = (D["ra"] - D["ra0"]) * np.cos(np.radians(D["dec0"])) * 3600.0; D["eta"] = (D["dec"] - D["dec0"]) * 3600.0
    return tm, D


def _register(D, rad=0.25):
    """Tie every exposure x detector to the mean positions of the stars. Returns the remaining scatter in mas."""
    grp = D["e"] * 100 + D["det"]; d = None
    for it in range(2):
        P = np.c_[D["xi"], D["eta"]]; idx = np.where((D["snr"] > 30) & ~D["ext"])[0]
        tree = cKDTree(P[idx]); nb = tree.query_ball_point(P[idx], rad)
        ref = np.array([P[idx[n]].mean(0) if len(n) >= 4 else (np.nan, np.nan) for n in nb]); d = P[idx] - ref; okk = np.isfinite(d[:, 0])
        for g in np.unique(grp):
            m = (grp[idx] == g) & okk
            if m.sum() >= 15:
                off = np.median(d[m], 0); s = grp == g; D["xi"][s] -= off[0]; D["eta"][s] -= off[1]
    d = d[okk]
    return (1000 * 1.4826 * np.median(np.abs(d - np.median(d, 0)), 0)).tolist() if len(d) else [np.nan, np.nan]


def _orphans(D, tm, min_lag_h=0.75, rad=0.25, rad_ext=0.6):
    """Detections with no counterpart at the same place in any exposure taken much earlier or later."""
    P = np.c_[D["xi"], D["eta"]]; tree = cKDTree(P); T = tm[D["e"]] * 24; r = np.where(D["ext"], rad_ext, rad); out = np.ones(len(P), bool)
    for i, n in enumerate(tree.query_ball_point(P, rad_ext)):
        n = np.asarray(n); dd = np.hypot(P[n, 0] - P[i, 0], P[n, 1] - P[i, 1]); n = n[(dd < r[i]) & (D["e"][n] != D["e"][i])]
        if len(n) and np.any(np.abs(T[n] - T[i]) > min_lag_h):
            out[i] = False
    return out


def _link(P, T, E, vmin=0.35, vmax=70.0, seed_dt=(0.15, 1.6), seed_sep=45.0, nmin=6, rms_max=0.07):
    ne = int(E.max()) + 1; te = np.array([T[E == k][0] if np.any(E == k) else np.nan for k in range(ne)])
    idx = [np.where(E == k)[0] for k in range(ne)]; trees = [cKDTree(P[i]) if len(i) else None for i in idx]; cands = []
    for a in range(ne):
        for b in range(ne):
            dt = te[b] - te[a]
            if not (seed_dt[0] <= dt <= seed_dt[1]) or trees[a] is None or trees[b] is None:
                continue
            nb = trees[a].query_ball_tree(trees[b], min(vmax * dt, seed_sep))
            ia = np.repeat(np.arange(len(nb)), [len(n) for n in nb]); ib = np.fromiter((j for n in nb for j in n), int, len(ia))
            if not len(ia):
                continue
            pa, pb = P[idx[a][ia]], P[idx[b][ib]]; v = (pb - pa) / dt; sp = np.hypot(v[:, 0], v[:, 1]); keep = sp >= vmin
            ia, ib, pa, v, sp = ia[keep], ib[keep], pa[keep], v[keep], sp[keep]; cnt = np.full(len(ia), 2)
            for c in range(ne):
                if c in (a, b) or trees[c] is None:
                    continue
                dd, _ = trees[c].query(pa + v * (te[c] - te[a])); cnt += dd < 0.08 + 0.05 * abs(te[c] - (te[a] + te[b]) / 2) / dt + 0.004 * sp
            cands += [(idx[a][ia[k]], idx[b][ib[k]]) for k in np.where(cnt >= 5)[0]]
    tracks = {}
    for i, j in cands:
        v = (P[j] - P[i]) / (T[j] - T[i]); p0 = P[i]; t0 = T[i]; mem = None
        for it in range(4):
            sp = np.hypot(*v); m = []
            for c in range(ne):
                if trees[c] is None:
                    continue
                dd, q = trees[c].query(p0 + v * (te[c] - t0))
                if dd < (0.25 if it == 0 else 0.10) + 0.006 * sp:
                    m.append(idx[c][q])
            m = np.array(m)
            if len(m) < nmin:
                mem = None; break
            A = np.c_[np.ones(len(m)), T[m] - T[m].mean()]
            cx = np.linalg.lstsq(A, P[m, 0], rcond=None)[0]; cy = np.linalg.lstsq(A, P[m, 1], rcond=None)[0]
            p0 = np.array([cx[0], cy[0]]); v = np.array([cx[1], cy[1]]); t0 = T[m].mean(); mem = m
        if mem is None:
            continue
        res = np.hypot(P[mem, 0] - (p0[0] + v[0] * (T[mem] - t0)), P[mem, 1] - (p0[1] + v[1] * (T[mem] - t0)))
        rms = float(np.sqrt(np.mean(res ** 2))); sp = float(np.hypot(*v))
        if rms > rms_max + 0.004 * sp or sp < vmin:
            continue
        tracks[tuple(sorted(mem.tolist()))] = dict(idx=mem, p0=p0, v=v, t0=t0, rms=rms, speed=sp, n=len(mem))
    out, used = [], set()
    for key, t in sorted(tracks.items(), key=lambda kv: (-kv[1]["n"], kv[1]["rms"])):
        if len(used.intersection(key)) > len(key) // 3:
            continue
        used.update(key); out.append(t)
    return out


def _good(n, ext, rms_mas, speed):
    """Quality cut, applied identically to real and shuffled-time tracks: point-like, seen at least 7 times, tight straight line."""
    return ext <= 0.6 and n >= 7 and rms_mas <= 45 + 2 * speed


def _geometry(ra, dec, mjd):
    """Expected sky motion (east, north in arcsec/h) of a body on a circular, low-inclination orbit, by distance from the Sun, seen from L2."""
    t = Time(mjd, format="mjd"); pe, ve = get_body_barycentric_posvel("earth", t); ps, _ = get_body_barycentric_posvel("sun", t)
    ecl = lambda v: SkyCoord(CartesianRepresentation(v.xyz), frame="icrs").transform_to(BarycentricMeanEcliptic()).cartesian.xyz.value.astype(float)
    E = ecl(pe - ps) * 1.01; VE = ecl(ve) * 1.01
    c = SkyCoord(ra * u.deg, dec * u.deg); ce = c.transform_to(BarycentricMeanEcliptic()); lam, bet = ce.lon.rad, ce.lat.rad
    los = np.array([np.cos(bet) * np.cos(lam), np.cos(bet) * np.sin(lam), np.sin(bet)])
    e_l = np.array([-np.sin(lam), np.cos(lam), 0.0]); e_b = np.array([-np.sin(bet) * np.cos(lam), -np.sin(bet) * np.sin(lam), np.cos(bet)])
    c2 = SkyCoord(lon=ce.lon + 0.1 * u.deg, lat=ce.lat, frame=BarycentricMeanEcliptic()).icrs; pa_ecl = float(c.position_angle(c2).deg)
    sunlon = np.degrees(np.arctan2(-E[1], -E[0])); elong = float(abs(((ce.lon.deg - sunlon + 180) % 360) - 180))
    rs = np.linspace(2.2, 400, 6000); vec = []
    for r in rs:
        b = E @ los; d = -b + np.sqrt(max(b * b - (E @ E - r * r), 0)); X = E + d * los
        vo = 0.01720209895 / np.sqrt(r) * np.array([-X[1], X[0], 0]) / np.hypot(X[0], X[1]); rel = vo - VE
        vl, vb = (rel @ e_l) / d * 206265 / 24, (rel @ e_b) / d * 206265 / 24
        sp = np.hypot(vl, vb); pa = np.radians(pa_ecl) - np.arctan2(vb, vl)
        vec.append((sp * np.sin(pa), sp * np.cos(pa)))
    return rs, np.array(vec), pa_ecl, elong


def search(prog, ra, dec, cache, t_from=None, t_to=None, n_null=2, quiet=False):
    st = (lambda *a, **k: None) if quiet else stage
    st("rplan", "start", None)
    sel, d = None, None
    idx = index(prog, cache)
    st("rplan", "done", None, 1, tr("r_plan", n=len(idx["exposures"])))
    st("rdown", "start", None, 0)
    sel, d = _fetch(prog, ra, dec, cache, t_from=t_from, t_to=t_to, progress=lambda p: st("rdown", "run", None, p))
    tm, D = _load(sel, d); span = float(tm.max() - tm.min()) * 24
    st("rdown", "done", None, 1, tr("r_down", n=len(sel), d=len(D["ra"]), h=span))
    if not quiet:
        H, _, _ = np.histogram2d(D["eta"], D["xi"], bins=220, range=[[D["eta"].min(), D["eta"].max()], [D["xi"].min(), D["xi"].max()]])
        emit("rfield", ra0=D["ra0"], dec0=D["dec0"], x0=float(D["xi"].min()), x1=float(D["xi"].max()), y0=float(D["eta"].min()), y1=float(D["eta"].max()),
             n_exp=len(sel), span_h=span, filters=sorted(set(e["filt"] for e in sel)), start=sel[0]["start"], program=prog, title=sel[0]["title"])
        img("rfield", np.log1p(H)[:, ::-1], 0, float(np.log1p(H).max()) * 0.8, "field")
    st("ralign", "start", None)
    sc = _register(D)
    st("ralign", "done", None, 1, tr("r_align", a=sc[0], b=sc[1]))
    st("rstill", "start", None)
    o = _orphans(D, tm)
    use = o & (D["snr"] > 5) & np.isfinite(D["mag"])
    # the first exposure after a slew is often full of leftovers
    per = np.bincount(D["e"][use], minlength=len(sel)); noisy = np.where(per > 4 * np.median(per))[0]; use &= ~np.isin(D["e"], noisy)
    st("rstill", "done", None, 1, tr("r_still", n=int(use.sum()), t=len(D["ra"])))
    st("rlink", "start", None)
    gi = np.where(use)[0]; P = np.c_[D["xi"], D["eta"]][use]; E = D["e"][use]; T = (tm[E] - tm.min()) * 24
    tracks = _link(P, T, E)
    def summ(t):
        m = gi[t["idx"]]; return dict(n=int(t["n"]), ext=float(np.mean(D["ext"][m])), rms_mas=t["rms"] * 1000, speed=t["speed"])
    good = [t for t in tracks if _good(**summ(t))]
    st("rlink", "done", None, 1, tr("r_link", a=len(tracks), g=len(good)))
    st("rnull", "start", None)
    rng = np.random.default_rng(1); null_all = null_good = null_echo = 0
    for k in range(n_null):
        T2 = (tm[rng.permutation(len(tm))][E] - tm.min()) * 24; tn = _link(P, T2, E)
        real = set(int(i) for t in good for i in t["idx"])
        gn = [t for t in tn if _good(**summ(t))]; null_all += len(tn)
        null_good += sum(1 for t in gn if len(real.intersection(int(i) for i in t["idx"])) < 0.5 * t["n"]); null_echo += len(gn)
    st("rnull", "done", None, 1, tr("r_null", n=n_null, g=null_good))
    rs, vec, pa_ecl, elong = _geometry(D["ra0"], D["dec0"], float(tm.mean()))
    rows = []
    for t in good:
        m = gi[t["idx"]]; vx, vy = t["v"]; pa = float(np.degrees(np.arctan2(vx, vy)) % 360)
        dv = np.hypot(vec[:, 0] - vx, vec[:, 1] - vy); k = int(np.argmin(dv)); miss = float(dv[k])
        r_est = float(rs[k]) if miss < max(0.4, 0.2 * t["speed"]) else None
        # far: fits a body beyond Jupiter's realm; near: asteroid-like; odd: fits nothing sensible (often instrumental)
        cls = "far" if (r_est is not None and 20 <= r_est <= 150 and miss <= max(0.25, 0.12 * t["speed"])) else "near" if (r_est is not None and r_est < 20) else "odd"
        if cls == "far" and 105 <= elong <= 145:
            cls = "far?"   # here main-belt asteroids slow down and turn back, and can pass for distant bodies
        order = np.argsort(D["e"][m]); m = m[order]
        rows.append(dict(table="roman", program=prog, cls=cls, n=int(t["n"]), speed=float(t["speed"]), pa=pa, model_miss=miss, exp40=[float(x) for x in vec[int(np.argmin(np.abs(rs - 40)))]], rms_mas=float(t["rms"] * 1000),
                         ra=float(D["ra0"] + t["p0"][0] / 3600 / np.cos(np.radians(D["dec0"]))), dec=float(D["dec0"] + t["p0"][1] / 3600), mjd=float(tm.min() + t["t0"] / 24),
                         fx=float(t["p0"][0]), fy=float(t["p0"][1]), vx=float(vx), vy=float(vy), mag=float(np.nanmedian(D["mag"][m])), snr=float(np.nanmedian(D["snr"][m])),
                         n_filters=len(set(sel[int(e)]["filt"] for e in D["e"][m])), r_au=r_est, n_exp=len(sel), span_h=span,
                         det=[dict(e=int(D["e"][i]), t=sel[int(D["e"][i])]["start"], filt=sel[int(D["e"][i])]["filt"], det=int(D["det"][i]), x=float(D["x"][i]), y=float(D["y"][i]),
                                   ra=float(D["ra"][i]), dec=float(D["dec"][i]), mag=float(D["mag"][i]), dx=float(D["xi"][i] - t["p0"][0]), dy=float(D["eta"][i] - t["p0"][1]),
                                   key=re.sub(r"_wfi01_", f"_wfi{int(D['det'][i]):02d}_", sel[int(D["e"][i])]["key"])) for i in m]))
    rows.sort(key=lambda r: r["mag"])
    return dict(rows=rows, n_tracks=len(tracks), null_good=null_good, null_echo=null_echo - null_good, null_all=null_all, n_null=n_null, elong=elong, pa_ecl=pa_ecl, span_h=span, n_exp=len(sel),
                ra0=D["ra0"], dec0=D["dec0"], scatter=sc, start=sel[0]["start"], title=sel[0]["title"], dir=d, n_orphans=int(use.sum()), n_det=len(D["ra"]))


def stamps(row, d, n=3, half=50):
    """Cut the same patch of sky out of the real images at several moments: the stars stay put, the body walks."""
    import asdf, warnings
    half = int(min(170, max(half, np.ceil(row["speed"] * row.get("span_h", 3) / 2 / 0.11) + 12)))   # wide enough to hold the whole walk
    dets = row["det"]; pick = sorted(set(int(round(k)) for k in np.linspace(0, len(dets) - 1, n))); out = []
    for k in pick:
        q = dets[k]; cf = f"{d}/stamp_{int(round(row['ra'] * 1e5))}_{int(round(row['dec'] * 1e5))}_{q['e']}.npz"
        if os.path.exists(cf):
            c = np.load(cf, allow_pickle=True); out.append(dict(arr=c["arr"], px=float(c["px"]), py=float(c["py"]), t=q["t"], filt=q["filt"], det=q["det"], peak_sigma=float(c["peak"]) if np.isfinite(c["peak"]) else None)); continue
        z = np.load(f"{d}/e{q['e']:03d}_{q['det']:02d}.npz", allow_pickle=True)
        ext = np.asarray(z["is_extended"]).astype(bool); ra = np.where(ext, z["ra_centroid"], z["ra_psf"]).astype(float); de = np.where(ext, z["dec_centroid"], z["dec_psf"]).astype(float)
        xi = (ra - row["ra"]) * np.cos(np.radians(row["dec"])) * 3600; eta = (de - row["dec"]) * 3600
        m = np.isfinite(xi) & np.isfinite(z["x_psf"]) & (np.hypot(xi, eta) < 120)
        if m.sum() < 6:
            continue
        A = np.c_[np.ones(m.sum()), xi[m], eta[m]]
        cx = np.linalg.lstsq(A, np.asarray(z["x_psf"], float)[m], rcond=None)[0]; cy = np.linalg.lstsq(A, np.asarray(z["y_psf"], float)[m], rcond=None)[0]
        x0, y0 = int(round(cx[0])), int(round(cy[0]))
        key = q["key"].replace("/L4/", "/L2/").replace("_cat.parquet", "_cal.asdf"); tmp = os.path.join(d, "cal_tmp_%d_%d.asdf" % (os.getpid(), __import__("threading").get_ident()))
        try:
            with open(tmp, "wb") as f:
                f.write(_get(key, timeout=600))
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                with asdf.open(tmp, lazy_load=True) as af:
                    data = np.asarray(af.tree["roman"]["data"], dtype=float)
        except Exception as e:
            stamps.errors.append(f"{key.split('/')[-1]}: {str(e)[:100]}"); continue
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
        st = np.full((2 * half + 1, 2 * half + 1), np.nan); ny, nx = data.shape
        ya, yb, xa, xb = max(0, y0 - half), min(ny, y0 + half + 1), max(0, x0 - half), min(nx, x0 + half + 1)
        if ya >= yb or xa >= xb:
            continue
        st[ya - (y0 - half):yb - (y0 - half), xa - (x0 - half):xb - (x0 - half)] = data[ya:yb, xa:xb]
        bg = np.nanmedian(st); sg = 1.4826 * np.nanmedian(np.abs(st - bg)) or 1.0
        px, py = q["x"] - (x0 - half), q["y"] - (y0 - half)
        ix, iy = int(round(px)), int(round(py)); peak = float(np.nanmax((st[max(iy - 1, 0):iy + 2, max(ix - 1, 0):ix + 2] - bg) / sg)) if 0 < ix < 2 * half and 0 < iy < 2 * half else None
        arr = np.nan_to_num((st - bg) / sg, nan=0.0).astype(np.float32); np.savez_compressed(cf, arr=arr, px=px, py=py, peak=np.nan if peak is None else peak)
        out.append(dict(arr=arr, px=float(px), py=float(py), t=q["t"], filt=q["filt"], det=q["det"], peak_sigma=peak))
    return out


stamps.errors = []


def known_far(ra, dec, mjd, vx, vy, radius=300.0):
    """Known distant bodies near this place with the same motion (SkyBoT is geocentric; from L2 a body at 40 au is shifted by under an arcminute)."""
    best = None
    for k in (skybot(ra, dec, mjd + 2400000.5, radius) or []):
        if (k.get("dist_au") or 0) < 4.5 or not k.get("rate") or k["rate"][0] is None:
            continue
        dv = float(np.hypot(float(k["rate"][0]) - vx, float(k["rate"][1]) - vy))
        if float(k.get("sep_arcsec") or 0) > 206265 * 0.012 / float(k["dist_au"]) + 20:
            continue   # farther off than the Earth-L2 parallax allows
        if dv < 0.3 and (best is None or dv < best["dv"]):
            best = dict(name=k["name"], cls=k["class"], V=k["V"], sep_arcsec=k["sep_arcsec"], dist_au=k["dist_au"], dv=dv)
    return best


def run(prog, ra, dec, cache, do_stamps=True, max_stamps=20):
    t0 = time.time()
    r = search(prog, ra, dec, cache)
    rows = r["rows"]
    stage("rknown", "start", None)
    for i, row in enumerate(rows, 1):
        row["id"] = f"R{prog}-{abs(int(round(r['ra0'] * 10))):04d}-{i:02d}"
        try:
            row["known"] = known_far(row["ra"], row["dec"], row["mjd"], row["vx"], row["vy"]) if row["cls"] in ("far", "far?") else None
            row["status"] = "known" if row["known"] else {"far": "new", "far?": "maybe", "near": "asteroid", "odd": "odd"}[row["cls"]]
        except Exception:
            row["known"] = None; row["status"] = "unchecked"
    nk = sum(x["status"] == "known" for x in rows); nn = sum(x["status"] == "new" for x in rows)
    rows.sort(key=lambda x: ({"new": 0, "known": 1, "maybe": 2, "asteroid": 3, "odd": 4}.get(x["status"], 5), x["mag"]))
    stage("rknown", "done", None, 1, tr("r_known", k=nk, u=nn))
    stage("rstamps", "start", None, 0)
    for i, row in enumerate(rows):
        row["stamps"] = []
        if do_stamps and i < max_stamps:
            try:
                for k, s in enumerate(stamps(row, r["dir"])):
                    iid = f"rs_{row['id']}_{k}"; img(iid, s["arr"], -2, 14, s["filt"])
                    row["stamps"].append(dict(img=iid, px=s["px"], py=s["py"], t=s["t"], filt=s["filt"], peak_sigma=s["peak_sigma"]))
            except Exception as e:
                log(str(e)[:120], "warn")
        stage("rstamps", "run", None, (i + 1) / max(1, len(rows)))
        row = dict(row); row["det"] = [{k: v for k, v in q.items() if k != "key"} for q in row["det"]]
        emit("row", **row)
    stage("rstamps", "done", None, 1, tr("r_stamps", n=sum(len(x["stamps"]) for x in rows)))
    emit("metric", name="roman_null", value=r["null_good"], runs=r["n_null"], echoes=r["null_echo"])
    emit("done", kind="roman", program=prog, n=len(rows), n_new=nn, n_known=nk, n_other=len(rows) - nn - nk, null_good=r["null_good"], n_null=r["n_null"], n_tracks=r["n_tracks"],
         n_exp=r["n_exp"], span_h=r["span_h"], elong=r["elong"], seconds=round(time.time() - t0))
    return r


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--program", default="1020"); ap.add_argument("--ra", type=float, required=True); ap.add_argument("--dec", type=float, required=True)
    ap.add_argument("--cache", default="./cache"); ap.add_argument("--stamps", action="store_true", help="also cut the tracks out of the L2 images (3 x 213 MB per track)")
    ap.add_argument("--out", default=None, help="write the tracks to this JSON file")
    a = ap.parse_args()
    r = search(a.program, a.ra, a.dec, a.cache)
    print(f"{len(r['rows'])} tracks pass; shuffled-time control: {r['null_good']} false tracks in {r['n_null']} runs (+{r['null_echo']} echoes of real tracks)")
    for t in r["rows"]:
        k = known_far(t["ra"], t["dec"], t["mjd"], t["vx"], t["vy"]) if t["cls"] in ("far", "far?") else None
        t["known"] = k
        if a.stamps:
            t["image_peak_sigma"] = [s["peak_sigma"] for s in stamps(t, r["dir"])]
        print(f"{t['cls']:5s} RA {t['ra']:.5f} Dec {t['dec']:+.5f} MJD {t['mjd']:.4f}  {t['speed']:.2f} arcsec/h PA {t['pa']:.0f}  AB {t['mag']:.2f}  n={t['n']}  r~{t['r_au'] and round(t['r_au'])} au  "
              + (f"KNOWN {k['name']}" if k else "") + (f"  image S/N {t.get('image_peak_sigma')}" if a.stamps else ""))
    if a.out:
        import json as _json
        for t in r["rows"]:
            for q in t["det"]:
                q.pop("key", None)
        _json.dump({k: v for k, v in r.items() if k != "dir"}, open(a.out, "w"), indent=1)
