"""Trojan clouds (Mars, Jupiter, Saturn, Uranus, Neptune; L4 and L5) versus the searched Roman fields, as seen from Roman, and
Trojan classification of every survivor and of the known objects returned by JPL sb_ident.
usage: 12_trojans.py geometry            -> work/movers/trojans/geometry.csv        (stare x planet x L-point)
       12_trojans.py lists               -> work/movers/trojans/list_*.json|html    (JPL SBDB Jupiter Trojans; MPC lists of Mars, Uranus,
                                            Neptune Trojans), read-only queries, generic client name
       12_trojans.py known               -> work/movers/trojans/known_trojans.csv   (sb_ident objects per stare that are listed Trojans)
       12_trojans.py classify <tier> [stare-prefix]  -> work/movers/trojans/classification_<tier>.csv (one row per survivor)
Definitions (written before the classification was run, 2026-12-11):
 planet states: astropy built-in ephemeris (heliocentric = planet - Sun), Roman heliocentric state from the visit index (stares_cfg).
 L4 / L5 point = planet's heliocentric state rotated by +60 / -60 deg about its orbit normal.
 field-in-cloud test: the point of the field's line of sight (from Roman) at heliocentric distance r = planet's current distance;
   dphi = its longitude in the planet's orbit plane minus the L-point longitude, b = its latitude above that plane.
   'inside' if |dphi| <= 30 deg and |b| <= 30 deg (same box for all planets).
 expected Trojan motion in a field: circular orbit of radius r through that point, inclination to the planet's plane between |b|
   and 30 deg (both node orientations), seen from Roman with Roman's velocity: range of rate and position angle.
 Trojan-consistent orbit (classification): among bound orbits allowed by the tracklet (ranging over distance, line-of-sight velocity
   and the rate within +-2 sigma) at least one has |a/a_planet - 1| <= 0.03, e <= 0.25, inclination to the ecliptic <= 40 deg and mean
   longitude minus the planet's mean longitude between +35 and +100 deg (L4) or -100 and -35 deg (L5)."""
import sys, os, json, re, glob, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlib, l2lib
from astropy.time import Time
from astropy.coordinates import get_body_barycentric_posvel
out = mlib.W + "/trojans"; os.makedirs(out, exist_ok=True); CFG = mlib.stares(); AU = l2lib.AU; MU = l2lib.MU; RATE = l2lib.RATE
PLANETS = ["mars", "jupiter", "saturn", "uranus", "neptune"]; UA = {"User-Agent": "python-requests"}
EPS = np.radians(23.4392911); RM = np.array([[1, 0, 0], [0, np.cos(EPS), np.sin(EPS)], [0, -np.sin(EPS), np.cos(EPS)]])      # equatorial -> ecliptic
def planet_helio(name, t):
    p, v = get_body_barycentric_posvel(name, t); ps, vs = get_body_barycentric_posvel("sun", t)
    return (p.xyz - ps.xyz).to_value("au"), (v.xyz - vs.xyz).to_value("au/d")
def roman_helio(cfg, mjd):
    t = Time(mjd, format="mjd", scale="utc"); rs, vs = l2lib.sun_bary(t); dt = (mjd - cfg["mjd_mid"]) * 86400.0
    return (np.array(cfg["roman_bary_km"]) + np.array(cfg["roman_vel_kms"]) * dt - rs) / AU, (np.array(cfg["roman_vel_kms"]) - vs) * 86400.0 / AU
def rodrigues(x, k, ang): return x * np.cos(ang) + np.cross(k, x) * np.sin(ang) + k * (k @ x) * (1 - np.cos(ang))
def radec(u): return np.degrees(np.arctan2(u[1], u[0])) % 360, np.degrees(np.arcsin(u[2] / np.linalg.norm(u)))
def apparent_rate(r, v, R, V):
    d = r - R; dl = np.linalg.norm(d); u = d / dl; ra, dec = radec(u); n, e, nn = l2lib.basis(ra, dec); rel = v - V; perp = (rel - (rel @ u) * u) / dl
    return ra, dec, dl, perp @ e * RATE, perp @ nn * RATE
def mean_longitude(r, v):
    """a, e, inc (deg, ecliptic), mean longitude (deg, ecliptic) for heliocentric equatorial states (N,3)"""
    r = np.atleast_2d(r) @ RM.T; v = np.atleast_2d(v) @ RM.T; rn = np.linalg.norm(r, axis=1); v2 = (v * v).sum(1); a = 1 / (2 / rn - v2 / MU); h = np.cross(r, v); hn = np.linalg.norm(h, axis=1)
    ev = np.cross(v, h) / MU - r / rn[:, None]; e = np.linalg.norm(ev, axis=1); inc = np.degrees(np.arccos(np.clip(h[:, 2] / hn, -1, 1)))
    nv = np.c_[-h[:, 1], h[:, 0], np.zeros(len(h))]; nvn = np.linalg.norm(nv, axis=1); nv = np.where(nvn[:, None] > 1e-12, nv / np.maximum(nvn, 1e-300)[:, None], np.array([1.0, 0, 0])[None, :])
    Om = np.arctan2(nv[:, 1], nv[:, 0]); hh = h / hn[:, None]; m = np.cross(hh, nv)                    # in-plane axes: nv (node), m
    u_arg = np.arctan2((r * m).sum(1), (r * nv).sum(1))                                               # argument of latitude
    w_arg = np.arctan2((ev * m).sum(1), (ev * nv).sum(1)); nu = u_arg - w_arg
    with np.errstate(invalid="ignore"):
        E = 2 * np.arctan2(np.sqrt(np.clip(1 - e, 0, None)) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2)); M = E - e * np.sin(E)
    return a, e, inc, np.degrees(Om + w_arg + M) % 360
mode = sys.argv[1]
if mode == "geometry":
    rows = []
    for stare, cfg in CFG.items():
        t = Time(cfg["mjd_mid"], format="mjd", scale="utc"); R, V = roman_helio(cfg, cfg["mjd_mid"]); n0, _, _ = l2lib.basis(cfg["ra0"], cfg["dec0"])
        for pl in PLANETS:
            rp, vp = planet_helio(pl, t); k = np.cross(rp, vp); k /= np.linalg.norm(k); rpn = np.linalg.norm(rp)
            b_ = R @ n0; c_ = R @ R - rpn ** 2; disc = b_ * b_ - c_; dl = -b_ + np.sqrt(disc) if disc > 0 else np.nan      # line of sight meets the sphere r = r_planet (far root)
            if np.isfinite(dl) and dl > 0:
                x = R + dl * n0; xp = x - (x @ k) * k; lat = np.degrees(np.arcsin((x @ k) / np.linalg.norm(x))); lon = np.degrees(np.arctan2(np.cross(rp, xp) @ k, rp @ xp))      # longitude from the planet, + = leading
            else: x = None; lat = lon = np.nan
            pra, pdec, pdl, _, _ = apparent_rate(rp, vp, R, V); sep_pl = np.degrees(np.arccos(np.clip(n0 @ ((rp - R) / pdl), -1, 1)))
            for L, sg in (("L4", +1), ("L5", -1)):
                rl = rodrigues(rp, k, sg * np.radians(60)); vl = rodrigues(vp, k, sg * np.radians(60)); lra, ldec, ldl, lE, lN = apparent_rate(rl, vl, R, V)
                sep = np.degrees(np.arccos(np.clip(n0 @ ((rl - R) / ldl), -1, 1))); dphi = ((lon - sg * 60 + 180) % 360) - 180 if np.isfinite(lon) else np.nan
                inside = bool(np.isfinite(dphi) and abs(dphi) <= 30 and abs(lat) <= 30); r_ = dict(stare=stare, mjd=cfg["mjd_mid"], date=t.isot[:10], ra0=cfg["ra0"], dec0=cfg["dec0"], ecl_lat=cfg["ecl_lat"], elong=cfg["elong"], planet=pl, point=L,
                          planet_ra=pra, planet_dec=pdec, field_planet_sep_deg=sep_pl, L_ra=lra, L_dec=ldec, L_delta_au=ldl, L_rate=np.hypot(lE, lN), L_pa=np.degrees(np.arctan2(lE, lN)) % 360, sep_field_L_deg=sep,
                          los_delta_au=dl, dphi_deg=dphi, lat_deg=lat, inside=inside)
                if inside:
                    xh = x / np.linalg.norm(x); tpro = np.cross(k, xh); tpro /= np.linalg.norm(tpro); pole = np.cross(xh, tpro); vc = np.sqrt(MU / np.linalg.norm(x)); psimax = np.arccos(np.clip(np.cos(np.radians(30)) / np.cos(np.radians(lat)), -1, 1)); rr = []
                    for psi in np.linspace(-psimax, psimax, 9):
                        _, _, _, e_, n_ = apparent_rate(x, vc * (np.cos(psi) * tpro + np.sin(psi) * pole), R, V); rr.append((np.hypot(e_, n_), np.degrees(np.arctan2(e_, n_)) % 360, e_, n_))
                    rr = np.array(rr); pa0 = rr[4, 1]; dpa = ((rr[:, 1] - pa0 + 180) % 360) - 180
                    r_.update(troj_rate_min=rr[:, 0].min(), troj_rate_max=rr[:, 0].max(), troj_rate_mid=rr[4, 0], troj_pa_mid=pa0, troj_pa_lo=(pa0 + dpa.min()) % 360, troj_pa_hi=(pa0 + dpa.max()) % 360, troj_rateE_mid=rr[4, 2], troj_rateN_mid=rr[4, 3])
                rows.append(r_)
    G = pd.DataFrame(rows); G.to_csv(out + "/geometry.csv", index=False); pd.set_option("display.width", 300); pd.set_option("display.max_rows", 500)
    G["field"] = G.stare.str[:9]; print("fields inside a cloud box (|dphi| <= 30, |lat| <= 30):"); I = G[G.inside]
    print(I[["stare", "date", "ecl_lat", "elong", "planet", "point", "sep_field_L_deg", "dphi_deg", "lat_deg", "los_delta_au", "troj_rate_min", "troj_rate_max", "troj_rate_mid", "troj_pa_mid", "troj_pa_lo", "troj_pa_hi"]].round(2).to_string(index=False) if len(I) else "  none")
    print("\nsmallest separation of any searched field from each L point (deg; sky separation as seen from Roman / longitude offset dphi / latitude):")
    for (pl, L), g in G.groupby(["planet", "point"], sort=False):
        j = g.sep_field_L_deg.idxmin(); print("  %-8s %s: %6.1f deg (%s, dphi %+.1f, lat %+.1f); fields inside: %d of %d" % (pl, L, g.sep_field_L_deg[j], g.stare[j], g.dphi_deg[j], g.lat_deg[j], g.inside.sum(), len(g)))
elif mode == "lists":
    import requests, datetime
    f = out + "/list_jupiter_trojans_sbdb.json"
    if not os.path.exists(f):
        r = requests.get("https://ssd-api.jpl.nasa.gov/sbdb_query.api", params={"fields": "pdes,full_name,a,e,i,H", "sb-class": "TJN"}, headers=UA, timeout=300); r.raise_for_status(); j = r.json(); j["_query_time_utc"] = datetime.datetime.utcnow().isoformat(); json.dump(j, open(f, "w"))
    print("JPL SBDB Jupiter Trojans (class TJN):", len(json.load(open(f))["data"]))
    for nm in ("NeptuneTrojans", "UranusTrojans", "MarsTrojans"):
        f = "%s/list_%s_mpc.html" % (out, nm)
        if not os.path.exists(f):
            try: r = requests.get("https://www.minorplanetcenter.net/iau/lists/%s.html" % nm, headers=UA, timeout=120); r.raise_for_status(); open(f, "w").write("<!-- fetched %s -->\n" % datetime.datetime.utcnow().isoformat() + r.text)
            except Exception as ex: print("  MPC list", nm, "FAILED: not checked", repr(ex)[:120]); continue
        s = open(f).read(); print("MPC", nm, ": provisional designations found", len(set(re.findall(r"\b(?:19|20)\d\d [A-Z]{2}\d{0,3}\b", s))))
elif mode == "known":
    J = json.load(open(out + "/list_jupiter_trojans_sbdb.json")); jt = set(str(x[0]).strip() for x in J["data"]); lists = {"jupiter": jt}
    for nm, pl in (("NeptuneTrojans", "neptune"), ("UranusTrojans", "uranus"), ("MarsTrojans", "mars")):
        f = "%s/list_%s_mpc.html" % (out, nm)
        if os.path.exists(f):
            s = re.sub(r"<[^>]+>", " ", open(f).read()); lists[pl] = set(re.findall(r"\b(?:19|20)\d\d [A-Z]{2}\d{0,3}\b", s)) | set(re.findall(r"\((\d{3,7})\)", s))
        else: lists[pl] = None
    if lists.get("uranus") is not None and not lists["uranus"]: lists["uranus"] = {"2011 QF99", "2014 YX49"}      # the MPC page returned no table rows on 2026-12-11; the two Uranus Trojans known from the literature are used instead
    rows = []; tot = []
    for stare, cfg in CFG.items():
        f = "%s/known/known_%s.csv" % (mlib.W, stare)
        if not os.path.exists(f): tot.append(dict(stare=stare, sb_ident="not checked")); continue
        k = pd.read_csv(f); num = k.name.str.extract(r"^\s*(\d+)\s")[0]; prov = k.name.str.extract(r"\(([^)]+)\)")[0]; c = dict(stare=stare, sb_ident=len(k), in_footprint=int((k.n_cov >= 1).sum()), slow_in_footprint=int(((k.n_cov >= 1) & (k.rate <= 6)).sum()))
        for pl, S in lists.items():
            if S is None: c[pl + "_trojans_box"] = "not checked"; continue
            m = num.isin(S) | prov.isin(S); c[pl + "_trojans_box"] = int(m.sum()); c[pl + "_trojans_footprint"] = int((m & (k.n_cov >= 1)).sum()); c[pl + "_trojans_recovered"] = int((m & (k.surv.fillna("") != "")).sum())
            for r in k[m].itertuples(): rows.append(dict(stare=stare, planet=pl, name=r.name, ra=r.ra, dec=r.dec, V=r.V, rateE=r.ra_rate, rateN=r.dec_rate, rate=r.rate, n_cov=r.n_cov, survivor=r.surv, tracklet=r.trkTM, tracklet_n=r.trkTM_n))
        tot.append(c)
    T = pd.DataFrame(tot); T.to_csv(out + "/known_trojans_counts.csv", index=False); K = pd.DataFrame(rows); K.to_csv(out + "/known_trojans.csv", index=False); pd.set_option("display.width", 300)
    print(T.to_string(index=False)); print(K.round(3).to_string(index=False) if len(K) else "no listed Trojan among the sb_ident objects of any stare")
elif mode == "classify":
    tier = sys.argv[2]; pref = sys.argv[3] if len(sys.argv) > 3 else ""; rows = []; DG = np.exp(np.linspace(np.log(0.3), np.log(2000.0), 700))        # A6: grid extended from 120 au
    for stare, cfg in CFG.items():
        f = "%s/search/%s_%s_survivors.csv" % (mlib.W, stare, tier)
        if not stare.startswith(pref) or not os.path.exists(f) or os.path.getsize(f) < 5: continue
        SV = pd.read_csv(f); mjd0 = min(e["mjd"] for e in cfg["exps"])
        for s in SV.itertuples():
            mjd = mjd0 + s.t_h / 24.0; t = Time(mjd, format="mjd", scale="utc"); R, V = roman_helio(cfg, mjd); KE, KN, D = [x.ravel() for x in np.meshgrid([-2, 0, 2], [-2, 0, 2], DG, indexing="ij")]
            mE = s.rateE + KE * s.sig_rate; mN = s.rateN + KN * s.sig_rate; lo, hi = l2lib.bound_rdot_range(s.ra, s.dec, mE, mN, D, R, V); ok = np.isfinite(lo); D, mE, mN, lo, hi = D[ok], mE[ok], mN[ok], lo[ok], hi[ok]; nf = 61
            fg = np.tile(np.linspace(0.002, 0.998, nf), len(D)); Dg = np.repeat(D, nf); rd = np.repeat(lo, nf) + fg * np.repeat(hi - lo, nf); r, v = l2lib.state_from_obs(s.ra, s.dec, np.repeat(mE, nf), np.repeat(mN, nf), Dg, rd, R, V)
            a, e, inc, lam = mean_longitude(r, v); res = dict(sid=s.sid, grade=s.grade, stare=stare, ra=s.ra, dec=s.dec, rate=s.rate, pa=s.pa, n=s.n); rng = lambda m: "%.3g-%.3g" % (Dg[m].min(), Dg[m].max()) if m.any() else "none"
            for pl in PLANETS:
                rp, vp = planet_helio(pl, t); ap, ep, ip, lp = mean_longitude(rp[None, :], vp[None, :]); dl = ((lam - lp[0] + 180) % 360) - 180; base = (np.abs(a / ap[0] - 1) <= 0.03) & (e <= 0.25) & (inc <= 40)
                for L, m in (("L4", base & (dl >= 35) & (dl <= 100)), ("L5", base & (dl <= -35) & (dl >= -100))):
                    res["%s_%s_delta_au" % (pl, L)] = rng(m)
                    if m.any(): j = np.where(m)[0][np.argmin(e[m])]; res["%s_%s_example" % (pl, L)] = "a=%.2f e=%.2f i=%.1f dlam=%+.0f" % (a[j], e[j], inc[j], dl[j])
                res[pl + "_coorbital_any_longitude_au"] = rng(base)
            res["mainbelt_au"] = rng((a > 2.0) & (a < 3.5) & (e < 0.4) & (inc < 40)); res["hilda_au"] = rng((a >= 3.7) & (a <= 4.2) & (e < 0.35) & (inc < 40)); res["centaur_au"] = rng((a > 5.5) & (a < 30.0) & (a * (1 - e) > 5.2) & (inc < 60))
            res["tno_au"] = rng((a >= 30.0) & (a * (1 - e) > 25) & (e < 0.6) & (inc < 60)); res["any_bound_au"] = rng(np.ones(len(a), bool)); tro = [k[:-9] for k, v_ in res.items() if k.endswith("_delta_au") and v_ != "none"]; res["trojan_consistent"] = ";".join(tro)
            res["detached_au"] = rng((a * (1 - e) > 25) & (inc < 60))          # A6
            res["class_U"] = bool(all(res[k] == "none" for k in ("mainbelt_au", "hilda_au", "centaur_au", "tno_au", "detached_au")) and not tro)
            rows.append(res)
    C = pd.DataFrame(rows); C.to_csv("%s/classification_%s%s.csv" % (out, tier, "_" + pref if pref else ""), index=False); pd.set_option("display.width", 320); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 500)
    if len(C): print(C[["sid", "grade", "n", "rate", "pa", "class_U", "trojan_consistent", "mainbelt_au", "hilda_au", "centaur_au", "tno_au", "detached_au"]].round(2).to_string(index=False))
if mode == "neptune":
    # known Neptune Trojans (MPC list with elements) propagated (two-body) to every stare and viewed from Roman: separation from the field centre
    s = re.sub(r"<[^>]+>", " ", open(out + "/list_NeptuneTrojans_mpc.html").read()); rows = []
    for l in s.split("\n"):
        m = re.search(r"((?:19|20)\d\d [A-Z]{2}\d{0,3})\s+(L[45])\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+(\d{8})\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)", l)
        if m: rows.append(dict(des=m.group(1), L=m.group(2), H=float(m.group(5)), epoch=m.group(6), M=float(m.group(7)), peri=float(m.group(8)), node=float(m.group(9)), inc=float(m.group(10)), e=float(m.group(11)), a=float(m.group(12))))
    N = pd.DataFrame(rows); print("MPC Neptune Trojans with elements:", len(N), N.L.value_counts().to_dict()); res = []
    for stare, cfg in CFG.items():
        t = Time(cfg["mjd_mid"], format="mjd", scale="utc"); R, V = roman_helio(cfg, cfg["mjd_mid"]); n0, _, _ = l2lib.basis(cfg["ra0"], cfg["dec0"]); best = None; nin = 0
        for o in N.itertuples():
            t_ep = Time("%s-%s-%s" % (o.epoch[:4], o.epoch[4:6], o.epoch[6:]), scale="tt").tdb.jd; M = np.radians(o.M) + 0.01720209895 / o.a ** 1.5 * (t.tdb.jd - t_ep); E = M
            for _ in range(50): E = E - (E - o.e * np.sin(E) - M) / (1 - o.e * np.cos(E))
            xp = o.a * (np.cos(E) - o.e); yp = o.a * np.sqrt(1 - o.e ** 2) * np.sin(E); w, O, i = np.radians(o.peri), np.radians(o.node), np.radians(o.inc)
            x = (np.cos(O) * np.cos(w) - np.sin(O) * np.sin(w) * np.cos(i)) * xp + (-np.cos(O) * np.sin(w) - np.sin(O) * np.cos(w) * np.cos(i)) * yp
            y = (np.sin(O) * np.cos(w) + np.cos(O) * np.sin(w) * np.cos(i)) * xp + (-np.sin(O) * np.sin(w) + np.cos(O) * np.cos(w) * np.cos(i)) * yp
            z = np.sin(w) * np.sin(i) * xp + np.cos(w) * np.sin(i) * yp; X = RM.T @ np.array([x, y, z]) - R; dl = np.linalg.norm(X); sep = np.degrees(np.arccos(np.clip(n0 @ X / dl, -1, 1))); nin += sep < 0.6
            if best is None or sep < best[0]: best = (sep, o.des, o.L, dl, o.H)
        res.append(dict(stare=stare, n_known_neptune_trojans_within_0p6deg=int(nin), nearest=best[1], nearest_point=best[2], nearest_sep_deg=round(best[0], 2), nearest_delta_au=round(best[3], 1), nearest_H=best[4]))
    Rz = pd.DataFrame(res); Rz.to_csv(out + "/neptune_trojans_near_fields.csv", index=False); print(Rz.to_string(index=False))
