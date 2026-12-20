#!/usr/bin/env python3
"""Recompute the per-event ASKAP RACS late-time radio limits (members.csv) and the entry's summary numbers.

Standard library only, no network. Inputs (in this folder):
  racs_epochs_independent.csv  one row per independent RACS image measurement at each position (411 rows)
  racs_events.csv              per-event position, trigger time, localisation, redshift/distance and the deeper
                               published late-time limit where one exists
  vlass_epochs.csv             VLASS 3 GHz epochs at these positions (75 rows, 22 events): observation date, position
                               radius and the 90%-completeness flux limit
Output checked: members.csv (one row per event, 28 rows). Run from anywhere:
  python3 -I findings/code/short-grb-gw170817-late-radio-limits/verify.py          (check; exit 0 = all pass)
  python3 -I findings/code/short-grb-gw170817-late-radio-limits/verify.py --write  (rewrite members.csv)
"""
import csv
import math
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CM_PER_MPC = 3.085677581491367e24
BANDS = ("low", "mid", "high")

# Planck18 as defined in astropy: flat LCDM, H0 = 67.66, Om0 = 0.30966, Tcmb0 = 2.7255 K, Neff = 3.046,
# neutrino masses (0, 0, 0.06) eV. Radiation and neutrinos follow astropy's formulae.
H0, OM0, TCMB0, NEFF, M_NU_EV = 67.66, 0.30966, 2.7255, 3.046, 0.06
C_KM_S, G_SI, SIGMA_SB, C_SI, K_B, EV_J, MPC_M = 299792.458, 6.67430e-11, 5.670374419e-8, 299792458.0, 1.380649e-23, 1.602176634e-19, 3.0856775814913673e22


def _planck18():
    h0_si = H0 * 1e3 / MPC_M
    rho_c = 3 * h0_si ** 2 / (8 * math.pi * G_SI)
    og0 = 4 * SIGMA_SB / C_SI ** 3 * TCMB0 ** 4 / rho_c
    nu_y = M_NU_EV * EV_J / (K_B * 0.7137658555036082 * TCMB0)

    def nu_rel(z):
        y = nu_y / (1 + z)
        return 0.22710731766 * NEFF / 3 * ((1 + (0.3173 * y) ** 1.83) ** (1 / 1.83) + 2)

    ode0 = 1 - OM0 - og0 * (1 + nu_rel(0.0))

    def efunc(z):
        zp = 1 + z
        return math.sqrt(zp ** 3 * (og0 * (1 + nu_rel(z)) * zp + OM0) + ode0)

    def dl_mpc(z, n=4000):  # Simpson's rule
        hstep = z / n
        s = 1 / efunc(0) + 1 / efunc(z) + sum((4 if i % 2 else 2) / efunc(i * hstep) for i in range(1, n))
        return (1 + z) * C_KM_S / H0 * s * hstep / 3

    return dl_mpc


DL_PLANCK18 = _planck18()


def fnum(x):
    return float(x) if x not in ("", None) else None


def r(x, nd):
    return "" if x is None else f"{round(x, nd):.{nd}f}"


def sig4(x):
    return "" if x is None else f"{x:.3e}"


def lnu(f_mjy, dl, z, nu_mhz=None):
    if f_mjy is None or dl is None:
        return None
    a = 4 * math.pi * (dl * CM_PER_MPC) ** 2 * f_mjy * 1e-26
    return a * nu_mhz * 1e6 if nu_mhz else a / (1 + (z or 0.0))


# The optical and Chandra afterglow of GRB 231117A lies about 3 arcsec from the XRT position used here, outside its
# 2.0 arcsec 90% radius (GCN 35083, 35163), so the XRT-based VLASS completeness limit does not apply to the afterglow.
VLASS_POSITION_EXCLUDED = {"GRB231117A": "no limit (afterglow about 3 arcsec outside the XRT 90% circle; GCN 35083, 35163)"}


def vlass_columns(events, vrows):
    """Per event: deepest post-trigger VLASS 3 GHz 90%-completeness limit (mJy). Blank limit = unconstrained."""
    res = {}
    for E in events:
        eid, t0 = E["event_id"], float(E["t0_mjd"])
        g = [v for v in vrows if v["event_id"] == eid]
        for v in g:
            v["dt"] = float(v["obs_mjd"]) - t0
        post = [v for v in g if v["dt"] > 0]
        fin = [v for v in post if v["comp_ul90_3sig_ujy"] != ""]
        o = {"vlass_n_epochs": str(len(g)), "vlass_n_post": str(len(post)), "vlass_ul90_mJy": "", "vlass_epoch": "", "vlass_dt_d": ""}
        if not g:
            o["vlass_status"] = "no VLASS epoch (outside the VLASS footprint)"
        elif eid in VLASS_POSITION_EXCLUDED:
            o["vlass_status"] = VLASS_POSITION_EXCLUDED[eid]
        elif not post:
            o["vlass_status"] = "no post-trigger VLASS epoch"
        elif not fin:
            o["vlass_status"] = "no limit (90% completeness never reached at this position radius)"
        else:
            b = min(fin, key=lambda v: float(v["comp_ul90_3sig_ujy"]))
            o["vlass_status"] = "limit"
            o["vlass_ul90_mJy"] = f"{float(b['comp_ul90_3sig_ujy']) / 1000:.3f}"
            o["vlass_epoch"] = "VLASS" + b["vlass_epoch"]
            o["vlass_dt_d"] = r(b["dt"], 1)
        res[eid] = o
    return res


def recompute(events, epochs):
    used = [e for e in epochs if e["validity"] == "valid" and e["class"] != ""]
    for e in used:
        for k in ("obs_mjd", "peak_mJy_beam", "rms_mJy_beam", "snr", "blank_snr_max", "ul3sig_mJy_beam", "freq_MHz"):
            e[k + "_f"] = fnum(e[k])
        # conservative per-epoch 3-sigma limit: max(0, peak) + 3 x rms (mJy/beam, point source)
        e["ucons"] = max(0.0, e["peak_mJy_beam_f"]) + 3 * e["rms_mJy_beam_f"]
    # DR1 mosaic cutouts carry no SBID or date; built from RACS-low epoch-1 data, they cannot predate the earliest
    # dated RACS-low epoch among the bundled measurements.
    low_min = min(fnum(e["obs_mjd"]) for e in epochs if e["band"] == "low" and e["obs_mjd"] != "")
    ev = {e["event_id"]: e for e in events}
    rows = []
    for eid in ev:
        E = ev[eid]
        t0 = float(E["t0_mjd"])
        g = [e for e in used if e["event_id"] == eid]
        post, pre, unplaced, dr1_post = [], [], [], []
        for e in g:
            m = e["obs_mjd_f"]
            if m is not None:
                e["dt"] = m - t0
                (post if e["dt"] > 0 else pre).append(e)
            elif e["image"].startswith("RACS-DR1") and low_min - t0 > 0:
                e["dt"] = None
                e["dt_lo"] = low_min - t0
                post.append(e)
                dr1_post.append(e)
            else:
                e["dt"] = None
                unplaced.append(e)
        dated_post = [e for e in post if e["dt"] is not None]
        out = {"event_id": eid, "name": E["name"], "type": E["classification"], "is_benchmark": E["is_benchmark"],
               "ra_deg": E["ra_deg"], "dec_deg": E["dec_deg"], "t0_utc": E["t0_utc"], "loc_err90_arcsec": E["loc_err90_arcsec"],
               "n_epochs_used": str(len(g)), "n_pre": str(len(pre)), "n_post": str(len(post)),
               "n_post_undated_dr1": str(len(dr1_post)), "n_undated_unplaced": str(len(unplaced))}
        out["status"] = "post-trigger limit" if post else "no valid post-trigger epoch (pre-trigger images only)"
        out["dt_post_dated_min_d"] = r(min(e["dt"] for e in dated_post), 1) if dated_post else ""
        out["dt_post_dated_max_d"] = r(max(e["dt"] for e in dated_post), 1) if dated_post else ""
        lows = [e["dt"] for e in dated_post] + [e["dt_lo"] for e in dr1_post]
        out["dt_post_min_incl_dr1_bound_d"] = r(min(lows), 1) if lows else ""
        best = min(post, key=lambda e: e["ucons"]) if post else None  # first minimum in file order
        out["deepest_ul3cons_post_mJy_beam"] = r(best["ucons"], 3) if best else ""
        out["deepest_epoch_peak_mJy_beam"] = r(best["peak_mJy_beam_f"], 3) if best else ""
        out["deepest_epoch_rms_mJy_beam"] = r(best["rms_mJy_beam_f"], 3) if best else ""
        out["deepest_band"] = best["band"] if best else ""
        out["deepest_freq_MHz"] = best["freq_MHz"] if best else ""
        out["deepest_dt_d"] = r(best["dt"], 1) if best and best["dt"] is not None else ""
        out["deepest_image"] = best["image"] if best else ""
        early = min(dated_post, key=lambda e: e["dt"]) if dated_post else None
        out["earliest_post_dt_d"] = r(early["dt"], 1) if early else ""
        out["earliest_post_ul3cons_mJy_beam"] = r(early["ucons"], 3) if early else ""
        out["earliest_post_band"] = early["band"] if early else ""
        out["earliest_post_freq_MHz"] = early["freq_MHz"] if early else ""
        for b in BANDS:
            v = [e["ucons"] for e in post if e["band"] == b]
            out[f"ul3cons_post_{b}_mJy_beam"] = r(min(v), 3) if v else ""
        prev = [e["ucons"] for e in pre]
        out["deepest_ul3cons_pre_mJy_beam"] = r(min(prev), 3) if prev else ""
        k = max(g, key=lambda e: e["snr_f"])
        out["max_snr"] = r(k["snr_f"], 2)
        out["max_snr_phase"] = "post" if k in post else ("pre" if k in pre else "undated")
        out["max_snr_post"] = r(max(e["snr_f"] for e in post), 2) if post else ""
        out["max_snr_own_image_blank_max"] = r(k["blank_snr_max_f"], 2)
        z, dl = fnum(E["z"]), fnum(E["d_l_mpc"])
        out["z"], out["d_l_mpc"] = E["z"], (r(dl, 1) if dl is not None else "")
        bf = best["ucons"] if best else None
        out["Lnu_ul3cons_erg_s_Hz"] = sig4(lnu(bf, dl, z))
        out["nuLnu_ul3cons_erg_s"] = sig4(lnu(bf, dl, z, best["freq_MHz_f"]) if best else None)
        out["earliest_post_Lnu_ul3cons_erg_s_Hz"] = sig4(lnu(early["ucons"], dl, z) if early else None)
        out["prior_late_status"] = ("deeper published limit" if E["prior_late_3sig_equiv_uJy"] else E["prior_late_ref"])
        out["prior_late_ref"] = E["prior_late_ref"] if E["prior_late_3sig_equiv_uJy"] else ""
        out["prior_late_summary"] = (f"{E['prior_late_instrument']} {E['prior_late_freq_GHz']} GHz: {E['prior_late_value']}"
                                     if E["prior_late_3sig_equiv_uJy"] else E["prior_late_note"])
        p3 = fnum(E["prior_late_3sig_equiv_uJy"])
        out["ratio_racs_ul3cons_to_prior_3sig_equiv"] = r(bf * 1000 / p3, 1) if (p3 and bf) else ""
        out["prior_late_Lnu_3sig_equiv_erg_s_Hz"] = sig4(lnu(p3 / 1000, dl, z)) if (p3 and dl is not None) else ""
        rows.append(out)
    return rows, used, low_min


def check(cond, msg, fails):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def main():
    events = list(csv.DictReader((HERE / "racs_events.csv").open(encoding="utf-8")))
    epochs = list(csv.DictReader((HERE / "racs_epochs_independent.csv").open(encoding="utf-8")))
    vrows = list(csv.DictReader((HERE / "vlass_epochs.csv").open(encoding="utf-8")))
    fails = []
    check(len(events) == 28 and len(epochs) == 411, f"inputs: {len(events)} events, {len(epochs)} independent epochs", fails)
    valid = [e for e in epochs if e["validity"] == "valid"]
    # per-epoch arithmetic: S/N = peak / rms, 3-sigma upper limit = 3 x rms (mJy/beam, point source)
    bad = [e for e in valid if e["class"] and (abs(float(e["peak_mJy_beam"]) / float(e["rms_mJy_beam"]) - float(e["snr"])) > 1e-9
                                               or abs(3 * float(e["rms_mJy_beam"]) - float(e["ul3sig_mJy_beam"])) > 1e-12)]
    check(not bad, f"S/N = peak/rms and 3 x rms column in all {len(valid)} valid epochs (limits below use max(0, peak) + 3 x rms)", fails)
    rows, used, low_min = recompute(events, epochs)
    vl = vlass_columns(events, vrows)
    for x in rows:
        x.update(vl[x["event_id"]])
    check(len(valid) == 356 and len(used) == 354,
          f"epoch selection: {len(valid)} valid, {len(used)} used (2 valid-flagged rows without blank-sky calibration dropped)", fails)
    print(f"      earliest dated RACS-low epoch (bound for undated DR1 mosaics): MJD {low_min:.3f}")
    snr = [e["snr_f"] for e in used]
    n_post = sum(int(x["n_post"]) for x in rows)
    n_pre = sum(int(x["n_pre"]) for x in rows)
    n_unpl = sum(int(x["n_undated_unplaced"]) for x in rows)
    n_dr1 = sum(int(x["n_post_undated_dr1"]) for x in rows)
    check((n_post, n_pre, n_unpl, n_dr1) == (216, 130, 8, 4),
          f"epochs: {n_post} post-trigger (incl. {n_dr1} undated DR1 mosaics placed post), {n_pre} pre-trigger, {n_unpl} undated unplaced", fails)
    check(all(e["class"] == "NONDET" for e in used) and max(snr) < 3, f"no epoch >= 3 sigma; max S/N {max(snr):.2f}", fails)
    kmax = max(used, key=lambda e: e["snr_f"])
    check(kmax["event_id"] == "GRB181123B" and round(kmax["snr_f"], 2) == 2.93, f"max S/N at {kmax['event_id']}", fails)
    mu, sd = statistics.mean(snr), statistics.stdev(snr)
    check(round(mu, 3) == -0.013 and round(sd, 3) == 0.912, f"S/N over used epochs: mean {mu:.3f}, std {sd:.3f}", fails)
    p3 = 0.5 * math.erfc(3 / math.sqrt(2))
    print(f"      expected > 3 sigma Gaussian excursions in {len(used)} epochs: {len(used) * p3:.2f} (observed 0)")
    beyond = [x["event_id"] for x in rows if float(x["max_snr"]) > float(x["max_snr_own_image_blank_max"])]
    check(beyond == ["GRB181123B", "GRB231117A"], f"max S/N above own image's blank-sky max (still < 3 sigma): {beyond}", fails)

    withpost = [x for x in rows if x["n_post"] != "0"]
    nopost = [x["event_id"] for x in rows if x["n_post"] == "0"]
    check(len(withpost) == 25 and nopost == ["GRB250221A", "GRB250520A", "GRB250821A"], f"25 events with post-trigger epochs; none for {nopost}", fails)
    uls = sorted(float(x["deepest_ul3cons_post_mJy_beam"]) for x in withpost)
    check((uls[0], uls[-1], statistics.median(uls)) == (0.424, 1.021, 0.542),
          f"deepest post-trigger conservative 3-sigma ULs {uls[0]:.3f}-{uls[-1]:.3f} mJy/beam, median {statistics.median(uls):.3f}", fails)
    dmin = min(float(x["dt_post_dated_min_d"]) for x in withpost)
    dmax = max(float(x["dt_post_dated_max_d"]) for x in withpost)
    check((dmin, dmax) == (22.5, 2981.6), f"dated post-trigger epochs span {dmin}-{dmax} d", fails)
    dd = [float(x["deepest_dt_d"]) for x in withpost]
    check((min(dd), max(dd)) == (47.2, 2435.0), f"Delta t of the deepest limits {min(dd)}-{max(dd)} d", fails)
    single = {x["event_id"]: x["dt_post_dated_min_d"] for x in withpost if x["n_post"] == "1"}
    check(single == {"GRB241113A": "121.9", "GRB250322A": "139.4"}, f"single post-trigger epoch: {single}", fails)
    nlow = [x["event_id"] for x in withpost if x["ul3cons_post_low_mJy_beam"]]
    nhigh = [x["event_id"] for x in withpost if x["ul3cons_post_high_mJy_beam"]]
    check((len(nlow), len(nhigh), "GW170817" in nlow, "GW170817" in nhigh) == (23, 19, True, True),
          f"post-trigger limits below 1 GHz at {len(nlow)} positions ({len(nlow) - 1} GRBs), at 1655.5 MHz at {len(nhigh)} ({len(nhigh) - 1} GRBs)", fails)
    # late-time (> 100 d) frequency coverage claimed in the entry; undated DR1 mosaics count via their lower bound dt_lo
    def _late(e):
        return (e.get("dt") or 0) > 100 or (e.get("dt") is None and e.get("dt_lo", 0) > 100)
    late_low = sorted({e["event_id"] for e in used if e["band"] == "low" and _late(e)} - {"GW170817"})
    late_high = sorted({e["event_id"] for e in used if e["band"] == "high" and _late(e)} - {"GW170817"})
    check((len(late_low), len(late_high), "GRB231117A" in late_low) == (21, 15, False),
          f"GRB positions with a RACS epoch > 100 d after the trigger: below 1 GHz {len(late_low)}, at 1655.5 MHz {len(late_high)}", fails)

    # luminosities: d_L from the events table, checked against an independent Planck18 computation
    dl_dev = max(abs(DL_PLANCK18(float(e["z"])) / float(e["d_l_mpc"]) - 1) for e in events if e["distance_rule"] == "Planck18(z)")
    check(dl_dev < 1e-6, f"Planck18 d_L reproduced to {dl_dev:.1e} (relative)", fails)
    noz = [e["event_id"] for e in events if not e["z"]]
    lrows = {x["event_id"]: x for x in rows if x["Lnu_ul3cons_erg_s_Hz"]}
    check(len(noz) == 16 and len(lrows) == 11, f"{len(noz)} events without redshift; {len(lrows)} luminosity limits", fails)
    gw, a, b = lrows["GW170817"], lrows["GRB211211A"], lrows["GRB230307A"]
    check((gw["Lnu_ul3cons_erg_s_Hz"], gw["deepest_dt_d"], gw["deepest_freq_MHz"]) == ("1.214e+27", "1249.4", "1367.5"),
          f"GW170817: L_nu < {gw['Lnu_ul3cons_erg_s_Hz']} erg/s/Hz at {gw['deepest_freq_MHz']} MHz, {gw['deepest_dt_d']} d", fails)
    check((a["Lnu_ul3cons_erg_s_Hz"], a["deepest_dt_d"], b["Lnu_ul3cons_erg_s_Hz"], b["deepest_dt_d"]) == ("7.735e+28", "751.5", "1.036e+29", "885.3"),
          f"GRB 211211A < {a['Lnu_ul3cons_erg_s_Hz']} ({a['deepest_dt_d']} d); GRB 230307A < {b['Lnu_ul3cons_erg_s_Hz']} ({b['deepest_dt_d']} d)", fails)
    oth = sorted(float(x["Lnu_ul3cons_erg_s_Hz"]) for k, x in lrows.items() if k not in ("GW170817", "GRB211211A", "GRB230307A"))
    check(len(oth) == 8 and (f"{oth[0]:.3e}", f"{oth[-1]:.3e}") == ("8.981e+29", "4.918e+31"),
          f"8 other short GRBs with redshift: L_nu < {oth[0]:.3e} to {oth[-1]:.3e} erg/s/Hz", fails)

    # published late-time limits (context only)
    st = {}
    for x in withpost:
        st.setdefault(x["prior_late_status"], []).append(x["event_id"])
    deeper = st.get("deeper published limit", [])
    unres = st.get("unresolved", [])
    none = st.get("none found", [])
    check((len(deeper), sorted(unres), len(none)) == (11, ["GRB230307A"], 13),
          f"post-trigger events: {len(deeper)} with deeper published late-time limits, {len(unres)} unresolved {unres}, "
          f"{len(none)} with none found", fails)
    rat = sorted(float(x["ratio_racs_ul3cons_to_prior_3sig_equiv"]) for x in withpost if x["ratio_racs_ul3cons_to_prior_3sig_equiv"])
    check((rat[0], rat[-1]) == (9.9, 187.5), f"RACS deepest UL / published 3-sigma-equivalent limit: {rat[0]}-{rat[-1]}", fails)

    # VLASS 3 GHz: deepest post-trigger 90%-completeness limit per event (flux at which a source at the nominal position
    # is recovered at >= 3 sigma in 90% of injection trials that include the position uncertainty and flux-scale error)
    check(len(vrows) == 75 and len({v["event_id"] for v in vrows}) == 22 and max(float(v["loc_err90_arcsec"]) for v in vrows) < 10,
          f"VLASS input: {len(vrows)} epochs at {len({v['event_id'] for v in vrows})} events, all with position radius < 10 arcsec", fails)
    st2 = {}
    for x in rows:
        st2.setdefault(x["vlass_status"].split(" (")[0], []).append(x["event_id"])
    lim = [x for x in rows if x["vlass_status"] == "limit"]
    check((len(lim), len(st2.get("no limit", [])), len(st2.get("no post-trigger VLASS epoch", [])), len(st2.get("no VLASS epoch", []))) == (17, 2, 3, 6)
          and st2["no limit"] == ["GRB230217A", "GRB231117A"], f"VLASS: {len(lim)} events with a limit; no limit {st2.get('no limit')}; "
          f"no post-trigger epoch {len(st2.get('no post-trigger VLASS epoch', []))}; outside footprint {len(st2.get('no VLASS epoch', []))}", fails)
    vu = sorted(float(x["vlass_ul90_mJy"]) for x in lim)
    check((vu[0], vu[-1]) == (0.64, 207.332), f"VLASS 90%-completeness limits {vu[0]}-{vu[-1]} mJy (median {statistics.median(vu):.2f})", fails)
    tight = sorted(float(x["vlass_ul90_mJy"]) for x in lim if float(x["loc_err90_arcsec"]) <= 1.0)
    wide = sorted(float(x["vlass_ul90_mJy"]) for x in lim if float(x["loc_err90_arcsec"]) > 1.0)
    check((len(tight), tight[0], tight[-1], len(wide), wide[0], wide[-1]) == (5, 0.64, 1.264, 12, 0.99, 207.332),
          f"VLASS limits at {len(tight)} positions with 90% radius <= 1 arcsec: {tight[0]}-{tight[-1]} mJy; at {len(wide)} X-ray positions "
          f"(radius 1.4-4.7 arcsec): {wide[0]}-{wide[-1]} mJy (median {statistics.median(wide):.2f})", fails)
    check(all(not x["vlass_epoch"].startswith("VLASS1.1") for x in lim), "no deepest VLASS limit comes from a VLASS1.1 epoch (assumed -10% flux bias)", fails)

    print("viewer_data points (Delta t d, L_nu erg/s/Hz):")
    for x in sorted(lrows.values(), key=lambda x: float(x["Lnu_ul3cons_erg_s_Hz"])):
        print(f"   RACS {x['deepest_band']:4s} {x['event_id']:11s} [{x['deepest_dt_d']}, {x['Lnu_ul3cons_erg_s_Hz']}]")
    ev = {e["event_id"]: e for e in events}
    for x in rows:
        if x["prior_late_Lnu_3sig_equiv_erg_s_Hz"]:
            print(f"   published {x['event_id']:11s} [{ev[x['event_id']]['prior_late_last_epoch_d']}, {x['prior_late_Lnu_3sig_equiv_erg_s_Hz']}]")

    out = HERE / "members.csv"
    cols = list(rows[0].keys())
    if "--write" in sys.argv:
        with out.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        print("wrote members.csv")
    have = list(csv.DictReader(out.open(encoding="utf-8")))
    diff = [(a["event_id"], k) for a, b in zip(rows, have) for k in cols if a[k] != b.get(k)]
    check(len(have) == 28 and not diff, f"members.csv reproduced exactly ({len(have)} rows; {len(diff)} differing cells {diff[:5]})", fails)
    print("RESULT:", "ALL CHECKS PASS" if not fails else f"{len(fails)} FAILED")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
