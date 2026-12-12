"""Stage 9: long-dip search over the stage-7 field (rules fixed in prereg_s9_dips.md, sha256 in prereg_s9_dips.sha256).

Usage: python s9_dips.py LCSTORE.pkl OUT.csv
LCSTORE is the stage-7 pickle: (r_lcs, g_lcs), each {oid: (ra, dec, mjd[], mag[], magerr[])}.
Writes one row per candidate (rule 6) with its class (rule 7) and, for recurrent ones, the best box-search
period (rule 8). Also writes OUT_events.csv (every event of every candidate) and OUT_masked.txt (masked exposures).
"""
import sys, pickle, numpy as np, pandas as pd
from astropy.coordinates import SkyCoord
from astropy.timeseries import BoxLeastSquares
import astropy.units as u


def robust(m):
    m0 = np.median(m)
    return m0, 1.4826 * np.median(np.abs(m - m0))


def main(store, out):
    r_lcs, g_lcs = pickle.load(open(store, "rb"))
    oids = list(r_lcs)
    # rule 2: bad exposures, from all r stars
    keys, flags = [], []
    for k in oids:
        _, _, t, m, e = r_lcs[k]
        m0, s = robust(m)
        z = (m - m0) / np.sqrt(s ** 2 + e ** 2)
        keys.append(np.round(t, 4)); flags.append(z > 4)
    allk, allf = np.concatenate(keys), np.concatenate(flags)
    uk, inv = np.unique(allk, return_inverse=True)
    nobs = np.bincount(inv); nbad = np.bincount(inv, weights=allf)
    masked = set(uk[(nobs >= 20) & (nbad / np.maximum(nobs, 1) > 0.02)])
    open(out.replace(".csv", "_masked.txt"), "w").write("\n".join(f"{x:.4f}" for x in sorted(masked)))
    print(f"exposures {len(uk)}, masked {len(masked)}", flush=True)
    masked_arr = np.array(sorted(masked))

    gid = np.array(list(g_lcs))
    gc = SkyCoord(np.array([g_lcs[k][0] for k in gid]) * u.deg, np.array([g_lcs[k][1] for k in gid]) * u.deg)
    rows, events = [], []
    for k in oids:
        ra, dec, t, m, e = r_lcs[k]
        o = np.argsort(t); t, m, e = t[o], m[o], e[o]
        good = ~np.isin(np.round(t, 4), masked_arr)
        t, m, e = t[good], m[good], e[good]
        m0, s = robust(m)
        z = (m - m0) / np.sqrt(s ** 2 + e ** 2)
        dip = (z > 5) & (m - m0 > 0.08)
        nd = int(dip.sum())
        if nd < 4 or s > 0.05 or nd / len(t) > 0.15:
            continue
        # rule 4: runs of >= 2 consecutive dip points
        runs, cur = [], []
        for i in range(len(t)):
            if dip[i]:
                cur.append(i)
            else:
                if len(cur) >= 2: runs.append(cur)
                cur = []
        if len(cur) >= 2: runs.append(cur)
        if not runs:
            continue
        # rule 5: g confirmation
        sep = SkyCoord(ra * u.deg, dec * u.deg).separation(gc).arcsec
        near = np.where(sep < 1.5)[0]
        nconf, gk = 0, ""
        if len(near):
            gk = gid[near[np.argmax([len(g_lcs[gid[j]][2]) for j in near])]]
            _, _, tg, mg, eg = g_lcs[gk]
            g0, sg = robust(mg)
            zg = (mg - g0) / np.sqrt(sg ** 2 + eg ** 2)
            for i in np.where(dip)[0]:
                j = np.where(np.abs(tg - t[i]) < 0.25)[0]
                if len(j) and np.any(zg[j] > 3):
                    nconf += 1
        if nconf < 2:
            continue
        td = t[dip]
        cls = "recurrent" if (td.max() - td.min() > 10 and len(runs) >= 2) else "single"
        P = dur = t0 = np.nan
        if cls == "recurrent":
            y = m - m0
            bls = BoxLeastSquares(t, y, dy=np.sqrt(s ** 2 + e ** 2))
            periods = np.exp(np.linspace(np.log(10), np.log(1000), 20000))
            res = bls.power(periods, [0.1, 0.3, 1.0, 3.0, 9.9], objective="snr")
            b = int(np.argmax(res.power))
            P, dur, t0 = res.period[b], res.duration[b], res.transit_time[b]
        depth = float(np.median(np.sort(m[dip] - m0)[-3:]))
        rows.append(dict(oid=k, ra=ra, dec=dec, n=len(t), m0=m0, scatter=s, n_dip=nd, n_events=len(runs),
                         g_oid=gk, n_gconf=nconf, depth=depth, first=td.min(), last=td.max(), cls=cls,
                         P_box=P, dur_box=dur, t0_box=t0))
        for r_ in runs:
            events.append(dict(oid=k, t_start=t[r_[0]], t_end=t[r_[-1]], n=len(r_),
                               depth=float(np.max(m[r_] - m0))))
    df = pd.DataFrame(rows)
    if len(df):
        df = df.sort_values(["cls", "depth"], ascending=[True, False])
    df.to_csv(out, index=False)
    pd.DataFrame(events).to_csv(out.replace(".csv", "_events.csv"), index=False)
    nrec = int((df.cls == "recurrent").sum()) if len(df) else 0
    print(f"candidates {len(df)}: {nrec} recurrent, {len(df) - nrec} single", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
