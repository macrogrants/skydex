"""PREREG A5 audit: are the published Gaia DR2/EDR3 'unbound' stars unbound in DR4?"""
import json
import numpy as np
from astropy.table import Table, join
from tap import query
from pathlib import Path
DATA = Path(__file__).parent / 'results'
DATA.mkdir(exist_ok=True)


import kin


GS_COLS = """g.source_id, g.ra, g.dec, g.parallax, g.parallax_error, g.pmra, g.pmra_error, g.pmdec, g.pmdec_error,
g.parallax_pmra_corr, g.parallax_pmdec_corr, g.pmra_pmdec_corr, g.tentative_parallax_bias, g.ruwe, g.phot_g_mean_mag,
g.radial_velocity, g.radial_velocity_error, g.rv_expected_sig_to_noise"""
COLS = GS_COLS


def fill(t):
    for c in t.colnames:
        if hasattr(t[c], "filled") and t[c].dtype.kind == "f":
            t[c] = t[c].filled(np.nan)
    return t

V0 = float(np.ravel(kin.vesc(np.array([kin.R0]), np.array([kin.ZSUN])))[0])  # McMillan17 v_esc at the Sun
BAR = 478.0  # Deason+2019 2-sigma low


def ids_to_dr4(a):
    dr2 = [int(x) for x, r in zip(a["source_id"], a["gaia_release"]) if str(r) == "DR2"]
    m23 = query(f"""SELECT dr2_source_id, dr3_source_id, angular_distance, magnitude_difference FROM gaiadr3.dr2_neighbourhood
        WHERE dr2_source_id IN ({','.join(map(str, dr2))})""", async_=False)
    best = {}
    for r in m23:  # best = smallest angular distance
        k = int(r["dr2_source_id"])
        if k not in best or r["angular_distance"] < best[k][1]:
            best[k] = (int(r["dr3_source_id"]), float(r["angular_distance"]), float(r["magnitude_difference"]))
    dr3 = {}
    for x, rel in zip(a["source_id"], a["gaia_release"]):
        x = int(x)
        dr3[x] = best[x][0] if str(rel) == "DR2" and x in best else (x if str(rel) != "DR2" else None)
    d3 = [v for v in dr3.values() if v]
    m34 = query(f"""SELECT source_id, dr3_source_id, angular_distance, magnitude_difference FROM gaiadr4.dr3_neighbourhood
        WHERE dr3_source_id IN ({','.join(map(str, d3))})""", async_=False)
    b4 = {}
    for r in m34:
        k = int(r["dr3_source_id"])
        if k not in b4 or r["angular_distance"] < b4[k][1]:
            b4[k] = (int(r["source_id"]), float(r["angular_distance"]), float(r["magnitude_difference"]))
    out = []
    for x in a["source_id"]:
        x = int(x); d = dr3.get(x)
        out.append((x, d, b4[d][0] if d in b4 else None, b4[d][1] if d in b4 else np.nan, b4[d][2] if d in b4 else np.nan,
                    best[x][1] if x in best else 0.0))
    return out


def main():
    a = Table.read(Path(__file__).parent / "audit_list.csv", format="ascii.csv")
    mp = ids_to_dr4(a)
    dr4 = [m[2] for m in mp if m[2]]
    g = fill(query(f"SELECT {COLS} FROM gaiadr4.gaia_source AS g WHERE g.source_id IN ({','.join(map(str, set(dr4)))})", async_=False))
    dr2p = query(f"SELECT source_id, parallax AS plx_dr2, parallax_error AS plx_err_dr2, radial_velocity AS rv_dr2 FROM gaiadr2.gaia_source WHERE source_id IN ({','.join(str(int(x)) for x,r in zip(a['source_id'],a['gaia_release']) if str(r)=='DR2')})", async_=False)
    rows = []
    for (pub, d3, d4, sep34, dmag34, sep23), ar in zip(mp, a):
        rec = dict(pub_id=pub, name=str(ar["name"]), ref=str(ar["ref"]), pub_release=str(ar["gaia_release"]),
                   pub_v=str(ar["v_gc_kms"]), pub_rv=str(ar["rv_kms"]), pub_p=str(ar["p_unbound"]), dr4_id=d4 or -1,
                   sep23=sep23, sep34=sep34, dmag34=dmag34)
        if d4 and d4 in set(int(x) for x in g["source_id"]):
            r = g[g["source_id"] == d4][0]
            rng = np.random.default_rng(d4 % 2**32)
            if np.isfinite(r["radial_velocity"]) and np.isfinite(r["parallax"]):
                plx, pmra, pmdec, rv = kin.draw_astrometry(r, 20000, rng)
                ok = plx > 0
                x, y, z, vx, vy, vz = kin.to_galcen(np.full(ok.sum(), r["ra"]), np.full(ok.sum(), r["dec"]), 1 / plx[ok],
                                                     pmra[ok], pmdec[ok], rv[ok])
                v = np.sqrt(vx**2 + vy**2 + vz**2); ve = kin.vesc(np.hypot(x, y), z)
                ratio = np.concatenate([v / ve, np.full((~ok).sum(), np.inf)])
                rec.update(v_med=np.median(v), v_9987=np.percentile(v, 99.87), p_ub=float(np.mean(ratio > 1)),
                           vesc_crit_R0=V0 * np.percentile(ratio, 99.87), frac_neg_plx=float(np.mean(~ok)))
            rec.update(dr4_rv=float(r["radial_velocity"]), dr4_rv_err=float(r["radial_velocity_error"]),
                       esn=float(r["rv_expected_sig_to_noise"]), dr4_plx=float(r["parallax"]), dr4_plx_err=float(r["parallax_error"]),
                       poe=float(r["parallax"] / r["parallax_error"]), ruwe=float(r["ruwe"]), G=float(r["phot_g_mean_mag"]))
        rows.append(rec)
    t = Table(rows)
    t = join(t, dr2p, keys_left="pub_id", keys_right="source_id", join_type="left") if len(dr2p) else t
    for k in t.colnames:
        if hasattr(t[k], "filled") and t[k].dtype.kind == "f":
            t[k] = t[k].filled(np.nan)
    def cat(r):
        if r["dr4_id"] < 0:
            return "no_dr4_match"
        if not np.isfinite(r.get("dr4_rv", np.nan)) if "dr4_rv" in t.colnames else True:
            return "no_dr4_rv"
        if not (r["esn"] >= 10) or not (r["poe"] >= 5):
            return "low_quality"
        return "bound" if r["vesc_crit_R0"] < BAR else "not_excluded"
    t["category"] = [cat(r) for r in t]
    t.write(DATA / "audit.fits", overwrite=True)
    t.write(DATA / "audit.csv", overwrite=True)
    from collections import Counter
    s = dict(Counter(t["category"])); s["n"] = len(t); s["v_esc_sun_model"] = V0; s["bar"] = BAR
    s["max_vesc_crit_among_bound"] = float(np.nanmax(t["vesc_crit_R0"][t["category"] == "bound"])) if np.any(t["category"] == "bound") else None
    (DATA / "audit_summary.json").write_text(json.dumps(s, indent=1))
    print(json.dumps(s, indent=1))
    for k in ["v_med", "v_9987", "vesc_crit_R0", "dr4_rv", "dr4_plx", "plx_dr2", "poe", "esn", "p_ub", "sep23", "sep34"]:
        if k in t.colnames:
            t[k].format = "%.3f" if k in ("dr4_plx", "plx_dr2", "p_ub", "sep23", "sep34") else "%.0f"
    t["name", "pub_release", "dr4_id", "sep23", "sep34", "pub_rv", "dr4_rv", "pub_v", "v_med", "v_9987", "vesc_crit_R0", "plx_dr2", "dr4_plx", "poe", "esn", "category"].pprint(max_lines=-1, max_width=300)


if __name__ == "__main__":
    main()
