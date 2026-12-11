"""Build the TIC -> TESS 2-min sector index and compute, from catalogue values only, the quantities used
to choose targets for the exomoon (A) and Trojan (B) channels. No light curve is read here.
Inputs : work/exomoon/sectors/lc_<s>.sh (MAST bulk-download scripts, list every SPOC 2-min light curve)
         work/exomoon/cat/pscomppars_transit.csv (NASA Exoplanet Archive, tran_flag=1)
Outputs: work/exomoon/cat/tic_sectors.json ; work/exomoon/cat/predicted.csv
usage: python code/exomoon/01_targets.py   (from project root)"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"   # shared machine: one thread per process
import csv, glob, json, math, os, re, sys
import numpy as np
W = "work/exomoon"
G = 6.674e-11; MS = 1.989e30; RS = 6.957e8; ME = 5.972e24; RE = 6.371e6; AU = 1.496e11; DAY = 86400.0

def sector_index():
    out = W + "/cat/tic_sectors.json"
    if os.path.exists(out): return json.load(open(out))
    idx = {}
    pat = re.compile(r"(tess\d+-s(\d{4})-(\d{16})-(\d{4})-s_lc\.fits)")
    for f in sorted(glob.glob(W + "/sectors/lc_*.sh")):
        for line in open(f):
            m = pat.search(line)
            if m: idx.setdefault(str(int(m.group(3))), []).append([int(m.group(2)), m.group(1)])
    json.dump(idx, open(out, "w"))
    return idx

def fnum(x):
    try: return float(x)
    except Exception: return float("nan")

def noise_1h_ppm(T):
    """Rough TESS 1-hour noise versus T magnitude (photon term 200 ppm at T=10, faint-end term, 30 ppm floor).
    Used only to rank targets; actual sensitivities come from injections."""
    phot = 200.0 * 10 ** (0.2 * (T - 10.0)); faint = 60.0 * 10 ** (0.4 * (T - 10.0))
    return math.sqrt(phot ** 2 + faint ** 2 + 30.0 ** 2)

def ose_profile(tgrid_h, T14_h, xmax_h):
    """Orbital-sampling average of a box moon transit of unit depth and duration T14, for a circular coplanar
    moon whose maximum projected offset corresponds to xmax_h hours of planet motion. Ignores planet-moon overlap."""
    phi = (np.arange(400) + 0.5) / 400 * 2 * np.pi
    off = xmax_h * np.cos(phi)
    return (np.abs(tgrid_h[:, None] - off[None, :]) < T14_h / 2).mean(axis=1)

def main():
    idx = sector_index()
    rows = list(csv.DictReader(open(W + "/cat/pscomppars_transit.csv")))
    out = []
    for r in rows:
        tic = r["tic_id"].replace("TIC", "").strip()
        secs = sorted(set(s for s, _ in idx.get(tic, [])))
        if not secs: continue
        P = fnum(r["pl_orbper"]); T = fnum(r["sy_tmag"]); Rs = fnum(r["st_rad"]); Msun = fnum(r["st_mass"])
        Rp = fnum(r["pl_rade"]); Mp = fnum(r["pl_bmasse"]); e = fnum(r["pl_orbeccen"]); a = fnum(r["pl_orbsmax"])
        T14 = fnum(r["pl_trandur"]); b = fnum(r["pl_imppar"])
        if not all(map(math.isfinite, [P, T, Rs, Msun, Rp])): continue
        if not math.isfinite(e): e = 0.0
        if not math.isfinite(a): a = ((G * Msun * MS * (P * DAY) ** 2 / (4 * math.pi ** 2)) ** (1 / 3)) / AU
        if not math.isfinite(b): b = 0.3
        k = Rp * RE / (Rs * RS); aR = a * AU / (Rs * RS)
        if not math.isfinite(T14) or T14 <= 0:
            arg = math.sqrt(max((1 + k) ** 2 - b ** 2, 1e-4)) / aR
            T14 = P * 24 / math.pi * math.asin(min(1.0, arg))
        s1h = noise_1h_ppm(T)
        ntr = len(secs) * 27.4 * 0.85 / P
        # ---- Trojan: single body, no libration, same duration as the planet
        sig_fold = s1h / math.sqrt(max(T14 * ntr, 1e-6))
        rT5 = Rs * RS / RE * math.sqrt(5 * sig_fold * 1e-6)
        # ---- Moon: Hill radius, stable zone, wings of the orbital-sampling profile
        d = dict(pl_name=r["pl_name"], tic=tic, tmag=T, P=P, T14_h=T14, k=k, b=b, aR=aR, e=e, Rs=Rs, Ms=Msun, Rp_e=Rp,
                 Mp_e=Mp, mass_prov=r["pl_bmassprov"], nsec=len(secs), ntr_exp=ntr, s1h_ppm=s1h, rT5_pred=rT5,
                 disc_year=r["disc_year"], disc_facility=r["disc_facility"], t0=fnum(r["pl_tranmid"]),
                 ra=fnum(r["ra"]), dec=fnum(r["dec"]), sy_pnum=r["sy_pnum"], sy_snum=r["sy_snum"], ttv_flag=r["ttv_flag"],
                 ecc_lim=r["pl_orbeccenlim"], omega=fnum(r["pl_orblper"]), teff=fnum(r["st_teff"]), age=fnum(r["st_age"]))
        if math.isfinite(Mp) and Mp > 0:
            RH = a * AU * (1 - e) * (Mp * ME / (3 * Msun * MS)) ** (1 / 3)
            amax = 0.4895 * RH * (1 - 1.0305 * e)                      # Domingos, Winter & Yokoyama (2006), prograde
            rho_p = Mp * ME / (4 / 3 * math.pi * (Rp * RE) ** 3)
            aroche = 2.44 * Rp * RE * (rho_p / 3000.0) ** (1 / 3)       # fluid Roche limit, moon density 3 g/cc
            vorb_h = 2 * math.pi * a * AU / (P * 24)                    # m per hour (mean)
            xmax_h = amax / vorb_h
            tg = np.arange(-(xmax_h + T14), xmax_h + T14, 1 / 30.0)
            prof = ose_profile(tg, T14, max(xmax_h, 1e-3))
            wing = np.abs(tg) > T14 / 2
            snr_unit = math.sqrt(ntr * float((prof[wing] ** 2).sum()) / 30.0) / (s1h * 1e-6)   # S/N per unit moon depth, wings only
            rM5 = Rs * RS / RE * math.sqrt(5 / snr_unit) if snr_unit > 0 else float("inf")
            # timing: barycentric wobble amplitude (s) of the planet for a 1 M_earth moon at amax
            ttv1 = amax * (1.0 / Mp) / vorb_h * 3600.0
            d.update(RH_Rp=RH / (Rp * RE), amax_Rp=amax / (Rp * RE), aroche_Rp=aroche / (Rp * RE), xmax_h=xmax_h,
                     rM5_pred=rM5, ttv_1Me_s=ttv1)
        out.append(d)
    keys = ["pl_name", "tic", "tmag", "P", "T14_h", "k", "b", "aR", "e", "ecc_lim", "omega", "Rs", "Ms", "teff", "age", "Rp_e", "Mp_e",
            "mass_prov", "nsec", "ntr_exp", "s1h_ppm", "rT5_pred", "RH_Rp", "amax_Rp", "aroche_Rp", "xmax_h", "rM5_pred",
            "ttv_1Me_s", "disc_year", "disc_facility", "t0", "ra", "dec", "sy_pnum", "sy_snum", "ttv_flag"]
    with open(W + "/cat/predicted.csv", "w", newline="") as f:
        w = csv.DictWriter(f, keys); w.writeheader()
        for d in out: w.writerow({k_: d.get(k_, "") for k_ in keys})
    print(len(out), "transiting planets with at least one SPOC 2-min light curve")

if __name__ == "__main__": main()
