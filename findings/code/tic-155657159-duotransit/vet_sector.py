
"""Run the full automatic vetting chain on one sector's search results."""
import os, sys, glob, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vetting as vt
from astroquery.mast import Catalogs

def load_sector(S, CACHE):
    fs = sorted(glob.glob(f"{CACHE}/ffi{S}/chunks/chunk_*.csv"))
    a = pd.concat([pd.read_csv(f, low_memory=False) for f in fs], ignore_index=True)
    tl = pd.read_csv(f"{CACHE}/ffi{S}/targets_s{S:04d}.csv"); tl.columns = ["tic","ra","dec"]
    a = a.merge(tl, on="tic", how="left")
    ok = a[a["error"].isna()] if "error" in a else a
    return a, ok

def tic_info(tics):
    out = []
    for i in range(0, len(tics), 500):
        out.append(Catalogs.query_criteria(catalog="Tic", ID=[str(int(t)) for t in tics[i:i+500]]).to_pandas()[
            ["ID","Tmag","Teff","logg","rad","lumclass","contratio","GAIA"]])
    d = pd.concat(out); d["ID"] = d.ID.astype(int); return d.rename(columns={"ID":"tic"})

def vet_sector(S, CACHE, pixel_for="comet_or_box"):
    a, ok = load_sector(S, CACHE)
    cand = vt.screen(ok)
    P = cand[cand.pass_screen].copy()
    folder = f"{CACHE}/vet{S}"
    with ThreadPoolExecutor(16) as ex:
        lcp = list(ex.map(lambda t: vt.fetch(t, S, "lc", folder), P.tic))
    P = P.join(pd.DataFrame([vt.lc_checks(p, r.tc, r.width) for p, r in zip(lcp, P.itertuples())], index=P.index))
    P = P.merge(tic_info(P.tic.values), on="tic", how="left", suffixes=("","_tic"))
    P["clean_lc"] = (P.dist_edge > 0.5) & ~P.dump_in & (P.cen1_sig.abs() < 5) & (P.cen2_sig.abs() < 5) & (P.bkg_sig.abs() < 5) \
                    & (P.contratio.fillna(1) <= 0.1) & (P.lumclass == "DWARF")
    deep = P[P.clean_lc].copy()
    rows = []
    for r in deep.itertuples():
        try:
            nb = vt.mimicking_neighbours(r.ra, r.dec, r.Tmag, r.depth)
            tp = vt.fetch(r.tic, S, "tp", folder)
            pc = vt.pixel_check_injected(tp, r.tc, max(r.width/2*0.6, 0.1), r.ra, r.dec, r.depth, nb)
        except Exception as e:
            pc = dict(pix_shift=np.nan, pix_flag=False, inj_shift_median=np.nan, pix_error=repr(e)[:80])
        try: gc = vt.gaia_check(r.ra, r.dec, r.GAIA)
        except Exception as e: gc = dict(ruwe=np.nan, rv_pvalue=np.nan, rv_spread=np.nan, nss=np.nan)
        try: oc = vt.onset_check(vt.fetch(r.tic, S, "lc", folder), r.tc, r.width, r.depth)
        except Exception as e: oc = dict(onset_frac=np.nan, sap_step=np.nan)
        rows.append({**pc, **gc, **oc})
    deep = deep.reset_index(drop=True).join(pd.DataFrame(rows))
    deep["verdict"] = [vt.verdict(r) for r in deep.itertuples()]
    deep["sector"] = S
    return a, cand, P, deep
