import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kepstreamlib as K

OUT = "work/muse_gaiadr4kepstreams"


def main():
    with open(os.path.join(OUT, "audit.json")) as f:
        audit = json.load(f)
    ra0, dec0 = float(audit["ra0"]), float(audit["dec0"])
    G = pd.read_parquet(os.path.join(OUT, "sample.parquet")).reset_index(drop=True)
    x, y = K.tangent(G["ra"].values, G["dec"].values, ra0, dec0)
    pmra, pmdec, nsmall, nstrat = K.shuffle_pm(
        x, y, G["pmra"].values.astype(float), G["pmdec"].values.astype(float), 20261214)
    G["pmra"] = pmra
    G["pmdec"] = pmdec
    print("injected base: PM-shuffle seed0, small-strata kept", nsmall, flush=True)

    rng = np.random.default_rng(20261214 + 777)
    truths = []
    centres = []
    pmcentres = []
    rows = []
    ninj_list = [30, 60, 120] * 4
    rng.shuffle(ninj_list)
    tries = 0
    while len(truths) < 12 and tries < 10000:
        tries += 1
        i0 = int(rng.integers(0, len(G)))
        cx, cy = float(x[i0]), float(y[i0])
        if abs(cx) > 6.5 or abs(cy) > 6.5:
            continue
        if any(np.hypot(cx - a, cy - b) < 3.5 for a, b in centres):
            continue
        # PM centre: a random sample star PM rounded to the search grid
        j0 = int(rng.integers(0, len(G)))
        pc_ra = float(np.round((pmra[j0] + 32.0) / 2.0) * 2.0 - 32.0)
        pc_dec = float(np.round((pmdec[j0] + 32.0) / 2.0) * 2.0 - 32.0)
        pc_ra = float(np.clip(pc_ra, -32, 32))
        pc_dec = float(np.clip(pc_dec, -32, 32))
        if any(np.hypot(pc_ra - a, pc_dec - b) < 6.0 for a, b in pmcentres):
            continue
        ninj = int(ninj_list[len(truths)])
        theta = float(rng.uniform(0, 180))
        L = 3.0
        uoff = rng.uniform(-L / 2, L / 2, ninj)
        voff = rng.normal(0, 0.06, ninj)
        dx, dy = K.unrotate(uoff, voff, theta)
        mx = cx + dx
        my = cy + dy
        mra, mdec = K.untangent(mx, my, ra0, dec0)
        mpmra = pc_ra + rng.normal(0, 1.2, ninj)
        mpmdec = pc_dec + rng.normal(0, 1.2, ninj)
        tmpl = G.iloc[j0]
        base = dict(tmpl)
        for k in range(ninj):
            r = dict(base)
            r["source_id"] = -1 - len(truths) * 100000 - k
            r["ra"] = float(mra[k] % 360.0)
            r["dec"] = float(mdec[k])
            r["pmra"] = float(mpmra[k])
            r["pmdec"] = float(mpmdec[k])
            rows.append(r)
        centres.append((cx, cy))
        pmcentres.append((pc_ra, pc_dec))
        cra, cdec = K.untangent(np.array([cx]), np.array([cy]), ra0, dec0)
        truths.append(dict(stream_id=len(truths), centre_ra=float(cra[0]) % 360.0,
                           centre_dec=float(cdec[0]), centre_x=cx, centre_y=cy,
                           theta_deg=theta, L_deg=L, N_inj=ninj,
                           pmra_c=pc_ra, pmdec_c=pc_dec))
        print(truths[-1], flush=True)
    if len(truths) < 12:
        raise SystemExit("could not place 12 injections in %d tries" % tries)
    inj = pd.DataFrame(rows, columns=G.columns)
    H = pd.concat([G, inj], ignore_index=True)
    H.to_parquet(os.path.join(OUT, "inject_sample.parquet"), index=False)
    pd.DataFrame(truths).to_csv(os.path.join(OUT, "inject_truth.csv"), index=False)
    print("injected sample rows", len(H), "injected", len(inj), flush=True)


if __name__ == "__main__":
    main()
