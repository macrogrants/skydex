"""Target list for the Clarke-exobelt transit search.  Fixed before any residual is examined.

Inputs (NASA Exoplanet Archive TAP, fetched 2026-12-11, see run_all.sh):
  work/exobelt/targets/pscomppars_transiting.csv, keplernames.csv
Output: work/exobelt/targets/all_ranked.csv, s3_inventory.json, targets.csv

Figure of merit = predicted 1-sigma error on the face-on belt opacity chi0 at the fiducial radius
r_f = min(6.6 R_p, 0.49 r_Hill)  (an Earth-analogue belt, or the largest prograde-stable belt if that
is smaller), for gamma = 15 deg:
  [Amendment 2026-12-11, before any light curve was downloaded: the first version ranked at
   r_f = 0.49 r_Hill.  That selects long-period planets whose half-Hill belt would be as large as the
   star (A = 1), i.e. it ranks by Hill-sphere size, not by transit signal-to-noise as the task asks.
   The first list is kept as targets_v0_rankedAtHalfHill.csv.  The search grid still runs from the
   Roche limit to the Hill radius for every target, so large-belt limits are reported anyway.]
   A      = min(4 sin(gamma) (r_f/R*)^2, 1)        full-belt absorption per unit chi0
   tau    = r_f / v_sky                            shoulder duration on each side [h]
   sigma  = sigma_1h / (0.5 A sqrt(2 tau N_tr))
A planet is eligible only if the fluid Roche limit for 1 g/cm3 satellites lies inside 0.49 r_Hill.
"""
import os, sys, json, re
import numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
import requests

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
W = os.path.join(ROOT, "work", "exobelt", "targets")
UA = "exobelt-search/0.1"
B = "https://stpubdata.s3.amazonaws.com/"
GAMMA = np.radians(15.0)
RE_KM, RSUN_KM, AU_KM = 6378.1, 695700.0, 1.495978707e8
ME_MSUN = 3.00349e-6
N_A, N_B, N_C_KEP, N_C_TESS = 10, 10, 6, 6

_s = requests.Session(); _s.headers["User-Agent"] = UA


def s3_keys(prefix):
    keys = []; tok = None
    while True:
        u = B + "?list-type=2&prefix=" + prefix + "&max-keys=1000"
        if tok: u += "&continuation-token=" + requests.utils.quote(tok, safe="")
        for a in range(5):
            try:
                x = _s.get(u, timeout=90).text; break
            except Exception:
                if a == 4: raise
        keys += [(k, int(s)) for k, s in re.findall(r"<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>", x)]
        m = re.search(r"<NextContinuationToken>([^<]+)<", x)
        if not m: break
        tok = m.group(1)
    return keys


def physical(df):
    d = df.copy()
    d["k"] = d.pl_ratror.where(d.pl_ratror.notna(), d.pl_rade * RE_KM / (d.st_rad * RSUN_KM))
    a_au = d.pl_orbsmax.where(d.pl_orbsmax.notna(), ((d.pl_orbper / 365.25) ** 2 * d.st_mass) ** (1 / 3))
    d["a_au"] = a_au
    d["aR"] = d.pl_ratdor.where(d.pl_ratdor.notna(), a_au * AU_KM / (d.st_rad * RSUN_KM))
    d["b"] = d.pl_imppar.fillna(0.3).clip(0, 0.95)
    q = d.pl_bmasse * ME_MSUN / d.st_mass
    ecc = d.pl_orbeccen.fillna(0.0)
    d["rH_km"] = a_au * AU_KM * (1 - ecc) * (q / 3.0) ** (1 / 3)
    rho_p = 5.514 * d.pl_bmasse / d.pl_rade ** 3                      # g/cm3
    d["rho_p"] = rho_p
    d["rRoche_km"] = 2.44 * d.pl_rade * RE_KM * (rho_p / 1.0) ** (1 / 3)   # fluid, 1 g/cm3 satellites
    d["rmin_km"] = np.maximum(d.rRoche_km, 1.2 * d.pl_rade * RE_KM)
    d["rH_Rp"] = d.rH_km / (d.pl_rade * RE_KM)
    d["rmin_Rp"] = d.rmin_km / (d.pl_rade * RE_KM)
    # transit duration: archive value, else circular-orbit formula
    T14c = d.pl_orbper * 24 / np.pi * np.arcsin(np.clip(np.sqrt(np.clip((1 + d.k) ** 2 - d.b ** 2, 0, None)) / d.aR, 0, 1))
    d["T14_h"] = d.pl_trandur.where(d.pl_trandur.notna() & (d.pl_trandur > 0), T14c)
    d["v_Rs_h"] = 2 * np.sqrt(np.clip((1 + d.k) ** 2 - d.b ** 2, 1e-4, None)) / d.T14_h   # R*/h
    Rs_km = d.st_rad * RSUN_KM
    r_cap = d.v_Rs_h * 24.0 * Rs_km                                   # lead time of 1 day
    d["rf_km"] = np.minimum(np.minimum(0.49 * d.rH_km, r_cap), 6.6 * d.pl_rade * RE_KM)
    d["eligible"] = (d.rmin_km < 0.49 * d.rH_km) & d.rf_km.notna() & d.T14_h.notna()
    d["A_f"] = np.minimum(4 * np.sin(GAMMA) * (d.rf_km / Rs_km) ** 2, 1.0)
    d["tau_f_h"] = d.rf_km / Rs_km / d.v_Rs_h
    d["sig1h_kep"] = np.sqrt((20 * 10 ** (0.22 * (d.sy_kepmag - 12))) ** 2 + 12 ** 2) * np.sqrt(6.0)
    d["sig1h_tess"] = np.sqrt((200 * 10 ** (0.2 * (d.sy_tmag - 10))) ** 2 * (1 + 10 ** (0.4 * (d.sy_tmag - 12.5))) + 60 ** 2)
    return d


def fom(d, sig1h, ntr):
    return sig1h * 1e-6 / (0.5 * d.A_f * np.sqrt(2 * d.tau_f_h * np.maximum(ntr, 1e-9)))


def main():
    ps = pd.read_csv(os.path.join(W, "pscomppars_transiting.csv"))
    kn = pd.read_csv(os.path.join(W, "keplernames.csv"))[["kepid", "pl_name"]].drop_duplicates("pl_name")
    ps = ps.merge(kn, on="pl_name", how="left")
    ps["tic"] = ps.tic_id.str.replace("TIC ", "", regex=False)
    ps = ps[ps.cb_flag == 0]                                          # circumbinary planets excluded
    ps = ps[ps.pl_bmasselim.fillna(0) == 0]                           # masses that are only limits excluded
    d = physical(ps)
    d = d[d.eligible].copy()
    inv_path = os.path.join(W, "s3_inventory.json")
    inv = json.load(open(inv_path)) if os.path.exists(inv_path) else {}

    # ---- Kepler: short-cadence pre-rank (assume 36 SC months), then count real SC months
    kep = d[d.kepid.notna()].copy()
    kep["kepid"] = kep.kepid.astype(int)
    kep["fom_pre"] = fom(kep, kep.sig1h_kep, 36 * 30.0 / kep.pl_orbper)
    pre_a = kep.sort_values("fom_pre").head(120)
    hz = d[(d.pl_rade <= 2.0) & (d.pl_insol >= 0.2) & (d.pl_insol <= 2.0)].copy()
    hz_kep = hz[hz.kepid.notna()].copy(); hz_kep["kepid"] = hz_kep.kepid.astype(int)
    need = sorted(set(pre_a.kepid) | set(hz_kep.kepid))

    def kep_inv(kid):
        key = f"kep{kid}"
        if key in inv: return key, inv[key]
        ks = s3_keys(f"kepler/public/lightcurves/{kid:09d}"[:-9] + f"{str(kid).zfill(9)[:4]}/{kid:09d}/")
        return key, {"slc": [k for k, s in ks if k.endswith("_slc.fits")], "llc": [k for k, s in ks if k.endswith("_llc.fits")]}
    with ThreadPoolExecutor(4) as ex:
        for key, v in ex.map(kep_inv, need): inv[key] = v
    json.dump(inv, open(inv_path, "w"))
    kep["n_slc"] = kep.kepid.map(lambda k: len(inv.get(f"kep{k}", {}).get("slc", [])))
    kep["n_llc"] = kep.kepid.map(lambda k: len(inv.get(f"kep{k}", {}).get("llc", [])))
    kep["ntr"] = kep.n_slc * 30.0 / kep.pl_orbper
    kep["fom"] = fom(kep, kep.sig1h_kep, kep.ntr)
    kep.loc[kep.ntr < 2, "fom"] = np.inf                              # need at least ~2 transits
    grp_a = kep[kep.kepid.isin(pre_a.kepid)].sort_values("fom").head(N_A).copy()
    grp_a["group"] = "a_kepler_sc"; grp_a["cadence"] = "kepler_sc"

    # ---- Kepler habitable-zone small planets, long cadence
    hz_kep["n_llc"] = hz_kep.kepid.map(lambda k: len(inv.get(f"kep{k}", {}).get("llc", [])))
    hz_kep["ntr"] = hz_kep.n_llc * 90.0 / hz_kep.pl_orbper
    hz_kep["fom"] = fom(hz_kep, hz_kep.sig1h_kep, hz_kep.ntr)
    hz_kep.loc[hz_kep.ntr < 2, "fom"] = np.inf
    grp_c1 = hz_kep.sort_values("fom").head(N_C_KEP).copy()
    grp_c1["group"] = "c_hz_small"; grp_c1["cadence"] = "kepler_lc"

    # ---- TESS: pre-rank assuming 2 sectors, list sectors for the top 80 and all HZ candidates
    tess = d[d.tic.notna() & (d.sy_tmag < 13.5)].copy()
    tess["fom_pre"] = fom(tess, tess.sig1h_tess, 2 * 27.0 / tess.pl_orbper)
    pre_b = tess.sort_values("fom_pre").head(80)
    hz_t = hz[hz.tic.notna() & (hz.sy_tmag < 13.5) & hz.kepid.isna()].copy()
    need_t = sorted(set(pre_b.tic) | set(hz_t.tic))
    pres, _ = [], None
    x = _s.get(B + "?list-type=2&prefix=tess/public/tid/&delimiter=/&max-keys=1000", timeout=90).text
    sectors = sorted(set(re.findall(r"<Prefix>tess/public/tid/(s\d{4})/</Prefix>", x)))
    sectors = [s for s in sectors if int(s[1:]) < 1000]

    def tess_inv(tic):
        key = f"tic{tic}"
        if key in inv: return key, inv[key]
        t = str(int(tic)).zfill(16); out = []
        for s in sectors:
            ks = s3_keys(f"tess/public/tid/{s}/{t[0:4]}/{t[4:8]}/{t[8:12]}/{t[12:16]}/")
            out += [k for k, sz in ks if k.endswith("_lc.fits")]
        return key, {"lc": out}
    with ThreadPoolExecutor(4) as ex:
        for i, (key, v) in enumerate(ex.map(tess_inv, need_t)):
            inv[key] = v
            if i % 10 == 0: json.dump(inv, open(inv_path, "w")); print("tess inventory", i, len(need_t), flush=True)
    json.dump(inv, open(inv_path, "w"))

    def nsec(tic):
        ks = inv.get(f"tic{tic}", {}).get("lc", [])
        return len(set(re.search(r"-(s\d{4})-", k).group(1) for k in ks))
    def nfast(tic):
        return sum(1 for k in inv.get(f"tic{tic}", {}).get("lc", []) if "fast-lc" in k)
    for t in (tess, hz_t):
        t["n_sec"] = t.tic.map(nsec); t["n_fast"] = t.tic.map(nfast)
        t["ntr"] = t.n_sec * 25.0 / t.pl_orbper
        t["fom"] = fom(t, t.sig1h_tess, t.ntr)
        t.loc[t.ntr < 2, "fom"] = np.inf
    grp_b = tess[tess.tic.isin(pre_b.tic)].sort_values("fom").head(N_B).copy()
    grp_b["group"] = "b_tess"; grp_b["cadence"] = "tess"
    grp_c2 = hz_t.sort_values("fom").head(N_C_TESS).copy()
    grp_c2["group"] = "c_hz_small"; grp_c2["cadence"] = "tess"

    allr = pd.concat([grp_a, grp_b, grp_c1, grp_c2], ignore_index=True)
    allr = allr[np.isfinite(allr.fom)]
    allr = allr.drop_duplicates("pl_name", keep="first")
    cols = ["pl_name", "hostname", "group", "cadence", "kepid", "tic", "ra", "dec", "pl_orbper", "pl_tranmid", "pl_rade", "pl_bmasse",
            "pl_bmassprov", "k", "aR", "b", "T14_h", "pl_orbeccen", "pl_insol", "st_rad", "st_mass", "st_teff", "sy_kepmag", "sy_tmag",
            "ttv_flag", "rho_p", "rH_km", "rRoche_km", "rmin_km", "rH_Rp", "rmin_Rp", "rf_km", "A_f", "tau_f_h", "n_slc", "n_llc",
            "n_sec", "n_fast", "ntr", "fom"]
    for c in cols:
        if c not in allr: allr[c] = np.nan
    allr[cols].to_csv(os.path.join(W, "targets.csv"), index=False)
    kep.sort_values("fom").head(60)[[c for c in cols if c in kep]].to_csv(os.path.join(W, "ranked_kepler_sc.csv"), index=False)
    tess.sort_values("fom").head(80)[[c for c in cols if c in tess]].to_csv(os.path.join(W, "ranked_tess.csv"), index=False)
    pd.concat([hz_kep, hz_t]).sort_values("fom")[[c for c in cols if c in hz_kep or c in hz_t]].to_csv(os.path.join(W, "ranked_hz.csv"), index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
    print(allr[["pl_name", "group", "cadence", "pl_orbper", "pl_rade", "pl_bmasse", "pl_insol", "T14_h", "rmin_Rp", "rH_Rp", "tau_f_h", "A_f", "ntr", "fom"]].to_string())
    print("eligible planets:", len(d), "of", len(ps))


if __name__ == "__main__":
    main()
