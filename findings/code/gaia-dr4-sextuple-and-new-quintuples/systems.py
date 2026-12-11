"""Count members per co-moving group with the PREREG.md rules and rank the groups.

Inputs: derived/groups.parquet, derived/links.parquet, gaia/{two_body,multi,accel,nonlin,veb,rpair}.parquet,
optional tess/<source_id>.json.  Output: derived/systems.parquet (one row per group) and
derived/members.parquet (one row per source, with the evidence for each counted star).
"""
import os, json, pathlib
import numpy as np, pandas as pd

D = pathlib.Path(os.path.expanduser("~/data/star-multiples"))
G_ = D / "gaia"; OUT = D / "derived"

ROBUST_SB = {"SB1", "SB2", "AstroSpectroSB1", "AstroSpectroSB2", "EclipsingSpectroSB1", "EclipsingSpectroSB2", "EclipsingBinary"}
SB2_TYPES = {"SB2", "AstroSpectroSB2", "EclipsingSpectroSB2"}
SCAN = lambda t: "ScanAngle" in str(t)
ALIASES = (31.7, 62.9, 189.0)


def rd(name):
    f = G_ / f"{name}.parquet"
    return pd.read_parquet(f) if f.exists() else pd.DataFrame(columns=["source_id"])


def is_alias(P):
    return any(abs(P / a - 1) < 0.05 for a in ALIASES)


def same_period(a, b):
    """Same companion if periods agree within 5% (P < 200 d) or 20% (longer: SB1-only and astrometric
    long-period fits of one companion often differ by 5-15%)."""
    tol = 0.20 if max(a, b) > 200 else 0.05
    return abs(a / b - 1) < tol


def stable_ratio_fails(a, b):
    """Two Gaia orbits on one source can only be two companions if the pair of orbits is dynamically
    stable (Mardling-Aarseth: P_out/P_in > ~5 for q~1, moderate e). Otherwise they describe one companion."""
    return max(a, b) / min(a, b) < 5


def distinct_periods(rows):
    """rows: list of (P, robust, label). Collapse rows whose periods match (same companion);
    a period is robust if any of its rows is."""
    out = []
    for P, rob, lab in sorted(rows, key=lambda x: (not x[1], x[0] if np.isfinite(x[0]) else 1e9)):
        for o in out:
            gaia_pair = not lab.startswith("TESS") and not any(l.startswith("TESS") for l in o["labels"])
            if np.isfinite(P) and np.isfinite(o["P"]) and (same_period(P, o["P"]) or (gaia_pair and stable_ratio_fails(P, o["P"]))):
                o["robust"] |= rob; o["labels"].append(lab); break
        else:
            out.append(dict(P=P, robust=rob, labels=[lab]))
    return out


from .lanes import tess_nearby_ids
TN_GAIA, TN_TIC = tess_nearby_ids()
TESS_SEEN = {}  # grp -> {(tic, P)} already counted
GROUP_NSS_P = {}  # grp -> NSS periods of all members


def harmonic_any(p1, p2, tol=0.01):
    r = p2 / p1
    return any(abs(r - a / b) < tol * a / b for a in range(1, 6) for b in range(1, 6))


CONTAM = {}  # source_id -> (sep_arcsec, dG) of the closest neighbour within 5" with G < G_member + 3


def load_contam(M):
    f = OUT / "neighbours.parquet"
    if not f.exists():
        return
    nb = pd.read_parquet(f)
    g = dict(zip(M.source_id, M.G))
    for r in nb.itertuples():
        gm = g.get(r.member)
        if gm is None or not np.isfinite(r.phot_g_mean_mag):
            continue
        dG = r.phot_g_mean_mag - gm
        if dG < 3:
            sep = np.hypot((r.ra - M.loc[M.source_id == r.member, "ra"].values[0]) * np.cos(np.radians(r.dec)), r.dec - M.loc[M.source_id == r.member, "dec"].values[0]) * 3600
            if r.member not in CONTAM or sep < CONTAM[r.member][0]:
                CONTAM[r.member] = (float(sep), float(dG))


def prf_verdict(sid, P):
    """True if the PRF fit puts the eclipse on a blend made only of system members (significant, depth<=1)
    and no non-member blend can host it; False if a non-member hosts it; None if not checked."""
    import glob
    fs = [f for f in glob.glob(str(OUT.parent / f"verify/prf_*_{P:.4f}.json"))]
    if not fs:
        return None
    r = json.load(open(fs[0]))
    ok = [b for b in r["blends"] if b["snr"] > 5 and 0 < b["depth"] <= 1]
    if not ok:
        return None
    def must_be_member(b):
        # a mixed blend hosts a member's eclipse if the non-members' flux share is smaller than the depth
        f = 10 ** (-0.4 * np.array(b["G"])); nm = f[~np.array(b["in_system"])].sum() / f.sum()
        return all(b["in_system"]) or (b["depth"] - 3 * b["err"]) > nm
    members_only = [b for b in ok if must_be_member(b)]
    others = [b for b in ok if not must_be_member(b)]
    if members_only and not others:
        return True
    if others and not members_only:
        return False
    return None


def member_evidence(src, tb, mo, ac, nl, veb, tess_dir, resolved_acc_pred):
    """Return (robust_extra, cand_extra, notes) for one Gaia source."""
    sid = src.source_id
    rows, notes = [], []
    near = CONTAM.get(sid)
    astro_bad = near is not None and near[0] < 5.0      # astrometric fits disturbed by a neighbour (PREREG test 3)
    spec_bad = near is not None and near[0] < 2.0       # RVS window blends
    sb2 = False
    for r in tb.get(sid, []):
        t = r["solution_type"]; P = r.get("period", np.nan)
        if str(t).startswith("Pulsation"):
            continue
        sig = r.get("significance", np.nan)
        if SCAN(t):
            rows.append((P, False, f"{t} {P:.2f}d (scan-angle: candidate)")); continue
        if np.isfinite(P) and is_alias(P):
            rows.append((P, False, f"{t} {P:.2f}d (near scan alias)")); continue
        if t in ("Orbital",):
            rob = np.isfinite(sig) and sig >= 10 and not astro_bad
            rows.append((P, rob, f"Orbital {P:.1f}d sig={sig:.1f}" + (f" [neighbour {near[0]:.1f}\" dG={near[1]:.1f}]" if astro_bad else "")))
        elif t in ROBUST_SB:
            bad = spec_bad or (astro_bad and t.startswith("Astro"))
            rows.append((P, not bad, f"{t} {P:.2f}d" + (" [neighbour]" if bad else "")))
            sb2 |= t in SB2_TYPES
        elif t == "OrbitalAlternative":
            rows.append((P, False, f"OrbitalAlternative {P:.1f}d (alt. of the main fit)"))
        else:  # OrbitalPoorlyConstrained, VIMO ...
            rows.append((P, False, f"{t} {P:.1f}d"))
    for r in mo.get(sid, []):
        P1, P2 = r.get("period", np.nan), r.get("period2", np.nan)
        sig = r.get("significance", np.nan)
        t = r.get("solution_type", "")
        # OrbitalAlternative* are alternatives to the main astrometric fit: candidates only.
        # SB1SB1 / SB2SB1 / *TrendSB1 are the main spectroscopic solutions.
        rob = np.isfinite(sig) and sig >= 10 and not t.startswith("OrbitalAlternative")
        if np.isfinite(P1) and np.isfinite(P2):
            ratio = max(P1, P2) / min(P1, P2)
            stable = ratio > 5  # ~Mardling-Aarseth for q~1, e~0.3 (PREREG test 4; exact check in verify)
            rows.append((min(P1, P2), rob and stable, f"{t} Pin {min(P1, P2):.1f}d sig={sig:.1f}"))
            rows.append((max(P1, P2), rob and stable, f"{t} Pout {max(P1, P2):.1f}d ratio={ratio:.1f}"))
        else:  # orbit + acceleration / jerk / RV trend: one orbit and one long-period companion
            rows.append((P1, rob, f"{t} P {P1:.1f}d sig={sig:.1f}"))
            rows.append((np.nan, False, f"{t} outer trend (candidate)"))
    if sid in veb:
        f = veb[sid]
        P = 1.0 / f if f and np.isfinite(f) and f > 0 else np.nan
        rows.append((P, False, f"Gaia vari EB {P:.3f}d (needs pixel check)"))
    tj = tess_dir / f"{sid}.json"
    if tj.exists():
        t = json.load(open(tj))
        if t.get("tic") in TN_TIC or sid in TN_GAIA:
            notes.append("TESS skipped: tess-nearby's star (lane rule)"); t = {}
        for p in t.get("periods", []):
            if p.get("harmonic_of_previous") or not p.get("consistent") or p["depth"] < 0.002:
                continue  # inconsistent, or too shallow to tell from pulsation/spots
            key = (t.get("tic"), round(p["P"], 3))
            seen = TESS_SEEN.setdefault(src.grp, set())
            if any((k[0] == key[0] and harmonic_any(k[1], key[1])) or abs(k[1] / key[1] - 1) < 0.005 for k in seen):
                continue  # same signal already credited in this system (same TESS star, or leaked from a brighter member)
            if any(abs(gp / p["P"] - 1) < 0.01 for gp in GROUP_NSS_P.get(src.grp, [])):
                continue  # TESS shows a period Gaia already counts for a member (e.g. light leaking from a bright SB/EB)
            TESS_SEEN[src.grp].add(key)
            pc = prf_verdict(sid, p["P"])  # True / False / None (not checked)
            if pc is False:
                continue
            rows.append((p["P"], bool(pc), f"TESS {p['P']:.4f}d depth={p['depth']:.4f} snr={p['snr']:.0f} pix={pc}"))
            # eclipse depth bounded below by EB on equal-period NSS: collapse handled by distinct_periods
    per = distinct_periods(rows)
    rob = sum(1 for p in per if p["robust"]); cand = sum(1 for p in per if not p["robust"])
    # nonlinear spectro (RV trend) = long-period companion, candidate
    if sid in nl and not per:
        cand += 1; notes.append("RV trend (nss_non_linear_spectro)")
    if sid in ac:
        a = ac[sid]
        meas = np.hypot(a.get("acceleration_ra", 0) or 0, a.get("acceleration_dec", 0) or 0)
        sig = a.get("significance", np.nan)
        pred = resolved_acc_pred.get(sid, 0.0)
        if not per:
            if np.isfinite(sig) and sig >= 10 and pred < meas / 3 and not astro_bad:
                rob += 1; notes.append(f"accel sig={sig:.1f} |a|={meas:.3f} pred_from_resolved={pred:.3f} mas/yr2")
            else:
                cand += 1; notes.append(f"accel sig={sig} (candidate; pred_from_resolved={pred:.3f}, meas={meas:.3f})")
    if near is not None and near[0] < 5.0 and not per and not (sid in ac):
        notes.append(f"RUWE/ipd not counted: neighbour {near[0]:.1f}\" dG={near[1]:.1f}")
    elif not per and not (sid in ac) and np.isfinite(src.ruwe) and src.ruwe > 1.4:
        cand += 1; notes.append(f"RUWE {src.ruwe:.2f}")
    elif not per and not (sid in ac) and (src.ipd_frac_multi_peak or 0) > 10:
        cand += 1; notes.append(f"ipd_frac_multi_peak {src.ipd_frac_multi_peak}")
    notes = [l for p in per for l in p["labels"]] + notes
    return rob, cand, notes, per


def by_sid(df, multi=True):
    d = {}
    for r in df.to_dict("records"):
        d.setdefault(r["source_id"], []).append(r) if multi else d.__setitem__(r["source_id"], r)
    return d


def main(min_gsize=2):
    G = pd.read_parquet(OUT / "groups.parquet")
    L = pd.read_parquet(OUT / "links.parquet")
    G = G[(G.gsize >= min_gsize) & (G.gsize <= 30)]  # larger = cluster/association cores
    tb = by_sid(rd("two_body")); mo = by_sid(rd("multi"))
    ac = by_sid(rd("accel"), multi=False); nl = by_sid(rd("nonlin"), multi=False)
    v = rd("veb"); veb = dict(zip(v.source_id, v.frequency)) if len(v) else {}
    known = json.load(open(D / "cats/skydex_ids.json"))
    tess_dir = D / "tess"
    # predicted acceleration on each member from every other resolved member: a = 4 pi^2 M / s^2 (AU/yr^2) * plx (mas)
    pred = {}
    for g, grp in G.groupby("grp"):
        ra = np.radians(grp.ra.values); de = np.radians(grp.dec.values); plx = grp.parallax.values; m = grp.mass.values
        for a in range(len(grp)):
            best = 0.0
            for b in range(len(grp)):
                if a == b: continue
                c = np.sin(de[a]) * np.sin(de[b]) + np.cos(de[a]) * np.cos(de[b]) * np.cos(ra[a] - ra[b])
                s_au = np.degrees(np.arccos(np.clip(c, -1, 1))) * 3600 * 1000 / plx[a]
                best += 4 * np.pi ** 2 * m[b] / max(s_au, 1) ** 2 * plx[a]
            pred[grp.source_id.values[a]] = best
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    Lr = L[L.R < 1e-3]
    rows_all = np.r_[Lr.i.values, Lr.j.values]
    n = int(max(G.row.max(), L.j.max())) + 1
    A = coo_matrix((np.ones(len(Lr)), (Lr.i.values, Lr.j.values)), shape=(n, n))
    _, rlab = connected_components(A, directed=False)
    bright = G.sort_values("phot_g_mean_mag").groupby("grp").row.first()
    robust_res = set(G.row[rlab[G.row.values] == rlab[bright.loc[G.grp].values]])
    load_contam(G.rename(columns={"phot_g_mean_mag": "G"}))
    for r in G.itertuples():
        ps = [x.get("period") for x in tb.get(r.source_id, [])] + [x.get("period") for x in mo.get(r.source_id, [])]
        GROUP_NSS_P.setdefault(r.grp, []).extend([x for x in ps if x is not None and np.isfinite(x)])
    # process members bright-first so a signal is credited to the brightest member that shows it
    G = G.sort_values(["grp", "phot_g_mean_mag"])
    mem = []
    for r in G.itertuples():
        rob, cand, notes, per = member_evidence(r, tb, mo, ac, nl, veb, tess_dir, pred)
        res_ok = r.row in robust_res
        if not res_ok:  # candidate resolved member: all its stars go to the upper count
            cand, rob, base = cand + rob + 1, 0, 0
            notes = ["resolved link only at candidate level (R>=1e-3)"] + notes
        else:
            base = 1
        mem.append(dict(grp=r.grp, source_id=r.source_id, G=r.phot_g_mean_mag, plx=r.parallax, mass=r.mass, wd=r.wd, ruwe=r.ruwe,
                        ra=r.ra, dec=r.dec, robust_stars=base + rob, cand_extra=cand, evidence="; ".join(notes),
                        known=";".join(known.get(str(r.source_id), []))))
    M = pd.DataFrame(mem)
    # close co-moving companions without BP-RP (starmult.close; PREREG change log 11 Dec 2026)
    cf = OUT / "close_companions.csv"
    if cf.exists():
        cc = pd.read_csv(cf)
        for c in cc[cc.comoving].itertuples():
            k = M.index[M.source_id == c.member]
            if len(k):
                M.loc[k, "robust_stars"] += 1
                M.loc[k, "evidence"] = (f"close co-moving companion {c.source_id} at {c.sep:.2f}\" G={c.G:.2f} plx={c.plx:.2f}+-{c.plx_err:.2f} dv={c.dv:.2f}<vorb {c.vorb:.2f} km/s; "
                                        + M.loc[k, "evidence"].iloc[0]).rstrip("; ")
    # link quality per group
    Lg = L.groupby("grp").agg(maxR=("R", "max"), max_dv_ratio=("dv", "max"), max_s_au=("s_au", "max"), nlinks=("i", "size"))
    S = M.groupby("grp").agg(n_resolved=("source_id", "size"), robust_n=("robust_stars", "sum"), cand=("cand_extra", "sum"),
                             G_min=("G", "min"), plx=("plx", "median"), ra=("ra", "first"), dec=("dec", "first"),
                             known=("known", lambda x: ";".join(sorted({k for v in x for k in v.split(";") if k}))))
    S["upper_n"] = S.robust_n + S.cand
    S = S.join(Lg)
    S = S.sort_values(["robust_n", "upper_n"], ascending=False)
    M.to_parquet(OUT / "members.parquet"); S.to_parquet(OUT / "systems.parquet")
    print(S.head(40).to_string())


if __name__ == "__main__":
    main()
