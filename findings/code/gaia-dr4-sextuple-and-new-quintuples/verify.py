"""Hard checks for the best systems (PREREG 'Tests'):
  pixel  <source_id> : TESS difference-image location of every eclipse period found on that source
  stab   <grp>       : Mardling-Aarseth (2001) check at every level of the hierarchy we can build
  shuffle <grp>      : whole-system chance test (positions shifted 0.5-2 deg, 1000 trials)
Results go to ~/data/star-multiples/verify/<what>_<id>.json.
"""
import os, sys, json, io, pathlib
import numpy as np, pandas as pd, requests

D = pathlib.Path(os.path.expanduser("~/data/star-multiples"))
OUT = D / "verify"; OUT.mkdir(exist_ok=True)
URL = "https://gea.esac.esa.int/tap-server/tap/sync"


def cone(ra, dec, r_as, gmax=19.5):
    q = (f"SELECT source_id, ra, dec, phot_g_mean_mag, parallax, pmra, pmdec FROM gaiadr4.gaia_source "
         f"WHERE phot_g_mean_mag < {gmax} AND 1=CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{ra},{dec},{r_as/3600}))")
    r = requests.post(URL, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), timeout=120)
    r.raise_for_status()
    return pd.read_csv(io.StringIO(r.text))


def pixel(sid):
    from . import tess
    M = pd.read_parquet(D / "derived/members.parquet")
    m = M[M.source_id == int(sid)].iloc[0]
    grp_ids = set(M[M.grp == m.grp].source_id)
    t = json.load(open(D / f"tess/{sid}.json"))
    nb = cone(m.ra, m.dec, 90)
    # propagate to ~2021 for the TESS epoch
    dt = 3.5
    nb["ra21"] = nb.ra + nb.pmra.fillna(0) * dt / 3.6e6 / np.cos(np.radians(nb.dec))
    nb["dec21"] = nb.dec + nb.pmdec.fillna(0) * dt / 3.6e6
    neigh = [(r.source_id, r.ra21, r.dec21, r.phot_g_mean_mag) for r in nb.itertuples()]
    ra0 = float(nb.loc[nb.source_id == int(sid), "ra21"].iloc[0]) if (nb.source_id == int(sid)).any() else m.ra
    de0 = float(nb.loc[nb.source_id == int(sid), "dec21"].iloc[0]) if (nb.source_id == int(sid)).any() else m.dec
    res = dict(source_id=int(sid), grp=int(m.grp), tic=t.get("tic"), periods=[])
    for p in t.get("periods", []):
        if p.get("harmonic_of_previous"):
            continue
        pc = tess.pixel_check(ra0, de0, p["P"], p["T0"], p["dur"], neigh, n_sectors=4)
        # verdict: per sector, nearest source to the difference centroid; a member if it is in the group
        near = [s["nearest"][0] for s in pc if s["nearest"] and s["peak_snr"] > 5]
        verdict = None
        if near:
            ids = [n["source_id"] for n in near]
            best = max(set(ids), key=ids.count)
            dists = [n["dist_to_centroid_arcsec"] for n in near if n["source_id"] == best]
            # sources within 8" of the winner cannot be told apart at TESS resolution
            w = nb[nb.source_id == best].iloc[0]
            close = nb[np.hypot((nb.ra21 - w.ra21) * np.cos(np.radians(w.dec21)), nb.dec21 - w.dec21) * 3600 < 8]
            ambiguous = sorted(set(close.source_id))
            verdict = dict(source=int(best), votes=ids.count(best), of=len(ids), median_dist_arcsec=float(np.median(dists)),
                           ambiguous_with=[int(a) for a in ambiguous if a != best],
                           all_candidates_in_system=bool(all(a in grp_ids for a in ambiguous)),
                           in_system=bool(best in grp_ids))
        res["periods"].append(dict(P=p["P"], depth=p["depth"], snr=p["snr"], consistent=p.get("consistent"), sectors=pc, verdict=verdict))
    json.dump(res, open(OUT / f"pixel_{sid}.json", "w"), indent=1, default=float)
    for p in res["periods"]:
        print(round(p["P"], 4), round(p["depth"], 4), "consistent", p["consistent"], "->", p["verdict"])
    return res


def ma01(a_out_over_a_in, q_out, e_out=0.3, incl_deg=0.0):
    """Mardling & Aarseth (2001): stable if a_out/a_in > 2.8 (1+q_out)^(2/5) (1+e_out)^(2/5) (1-e_out)^(-6/5) (1 - 0.3 i/180)."""
    crit = 2.8 * (1 + q_out) ** 0.4 * (1 + e_out) ** 0.4 * (1 - e_out) ** -1.2 * (1 - 0.3 * incl_deg / 180)
    return a_out_over_a_in / crit, crit


def a_from_P(P_days, M):
    return (M * (P_days / 365.25) ** 2) ** (1 / 3)


def shuffle(grps, n_trials=1000, seed=1):
    """Whole-system chance test: put each system's members (their parallax and proper motion) at 1000
    random positions 0.5-2 deg away and count how often field stars give as many links as the real
    system has, within the system's largest link separation (PREREG test 1)."""
    from scipy.spatial import cKDTree
    from .groups import load, unitvec
    s = load()
    xyz = unitvec(s.ra.values, s.dec.values); tree = cKDTree(xyz)
    M = pd.read_parquet(D / "derived/members.parquet"); L = pd.read_parquet(D / "derived/links.parquet")
    rng = np.random.default_rng(seed)
    out = {}
    for g in grps:
        m = M[M.grp == g].sort_values("G"); l = L[L.grp == g]
        p0 = m.iloc[0]
        smax = l.sep_as.max(); n_need = len(m) - 1
        sid = s.index[s.source_id == p0.source_id][0]
        plx, pe = s.parallax[sid], s.parallax_error[sid]
        pmra, pmdec = s.pmra[sid], s.pmdec[sid]
        dmu_max = (l.dmu.max()); dplx_max = max(l.dplx.max(), 3 * pe)
        hits = []
        for k in range(n_trials):
            r = rng.uniform(0.5, 2.0); th = rng.uniform(0, 2 * np.pi)
            dec = np.clip(p0.dec + r * np.sin(th), -89.9, 89.9); ra = p0.ra + r * np.cos(th) / np.cos(np.radians(p0.dec))
            ks = np.asarray(tree.query_ball_point(unitvec(np.array([ra]), np.array([dec]))[0], 2 * np.sin(np.radians(smax / 3600) / 2)))
            if len(ks) == 0:
                hits.append(0); continue
            ok = (np.abs(s.parallax.values[ks] - plx) <= dplx_max) & (np.hypot(s.pmra.values[ks] - pmra, s.pmdec.values[ks] - pmdec) <= dmu_max)
            hits.append(int(ok.sum()))
        hits = np.array(hits)
        out[int(g)] = dict(n_companions=int(n_need), max_sep_as=float(smax), dmu_max=float(dmu_max), dplx_max=float(dplx_max),
                           mean_chance_companions=float(hits.mean()), p_ge_1=float((hits >= 1).mean()),
                           p_ge_all=float((hits >= n_need).mean()), trials=n_trials)
        print(g, out[int(g)], flush=True)
    f = OUT / "shuffle.json"
    allr = json.load(open(f)) if f.exists() else {}
    allr.update({str(k): v for k, v in out.items()})
    json.dump(allr, open(f, "w"), indent=1)
    return out


if __name__ == "__main__":
    what, arg = sys.argv[1], sys.argv[2]
    if what == "pixel":
        pixel(arg)
    elif what == "shuffle":
        shuffle([int(x) for x in sys.argv[2:]])
