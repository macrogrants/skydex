"""Catalogue-level selection of classes A, B, C (cuts.json) with their controls, tile by tile.
Modes: real; classA controls split / inv / scr; classB date-shuffled controls (oddE3, oddE5); classC inv / scr.
Output: work/bulge2/select/cutflow.csv (stars passing each cut, by class, tier and mode) and
        work/bulge2/select/pass_<class>.csv (every star passing the significance cut A1/B1/C1 in any mode, with the
        flags of the later cuts and all its per-epoch measurements).
Usage: 07_select.py NPROC [inject]   ('inject' runs 08-style injections instead; see 08_inject.py which imports this)"""
import os, sys, json, glob, numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
CUTS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cuts.json")))
T1, T2 = CUTS["tiers"]["T1"], CUTS["tiers"]["T2"]
SMP = CUTS["sample"]
BRIGHT = os.environ.get("BULGE2_CHANNEL", "") == "bright"   # amendment 3 (added after unblinding): saturated-flag measurements kept, F213 reference 13.5-16.5
TILES = os.path.join(WORK, "tiles_sat" if BRIGHT else "tiles"); OUT = os.path.join(WORK, "select_bright" if BRIGHT else "select"); os.makedirs(OUT, exist_ok=True)
FE = [("F213", "E1"), ("F213", "E2"), ("F213", "E3"), ("F213", "E5"), ("F184", "E3"), ("F184", "E5"), ("F062", "E3"), ("F062", "E5"),
      ("F146", "E1"), ("F146", "E2"), ("F087", "E1"), ("F087", "E2")]
BINS = np.arange(13.0, 23.01, 0.5)


def load(tile):
    z = np.load(os.path.join(TILES, tile + ".npz"))
    if int(z["n"]) == 0 or "ref_F213" not in z.files:
        return None
    n = len(z["ra"]); d = {}
    for k in z.files:
        a = z[k]
        if a.shape == (n,):
            d[k] = a.astype(np.float32) if a.dtype == np.float16 else a
    for f, e in FE:                       # absent filter/epoch -> NaN / 0 arrays
        for p in ("r_", "s_", "ra_", "rb_", "ap_", "apa_", "apb_"):
            d.setdefault(f"{p}{f}_{e}", np.full(n, np.nan, np.float32))
        for p in ("n_", "c_", "nt_"):
            d.setdefault(f"{p}{f}_{e}", np.zeros(n, np.int8))
    for f in ("F213", "F184", "F062", "F146", "F087"):
        d.setdefault("ref_" + f, np.full(n, np.nan, np.float32))
    d["N"] = n
    return d


def esig(D, ref, base):
    """Empirical sigma of D per 0.5-mag bin of ref among stars in `base`."""
    out = np.full(len(D), np.nan); ok = base & np.isfinite(D) & np.isfinite(ref)
    if ok.sum() < 30:
        return out
    allv = D[ok]; tw = 1.4826 * np.median(np.abs(allv - np.median(allv)))
    bi = np.digitize(ref, BINS)
    out[:] = max(tw, 0.01)
    for b in np.unique(bi[ok]):
        s = ok & (bi == b)
        if s.sum() >= 50:
            v = D[s]; out[bi == b] = max(1.4826 * np.median(np.abs(v - np.median(v))), 0.01)
    return out


def sample(d):
    if BRIGHT:      # isolation counts only neighbours with a measured F213 flux (a flux-less duplicate entry excluded S00200)
        return (d["ref_F213"] >= 13.5) & (d["ref_F213"] <= 16.5) & ((d["nn_d"] >= SMP["nn_d_min_arcsec"]) | ~(d["nn_fr"] > 0.02))
    return (d["ref_F213"] >= SMP["ref_F213_min"]) & (d["ref_F213"] <= SMP["ref_F213_max"]) & (d["nn_d"] >= SMP["nn_d_min_arcsec"])


def class_A(d, mode, rng=None, sig=None):
    """Returns dict of arrays: stage masks a0..a6, D213, D184, D062, sigmas.  sig: precomputed sigmas (for injections)."""
    S = sample(d)
    if mode == "split":
        D213 = d["rb_F213_E3"] - d["ra_F213_E3"]; D184 = d["rb_F184_E3"] - d["ra_F184_E3"]; D062 = d["rb_F062_E3"] - d["ra_F062_E3"]
        Dap = d["apb_F213_E3"] - d["apa_F213_E3"]
    else:
        D213 = d["r_F213_E5"] - d["r_F213_E3"]; D184 = d["r_F184_E5"] - d["r_F184_E3"]; D062 = d["r_F062_E5"] - d["r_F062_E3"]
        Dap = d["ap_F213_E5"] - d["ap_F213_E3"]
    a0 = S & np.isfinite(D213) & np.isfinite(D184)
    if sig is None:
        s213 = esig(D213, d["ref_F213"], a0); s184 = esig(D184, d["ref_F184"], a0); s062 = esig(D062, d["ref_F062"], a0)
    else:
        s213, s184, s062 = sig
    if mode == "inv":
        D184 = -D184; D062 = -D062
    if mode == "scr":
        bi = np.digitize(d["ref_F213"], BINS); D184 = D184.copy(); D062 = D062.copy(); s184 = s184.copy(); s062 = s062.copy()
        for b in np.unique(bi[a0]):
            ii = np.nonzero(a0 & (bi == b))[0]; pp = rng.permutation(ii)
            D184[ii], s184[ii], D062[ii], s062[ii] = D184[pp], s184[pp], D062[pp], s062[pp]
    with np.errstate(all="ignore"):
        aD = np.abs(D213)
        a1 = a0 & (aD >= T2) & (aD / s213 >= 5) & (np.sign(D184) == np.sign(D213)) & (np.abs(D184) / s184 >= 4) & (np.abs(D184) >= 0.5 * np.where(aD >= T1, T1, T2))
        a2 = a1 & (np.abs(D184 - D213) <= np.maximum(3 * np.hypot(s213, s184), 0.20 * aD))
        has062 = np.isfinite(D062) & np.isfinite(s062)
        a3 = a2 & (~has062 | (np.abs(D062 - D213) <= np.maximum(3 * np.hypot(s213, s062), 0.30 * aD)))
        a4 = a3 & (np.sign(Dap) == np.sign(D213)) & (np.abs(Dap - D213) <= np.maximum(0.10, 0.35 * aD))        # amendment 1
        if mode == "split":
            a5 = a4; a6 = a4
        else:
            hd = np.abs(d["ra_F213_E3"] - d["rb_F213_E3"])
            a5 = a4 & (~np.isfinite(hd) | (hd <= 0.5 * aD))
            a6 = a5 & (d["n_F213_E3"] >= np.maximum(1, d["c_F213_E3"].astype(int) - 1))
    return dict(a0=a0, a1=a1, a2=a2, a3=a3, a4=a4, a5=a5, a6=a6, D213=D213, D184=D184, D062=D062, Dap=Dap, s213=s213, s184=s184, s062=s062, has062=has062)


def class_B(d, odd="E2", sig=None):
    S = sample(d); others = [e for e in ("E2", "E3", "E5") if e != odd]
    Da = d[f"r_F213_{odd}"] - d[f"r_F213_{others[0]}"]; Db = d[f"r_F213_{odd}"] - d[f"r_F213_{others[1]}"]      # negative = odd date brighter
    Apa = d[f"ap_F213_{odd}"] - d[f"ap_F213_{others[0]}"]; Apb = d[f"ap_F213_{odd}"] - d[f"ap_F213_{others[1]}"]
    b0 = S & np.isfinite(Da) & np.isfinite(Db) & (d["n_F213_E2"] >= 2)
    if sig is None:
        sa = esig(Da, d["ref_F213"], b0); sb = esig(Db, d["ref_F213"], b0)
    else:
        sa, sb = sig
    with np.errstate(all="ignore"):
        amin = np.minimum(np.abs(Da), np.abs(Db))
        b1 = b0 & (np.sign(Da) == np.sign(Db)) & (amin >= T2) & (np.abs(Da) / sa >= 5) & (np.abs(Db) / sb >= 5)
        b2 = b1 & (np.sign(Apa) == np.sign(Da)) & (np.abs(Apa - Da) <= np.maximum(0.10, 0.35 * np.abs(Da))) \
             & (np.sign(Apb) == np.sign(Db)) & (np.abs(Apb - Db) <= np.maximum(0.10, 0.35 * np.abs(Db)))                  # amendment 1
        hd = np.abs(d[f"ra_F213_{odd}"] - d[f"rb_F213_{odd}"])
        b3 = b2 & (~np.isfinite(hd) | (hd <= 0.5 * amin))
        b4 = b3 & (d[f"n_F213_{odd}"] >= d[f"c_F213_{odd}"].astype(int) - 1)
    return dict(b0=b0, b1=b1, b2=b2, b3=b3, b4=b4, Da=Da, Db=Db, sa=sa, sb=sb, amin=amin)


def class_C(d, mode="real", rng=None, sig=None):
    S = sample(d)
    D146 = d["r_F146_E2"] - d["r_F146_E1"]; D213 = d["r_F213_E2"] - d["r_F213_E1"]
    c0 = S & np.isfinite(D146) & np.isfinite(D213)
    if sig is None:
        s146 = esig(D146, d["ref_F146"], c0); s213 = esig(D213, d["ref_F213"], c0)
    else:
        s146, s213 = sig
    if mode == "inv":
        D213 = -D213
    if mode == "scr":
        bi = np.digitize(d["ref_F213"], BINS); D213 = D213.copy(); s213 = s213.copy()
        for b in np.unique(bi[c0]):
            ii = np.nonzero(c0 & (bi == b))[0]; pp = rng.permutation(ii); D213[ii], s213[ii] = D213[pp], s213[pp]
    with np.errstate(all="ignore"):
        c1 = c0 & (np.abs(D146) >= 0.5) & (np.abs(D146) / s146 >= 5) & (np.sign(D213) == np.sign(D146)) & (np.abs(D213) / s213 >= 3) \
             & (np.abs(D213 - D146) <= np.maximum(3 * np.hypot(s146, s213), 0.30 * np.abs(D146)))
    return dict(c0=c0, c1=c1, D146=D146, D213c=D213, s146=s146, s213c=s213)


def row_dump(d, i, tile):
    keep = ["ra", "dec", "nn_d", "nn_fr", "crowd05"] + [k for k in d if k[:2] in ("r_", "s_", "n_", "c_") or k[:3] in ("ra_", "rb_", "ap_", "ref", "q_F")]
    out = {k: d[k][i] for k in keep if k in d}
    out["tile"] = np.array([tile] * len(i)); out["idx"] = i
    return pd.DataFrame(out)


def run_tile(tile):
    d = load(tile)
    if d is None:
        return [], {}
    seed = 20261211 + abs(hash(tile)) % 100000
    ix, iy = map(int, tile.split("_")); rng = np.random.default_rng(20261211 + 1000 * ix + iy)
    flow = []; dumps = {}
    def tier(a):
        return np.where(a >= T1, "T1", "T2")
    # class A
    P = []
    for mode in ("real", "split", "inv", "scr"):
        r = class_A(d, mode, rng)
        t = tier(np.abs(r["D213"]))
        for st in ("a0", "a1", "a2", "a3", "a4", "a5", "a6"):
            for tt in ("T1", "T2"):
                flow.append(("A", mode, st, tt, int((r[st] & ((t == tt) | (st == "a0"))).sum())))
        if mode == "real":         # slim table of every star with a significant F213 change alone (for the known-variable test)
            with np.errstate(all="ignore"):
                i2 = np.nonzero(r["a0"] & (np.abs(r["D213"]) >= T2) & (np.abs(r["D213"]) / r["s213"] >= 5))[0]
            sl = pd.DataFrame(dict(tile=tile, idx=i2, ra=d["ra"][i2], dec=d["dec"][i2], ref_F213=d["ref_F213"][i2], ref_F184=d["ref_F184"][i2], ref_F062=d["ref_F062"][i2]))
            for k in ("D213", "D184", "D062", "Dap", "s213", "s184", "s062", "a1", "a2", "a3", "a4", "a5", "a6"):
                sl[k] = r[k][i2]
            dumps["sig213"] = sl
        i = np.nonzero(r["a1"])[0]
        if len(i):
            df = row_dump(d, i, tile); df["mode"] = mode; df["tier"] = t[i]
            for k in ("D213", "D184", "D062", "Dap", "s213", "s184", "s062"):
                df[k] = r[k][i]
            for st in ("a2", "a3", "a4", "a5", "a6"):
                df[st] = r[st][i]
            P.append(df)
    dumps["A"] = pd.concat(P) if P else None
    # class B
    P = []
    for odd in ("E2", "E3", "E5"):
        r = class_B(d, odd); t = tier(r["amin"])
        for st in ("b0", "b1", "b2", "b3", "b4"):
            for tt in ("T1", "T2"):
                flow.append(("B", "odd" + odd, st, tt, int((r[st] & ((t == tt) | (st == "b0"))).sum())))
        i = np.nonzero(r["b1"])[0]
        if len(i):
            df = row_dump(d, i, tile); df["mode"] = "odd" + odd; df["tier"] = t[i]
            for k in ("Da", "Db", "sa", "sb"):
                df[k] = r[k][i]
            for st in ("b2", "b3", "b4"):
                df[st] = r[st][i]
            P.append(df)
    dumps["B"] = pd.concat(P) if P else None
    # class C
    P = []
    for mode in ("real", "inv", "scr"):
        r = class_C(d, mode, rng)
        for st in ("c0", "c1"):
            flow.append(("C", mode, st, "T1", int(r[st].sum())))
        i = np.nonzero(r["c1"])[0]
        if len(i):
            df = row_dump(d, i, tile); df["mode"] = mode; df["tier"] = "T1"
            for k in ("D146", "D213c", "s146", "s213c"):
                df[k] = r[k][i]
            P.append(df)
    dumps["C"] = pd.concat(P) if P else None
    return flow, dumps


if __name__ == "__main__":
    nproc = int(sys.argv[1])
    tiles = sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(TILES, "*.npz")) if not f.endswith(".tmp.npz"))
    if len(sys.argv) > 2:
        tiles = [t for t in tiles if t in sys.argv[2:]]
    flows = []; D = {"A": [], "B": [], "C": [], "sig213": []}
    with Pool(nproc) as p:
        for flow, dumps in p.imap_unordered(run_tile, tiles, chunksize=4):
            flows += flow
            for k, v in dumps.items():
                if v is not None:
                    D[k].append(v)
    F = pd.DataFrame(flows, columns=["cls", "mode", "stage", "tier", "n"]).groupby(["cls", "mode", "stage", "tier"]).n.sum().unstack(["mode"]).fillna(0).astype(int)
    sfx = "_pilot" if len(sys.argv) > 2 else ""
    F.to_csv(os.path.join(OUT, f"cutflow{sfx}.csv"))
    pd.set_option("display.width", 200); print(len(tiles), "tiles"); print(F.to_string())
    for k, v in D.items():
        if v:
            pd.concat(v, ignore_index=True).to_csv(os.path.join(OUT, f"pass_{k}{sfx}.csv"), index=False)
