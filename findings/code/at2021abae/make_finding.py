#!/usr/bin/env python3
"""Render at2021abae.md and code/README.md from results.json, gate0.json and spherex.json.

Every displayed number is read from the JSON through tracked values: each leaf carries the exact JSON path it was read
from, and the registry records that path (no value search). A derived value (arithmetic in this file) has no path and
raises, so every number shown must be a JSON leaf. Each display becomes a numbered placeholder in a template
(page_template.txt, readme_template.txt); numbers_map.json records path, rounding and display. check_numbers.py
re-derives each display from its path and requires the substituted templates to equal the outputs byte for byte.
Usage: python -I make_finding.py [--out PATH]
"""
import argparse
import re
import json
import math
import pathlib

import yaml

HERE = pathlib.Path(__file__).resolve().parent
FID = "at2021abae"
CONSTS = {"DISCOVERED": "2026-12-17", "PER_100_DAYS": "100", "SCALE_BAR_ARCSEC": "5"}


class TF(float):
    pass


class TI(int):
    pass


class TS(str):
    pass


class TD(dict):
    pass


class TL(list):
    pass


def track(o, path):
    if isinstance(o, dict):
        d = TD({k: track(v, f"{path}.{k}") for k, v in o.items()}); d.path = path; return d
    if isinstance(o, list):
        l_ = TL([track(v, f"{path}[{i}]") for i, v in enumerate(o)]); l_.path = path; return l_
    if isinstance(o, bool) or o is None:
        return o
    if isinstance(o, int):
        x = TI(o); x.path = path; return x
    if isinstance(o, float):
        x = TF(o); x.path = path; return x
    if isinstance(o, str):
        x = TS(o); x.path = path; return x
    return o


def ph(k):
    return f"⟦{k}⟧"


def render(e, v):
    if e["kind"] == "sci":
        ex = int(math.floor(math.log10(abs(v))))
        return f"{v / 10 ** ex:.{e['decimals']}f}e{ex}"
    if e["kind"] == "num":
        x = v * e["scale"]; d = e["decimals"]
        return f"{int(round(x, d)):d}" if d < 0 else (f"{x:+.{d}f}" if e["sign"] else f"{x:.{d}f}")
    if e["kind"] == "list":
        return json.dumps(v)
    return v


class Nums:
    def __init__(self):
        self.reg = []

    def _add(self, e):
        self.reg.append(e)
        return ph(len(self.reg) - 1)

    @staticmethod
    def _p(x):
        p = getattr(x, "path", None)
        if p is None:
            raise TypeError(f"untracked value {x!r}: every displayed number must be read from a JSON path")
        return p

    def f(self, x, d=1, scale=1.0, sign=False, yaml_num=False):
        e = {"path": self._p(x), "decimals": d, "scale": scale, "sign": sign, "kind": "num", "yaml_num": yaml_num}
        e["display"] = render(e, float(x)); return self._add(e)

    def i(self, x):
        return self.f(x, 0)

    def sci(self, x, d=1):
        e = {"path": self._p(x), "decimals": d, "kind": "sci"}
        e["display"] = render(e, float(x)); return self._add(e)

    def s(self, x):
        return self._add({"path": self._p(x), "kind": "str", "display": str(x)})

    def key(self, dct, k):
        return self._add({"path": f"{self._p(dct)}.{k}#key", "kind": "str", "display": k})

    def lst(self, x):
        return self._add({"path": self._p(x), "kind": "list", "display": json.dumps(json.loads(json.dumps(x))), "yaml_num": True})

    def const(self, name):
        return self._add({"path": f"make_finding.{name}", "kind": "const", "display": CONSTS[name]})


def substitute(template, reg, doc):
    out = template
    for k in range(len(reg) - 1, -1, -1):
        e = reg[k]
        if e.get("doc") != doc:
            continue
        if e.get("yaml_num"):
            out = out.replace(f"'{ph(k)}'", e["display"])
        out = out.replace(ph(k), e["display"])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE.parent / f"{FID}.md"))
    a = ap.parse_args()
    R = track(json.loads((HERE / "results.json").read_text()), "results")
    G = track(json.loads((HERE / "gate0.json").read_text()), "gate0")
    X = track(json.loads((HERE / "spherex.json").read_text()), "spherex")
    n = Nums()
    page = build_page(n, R, G, X)
    k0 = len(n.reg)
    for e in n.reg:
        e["doc"] = "page"
    readme = build_readme(n, R, G, X)
    for e in n.reg[k0:]:
        e["doc"] = "readme"
    out_page = substitute(page, n.reg, "page"); out_readme = substitute(readme, n.reg, "readme")
    pathlib.Path(a.out).write_text(out_page, encoding="utf-8")
    (HERE / "README.md").write_text(out_readme, encoding="utf-8")
    (HERE / "page_template.txt").write_text(page, encoding="utf-8")
    (HERE / "readme_template.txt").write_text(readme, encoding="utf-8")
    (HERE / "numbers_map.json").write_text(json.dumps(n.reg, indent=0))
    body = out_page.split("\n---\n", 1)[1]
    print(f"wrote {a.out}: {len(body.split())} body words; {len(n.reg)} placeholders")


MODELS = ("bb", "mbb1", "mbb2")


def tmin(xs):
    xs = [x for x in xs if x is not None]
    return min(xs)


def tmax(xs):
    xs = [x for x in xs if x is not None]
    return max(xs)


def ranges(R):
    """Model-complete ranges, recomputed here from the per-epoch leaves (min/max keep the leaf and its JSON path)."""
    en = R["echo"]["energy"]
    late = [x for x in en["per_epoch"] if x["t_rest"] > en["late_rest_d"]]
    return {"clamped": (tmin(x[f"ratio_{t}"] for x in en["per_epoch"] for t in MODELS),
                        tmax(x[f"ratio_{t}"] for x in en["per_epoch"] for t in MODELS)),
            "fade": (tmin(x[f"ratio_{t}_fade"] for x in late for t in MODELS), tmax(x[f"ratio_{t}_fade"] for x in late for t in MODELS)),
            "fade_p16": tmin(x[f"ratio_{t}_fade_p16"] for x in late for t in MODELS),
            "E_IR_min": tmin(R["dust"]["E_IR_p16_erg"][t] for t in MODELS),
            "T_lo": tmin(R["dust"]["peak_L_visit"][t]["T"] for t in MODELS), "T_hi": tmax(R["dust"]["peak_L_visit"][t]["T"] for t in MODELS),
            "L_lo": tmin(R["dust"]["peak_L_visit"][t]["L"] for t in MODELS), "L_hi": tmax(R["dust"]["peak_L_visit"][t]["L"] for t in MODELS)}


def T_range(n, R):
    rg = ranges(R)
    return f"{n.f(rg['T_lo'], -2)}–{n.f(rg['T_hi'], -2)} K"


def beta_lab(n, R, b):
    m = next(m for m in R["echo"]["models"] if str(m["beta"]) == str(b))
    return "blackbody" if m["beta"] == 0 else f"β = {n.i(m['beta'])}"


def hot_scope(n, R):
    """For each grain excluded with the measured colour but allowed with a hot source: the epochs where the hot source suffices."""
    f, i = n.f, n.i
    pb = R["echo"]["peak_echo_by_beta"]; out = []
    for m in R["echo"]["models"]:
        b = pb[str(m["beta"])]
        if not (b["excluded"] and b["allowed_hot_any"]):
            continue
        ok = [x for x in m["epochs"] if any(x["peak_echo_ok_hot"].values())]
        if ok:
            out.append(f"{f(m['a_um'], 2)} µm β = {i(m['beta'])} grains (at " + ", ".join(f"+{f(x['t_rest'], 0)}" for x in ok) + " d)")
    return " and ".join(out)


def ztfdr_sentence(n, R):
    f = n.f
    zd = R["ztf_dr"]; mc = zd["method_check"]
    where = (f"measures the host nucleus {f(zd['source_sep_from_sn_range_arcsec'][0], 1)}–{f(zd['source_sep_from_sn_range_arcsec'][1], 1)}″ away"
             if zd["source_is_nucleus"] else "measures the supernova position")
    if not zd["method_ok"]:
        return (f"ZTF data-release photometry {where} and fails its method check (rms pull {f(mc['zg']['rms_pull'], 1)} / "
                f"{f(mc['zr']['rms_pull'], 1)} in g / r; limit {f(R['constants']['ZTFDR_MAX_RMS_PULL'], 0)}), so it does not constrain the late light.")
    return f"ZTF data-release photometry {where} and gives L_dust/L_opt ≥ {f(zd['late_ratio_min_p16'], 1)} at the WISE epochs."


def late_light_known(R):
    zd = R["ztf_dr"]
    return bool(zd["method_ok"]) and zd["late_ratio_min_p16"] is not None


def mech(n, R):
    f = n.f
    pb = R["echo"]["peak_echo_by_beta"]; rg = ranges(R); zd = R["ztf_dr"]
    exc = [beta_lab(n, R, k) for k in pb if pb[k]["excluded"]]
    alw = [beta_lab(n, R, k) for k in pb if pb[k]["allowed"]]
    t = ["An echo of the optical peak at its measured colour is " + (f"excluded for {' and '.join(exc)} grains" if exc else "allowed for all grains")
         + "."]
    t.append(f"L_dust/L_opt is {f(rg['clamped'][0], 2)}–{f(rg['clamped'][1], 2)} if L_opt stayed at its last alert value; "
             + (f"ZTF data-release light gives ≥ {f(zd['late_ratio_min_p16'], 1)}." if late_light_known(R) else
                f"it is {f(rg['fade'][0], 0)}–{f(rg['fade'][1], 0)}× (≥ {f(rg['fade_p16'], 1)}× at p16) if the optical kept fading, which needs "
                f"shock or X-ray heating, unseen UV" + (f" or an echo by {' or '.join(alw)} grains" if alw else "") + "."))
    return " ".join(t)


def hot_sentence(n, R):
    f = n.f
    pb = R["echo"]["peak_echo_by_beta"]; hot = hot_scope(n, R)
    never = [beta_lab(n, R, k) for k in pb if pb[k]["excluded_hot_all"]]
    hk = f"{f(R['echo']['missed_uv_T_K'][0], 0, 0.001)}–{f(R['echo']['missed_uv_T_K'][1], 0, 0.001)} kK"
    if hot:
        return (f"With the observed r flux held fixed, a {hk} peak would heat only {hot} to the fitted temperature"
                + (f"; it would heat {' and '.join(never)} grains enough at no epoch." if never else "."))
    if never:
        return f"With the observed r flux held fixed, a {hk} peak would heat {' and '.join(never)} grains enough at no epoch."
    return f"With the observed r flux held fixed, a {hk} peak does not change which grains are excluded."


def words(n, R, G, X):
    """Every yes/no word on the page, each from a JSON flag or a value check_numbers recomputes from its raw inputs."""
    zt, nw, host = R["ztf"], R["neowise"], R["host"]
    w1 = nw["cuts"]["session"]["w1_floored"]; zth = R["constants"]["Z_THRESH"]
    sp = R["classifiers"]["superphot_plus"]["probabilities"]
    top_sp = max(sp, key=lambda k: sp[k])
    col = zt["colour"]
    return {
        "unclassified": G["tns"]["status"] == "not found",
        "off_nuclear": bool(zt["offset"]["off_nuclear"]),
        "sf_host": host["class_N2_BPT"] == "star-forming",
        "iin_like": top_sp == "SN IIn",
        "still_present": w1["visits"][-1]["z_scat"] >= zth,
        "cooling": col["slope_mag_per_100d"] / col["slope_err_mag_per_100d"] >= zth,
        "top_band": bool(R["literature"]["compilation"]["top_band_all_variants"]),
        "comparable": bool(R["literature"]["compilation"]["epoch_matched"]["leader"]["comparable"]),
        "late_known": late_light_known(R),
    }


def build_page(n, R, G, X):
    f, i, sci, s = n.f, n.i, n.sci, n.s
    zt, host, nw, dust, cls = R["ztf"], R["host"], R["neowise"], R["dust"], R["classifiers"]
    echo, comp, xr, val, zd = R["echo"], R["literature"]["compilation"], R["xray_radio"], R["validation"], R["ztf_dr"]
    em = comp["epoch_matched"]
    w1f, w2f = nw["cuts"]["session"]["w1_floored"], nw["cuts"]["session"]["w2_floored"]
    st = nw["cuts"]["strict"]["w1_floored"]
    off, col, pk = zt["offset"], zt["colour"], dust["peak_L_visit"]
    sp, perf, ct = cls["superphot_plus"], R["constants"]["SUPERPHOT_IIN_PERF"], R["constants"]
    z = host["sdss"]["z"]; rg = ranges(R); W = words(n, R, G, X)
    kpc = f"{f(off['kpc'], 1)} ± {f(off['kpc_err'], 1)}"
    img = R["images"]; run = img["runs"]["w1_" + img["w1_primary"]]
    no_prior = (not G["any_found"]) and all(G[k]["status"] == "not found" for k in ("simbad", "arxiv", "openalex", "zenodo", "tns", "skydex_main", "skydex_prs")) \
        and G["ned_names"]["status"] == "not found"
    novelty = "No prior report found" if no_prior else "Prior-report check incomplete"
    L_ = em["leader"]; ew2 = R["early_w2"]
    Trng = T_range(n, R)
    sx = X["W2like_psf"]; wl = X["windows_um"]["W2like"]; sp_span = X["testable_span_dt_obs_d"]; pre = X["preregistered"]
    above = (f"above all {i(X['n_controls'])} controls" if sx["n_ctrl_ge_target"] == 0
             else f"with {i(sx['n_ctrl_ge_target'])} of {i(X['n_controls'])} controls as high")
    pfloor = f", the floor for {i(X['n_controls'])} controls" if sx["n_ctrl_ge_target"] == 0 else ""
    ext = "would extend" if X["status"] == "TENTATIVE" else "extends"
    bat = val["impostor_battery"]
    disc = "discriminating" if val["discriminating"] else "non-discriminating, not relied on"
    rise = dust["w1_rise_between_dt_obs"]
    cls_word = "candidate interacting supernova" + (" (IIn-like)" if W["iin_like"] else "")
    where_c = f"{kpc} kpc from the centre of a" if W["off_nuclear"] else "at the centre of a"
    galaxy = "star-forming galaxy" if W["sf_host"] else "galaxy"
    spec = "without a public spectrum or classification" if W["unclassified"] else "with a public classification"
    tb = comp["top_band_ranks"]
    plain = [v for k, v in tb.items() if not k.endswith("rank_with_excluded")]
    withx = [v for k, v in tb.items() if k.endswith("rank_with_excluded")]
    lratios = [L_[f"ratio_ours_{t}"] for t in MODELS]
    if W["top_band"]:
        lum = f"its dust is among the most luminous in a {i(comp['A_n_objects'])}-object compilation of published supernova dust measurements"
    elif W["comparable"]:
        lum = f"its dust is comparable in luminosity to that of {s(L_['object'])}"
    else:
        lum = (f"its dust reaches {f(tmin(lratios), 2)}–{f(tmax(lratios), 2)}× the peak dust luminosity of {s(L_['object'])} "
               f"(ours at +{f(em['ours_bb']['t_rest'], 0)} d rest, {s(L_['object'])} at {f(L_['epoch_d'], 0)} d)")
    undecided = ("Undecided: what heats that dust, because the late optical light is not measured." if not W["late_known"]
                 else "Undecided: what heats that dust.")
    claim = (f"AT2021abae, a ZTF transient {spec}, is a {cls_word.replace(' (IIn-like)', '')} {where_c} {galaxy}. "
             f"New here ({novelty.lower()}): its host brightened by {f(w1f['peak_frac_excess'], 0, 100)}% in the mid-infrared by "
             f"+{f(rise[1], 0)} d (obs) as nearby dust was heated to {Trng}; {lum}. {undecided}")
    sdesc = ("Candidate supernova" + (", off-centre in its galaxy," if W["off_nuclear"] else "")
             + " whose surrounding dust glowed brightly in the infrared")
    subtitle = (f"M_r {f(zt['peak_r']['M'], 1)} · W1 +{f(w1f['peak_frac_excess'], 0, 100)}% at +{f(w1f['peak_frac_excess_dt'], 0)} d (obs) · "
                f"T_dust ≈ {Trng}" + (f" · {kpc} kpc off-nucleus" if W["off_nuclear"] else "") + (" · no public spectrum" if W["unclassified"] else ""))
    lc = cls["alerce_lc_classifier_transient"]; stp = cls["alerce_stamp_classifier"]
    lc_s = sorted(lc, key=lambda x: x["rank"]); st_top = min(stp, key=lambda x: x["rank"])
    alerce = (f"ALeRCE LC: {s(lc_s[0]['class'])} {f(lc_s[0]['p'], 2)} / {s(lc_s[1]['class'])} {f(lc_s[1]['p'], 2)}; "
              f"stamp: {s(st_top['class'])} {f(st_top['p'], 2)}")
    vs = R["viewer_series"]
    mA = comp["margins"]["A_as_printed_bb"]
    margin_w = (f"margins < {f(ct['COMPARABLE_FACTOR'], 0)}×" if comp["margins_max_ratio"] < ct["COMPARABLE_FACTOR"]
                else f"margins up to {f(comp['margins_max_ratio'], 1)}×")
    fm = {
        "id": FID, "name": "AT2021abae", "short_description": sdesc, "subtitle": subtitle, "claim": claim,
        "claim_type": "new discovery", "status": "candidate", "kind": "supernova-candidate",
        "uat": ["Type II supernovae", "Circumstellar dust", "Infrared excess", "Transient sources"],
        "moving": False, "discoverer": "Andrew Montague (@montnyc)", "discovered_date": n.const("DISCOVERED"), "viewer": "data-plot",
        "coords": {"ra_deg": f(R["target"]["ra"], 5, yaml_num=True), "dec_deg": f(R["target"]["dec"], 5, yaml_num=True),
                   "epoch_mjd": f(zt["t_peak_mjd_r"], 2, yaml_num=True)},
        "identifiers": [s(x) for x in R["target"]["aliases"]],
        "host": {"name": s(R["target"]["host_sdss"]), "aliases": [s(R["target"]["host_wise"])], "z": f(z, 5, yaml_num=True),
                 "class": f"{s(host['class_N2_BPT'])} (BPT; WHAN marginal)"},
        "images": {"crosshair": False,
                   "cutouts": [{"src": f"findings/assets/{FID}/cutout.webp", "label": "Legacy Surveys DR10 grz (asinh) · transient (red), host nucleus (cyan)"},
                               {"src": f"findings/assets/{FID}/neowise_w1_diff.webp",
                                "label": f"NEOWISE W1 before / after / difference · forced photometry at the transient position S/N {f(run['snr_boot_T'], 1)}"},
                               {"src": f"findings/assets/{FID}/wise_lightcurve.webp", "label": f"NEOWISE W1/W2 change vs {i(nw['n_controls'])} control galaxies"},
                               {"src": f"findings/assets/{FID}/ztf_colour.webp", "label": "ZTF light curve, g−r colour and blackbody temperature (rest frame)"}],
                   "cutout_label": "Legacy DR10 grz cutout; NEOWISE stacks; light curves",
                   "fov_arcsec": f(R["assets"]["cutout_fov_arcsec"], 1, yaml_num=True),
                   "scale_label": f"{n.const('SCALE_BAR_ARCSEC')}\" = {f(host['kpc_per_5arcsec'], 1)} kpc"},
        "summary_rows": [
            {"label": "class", "value": cls_word.replace("supernova", "SN"),
             "dim": f"photometric only · Superphot+ p(IIn) {f(sp['probabilities']['SN IIn'], 3)} (IIn purity {f(perf['purity'], 2)}) · {alerce} · "
                    "Ia-CSM not excluded"},
            {"label": "peak", "value": f"M_r {f(zt['peak_r']['M'], 2)}", "dim": f"z {f(z, 5)} · discovered by ZTF, reported to TNS by ALeRCE"},
            {"label": "offset", "value": f"{f(off['all']['off'], 2)}\" = {kpc} kpc", "dim": f"{f(off['sigma'], 1)}σ with the g−r position difference as systematic"},
            {"label": "W1 excess", "value": f"+{f(w1f['peak_frac_excess'], 1, 100)}%",
             "dim": f"z_scat {f(w1f['peak_frac_excess_z_scat'], 1)} at +{f(w1f['peak_frac_excess_dt'], 0)} d (obs) · "
                    f"{i(nw['controls_rank']['w1_floored:S_frac']['n_ctrl_ge_target'])}/{i(nw['n_controls'])} controls as high"},
            {"label": "W2 excess", "value": f"+{f(w2f['peak_frac_excess'], 1, 100)}%",
             "dim": f"z_scat {f(w2f['peak_frac_excess_z_scat'], 1)} · best control z_scat {f(nw['controls_rank']['w2_floored:S_zscat']['ctrl_max'], 1)}"},
            {"label": "dust", "value": f"T ≈ {Trng}",
             "dim": f"β = {i(R['echo']['models'][3]['beta'])} to blackbody · L ≈ {sci(rg['L_lo'])}–{sci(rg['L_hi'])} erg/s at +{f(pk['t_rest'], 0)} d (rest)"},
            {"label": "dust L rank", "value": (f"rank ≤ {i(ct['TOP_BAND_RANK'])} in every variant" if W["top_band"]
                                               else f"rank {i(tmin(plain))}–{i(tmax(plain))} ({i(tmin(withx))}–{i(tmax(withx))} with excluded entries)"),
             "dim": f"up to {i(mA['n_ranked'])} ranked ({i(comp['A_n_objects'])} published objects plus ours), over H0, dust-model, subset (all, "
                    f"mid-IR fits) and epoch-matched variants; up to {i(mA['n_ranked_with_excluded'])} with the excluded entries added back · {margin_w}"},
            {"label": "E_IR", "value": f"≥ {sci(rg['E_IR_min'])} erg", "dim": f"minimum over three dust models at p16, +{f(dust['E_IR_span_rest_d'][0], 0)} to +{f(dust['E_IR_span_rest_d'][1], 0)} d (rest)"},
            {"label": "SPHEREx (tentative)", "value": f"{f(wl[0], 1)}–{f(wl[1], 1)} µm +{f(sx['excess_frac'], 0, 100)} ± {f(sx['excess_err_robust'], 0, 100)}%",
             "dim": f"+{f(sp_span[0], 0)} to +{f(sp_span[1], 0)} d (obs) · {f(sx['z_robust'], 1)}σ vs controls · empirical p ≈ {f(X['empirical_p'], 2)}{pfloor} · "
                    f"pre-registered aperture {f(pre['W2like']['z_robust'], 1)}σ · secondary (ePSF) method"},
            {"label": "prior reports", "value": novelty, "dim": "see the list of sources not checked below"},
        ],
        "viewer_data": {"export_pill": f"M_r {f(zt['peak_r']['M'], 1)} · W1 +{f(w1f['peak_frac_excess'], 0, 100)}% · T_dust ≈ {Trng}",
                        "plot": {"mode": "timeseries", "x_label": "observed days from ZTF r-band peak",
                                 "y_label": "flux density (µJy): ZTF difference flux; NEOWISE excess over the pre-peak baseline", "y_suffix": " µJy",
                                 "series": [{"label": lab, "color": c_, "style": "points", "points": n.lst(vs[k])}
                                            for k, lab, c_ in (("ztf_g", "ZTF g", "#16a34a"), ("ztf_r", "ZTF r", "#dc2626"),
                                                               ("w1_excess", "NEOWISE W1 excess", "#7c3aed"), ("w2_excess", "NEOWISE W2 excess", "#0ea5e9"))]}},
        "reproduce": {
            "command": ("uv run --no-project --with requests --with pandas --with numpy --with scipy --with astropy --with matplotlib "
                        f"--with pillow python -I findings/code/{FID}/reproduce.py --images --validate --assets findings/assets/{FID}"),
            "files": [{"path": f"findings/code/{FID}/{fn}", "label": lab} for fn, lab in (
                ("README.md", "Detailed tables behind this page, and the follow-on commands"),
                ("reproduce.py", "Live end-to-end analysis, echo tests, ZTF data-release late light, validation, figures"),
                ("results.json", "Every number in this page (with gate0.json and spherex.json)"),
                ("spherex.py", "TENTATIVE SPHEREx late-time check (reproducible from its own cache)"), ("spherex.json", "SPHEREx results"),
                ("gate0.py", "Prior-report queries with positive controls"), ("gate0.json", "Prior-report results"),
                ("make_finding.py", "Renders this page; every number and yes/no word is read from the JSON"),
                ("page_template.txt", "This page with every number as a placeholder"), ("readme_template.txt", "README with placeholders"),
                ("numbers_map.json", "Placeholder -> JSON path, rounding, display"),
                ("check_numbers.py", "Re-runs make_finding and diffs every output; recomputes derived values and flags from raw inputs"),
                ("tamper_tests.py", "Plain and coordinated tamper tests that must all fail"),
                ("FREEZE.txt", "SHA-256 of the code and cuts, with dated amendments (post hoc)"),
                ("sn_ir_luminosity_table.csv", "Compilation of published SN dust luminosities (paper and table per row)"))],
            "data_inputs": (f"ALeRCE ZTF API; ZTF public data-release light curves (IRSA); SDSS SkyServer DR18; {s(ct['superphot'])}; IRSA TAP "
                            "(NEOWISE-R, AllWISE, SPHEREx obscore), IRSA IBE NEOWISE-R L1b frames, IRSA SPHEREx level-2 byte-range reads, IRSA "
                            "DUST; NOIRLab Data Lab; SVO filter profiles; eROSITA-DE upper limits; VizieR mirrors; Legacy Survey viewer")},
        "credit": {"observed_by": "ZTF (Palomar Oschin Schmidt telescope; discovery and TNS report via ALeRCE); NEOWISE-R and AllWISE; SPHEREx; SDSS; DESI Legacy Imaging Surveys DR10; eROSITA-DE",
                   "measured_by": "Andrew Montague (@montnyc)",
                   "found_by": "ZTF/ALeRCE (transient discovery); Andrew Montague (@montnyc) (mid-IR dust excess and classification analysis)"},
        "data": {"survey": "ZTF, NEOWISE-R, SPHEREx, SDSS, Legacy Surveys DR10",
                 "release": "ALeRCE alerts; ZTF public data release; NEOWISE-R single exposures; SPHEREx level-2; SDSS DR18; Legacy Surveys DR10",
                 "usage_rules": "Public archive data; figures are derived from public images and catalogs."},
        "known_check": {"date": s(G["date_local"]), "sources": [s_ for s_, _ in prior_lists(n, R, G)[0]], "result": f"{novelty}; see the page for sources not checked"},
        "reported_to": "not yet",
    }
    L = []
    L.append("## Plain-language summary\n")
    L.append(f"A candidate supernova exploded {f(host['D_L_Mpc'], 0)} megaparsecs away"
             + (", off to one side of a" if W["off_nuclear"] else " in a") + f" {galaxy}, and was seen fading for about "
             f"{f(echo['energy']['last_optical_rest_d'], 0)} days. Months later the same spot glowed in the infrared as dust there was heated to "
             f"about {Trng}. The long-lasting light and the dust point to an explosion running into gas the star shed earlier"
             + ("; no public spectrum confirms the type." if W["unclassified"] else ".") + "\n")
    L.append("## Introduction\n")
    L.append(f"Interacting supernovae run into gas their progenitors shed before exploding, and some heat or form dust that glows in the "
             f"mid-infrared for years, as {s(L_['object'])} did. Such dust glows are measured for few supernovae, mostly with Spitzer.\n")
    L.append("## Methods\n")
    L.append(f"ZTF found AT2021abae on {s(zt['first_det_date'])} ({i(zt['n_det'])} of {i(zt['n_det_all'])} alert detections, after removing duplicates) and ALeRCE reported it to TNS"
             + ("; it was never classified" if W["unclassified"] else "") + ". "
             f"NEOWISE visits are compared with the pre-peak median and with {i(nw['n_controls'])} control galaxies. After removing the supernova's "
             f"blackbody, the excess is fitted with blackbody, β = {i(ct['BETA_MBB'])} and β = {i(R['echo']['models'][3]['beta'])} dust.\n")
    L.append("## Results\n")
    rows = [
        ("Offset", f"{f(off['all']['off'], 2)} ± {f(off['err_total'], 2)}\" = {kpc} kpc ({f(off['sigma'], 1)}σ)"),
        ("Peak", f"M_r {f(zt['peak_r']['M'], 2)}, M_g {f(zt['peak_g']['M'], 2)}"),
        ("Colour", f"g−r {f(col['first_pair']['gr'], 2)} at the g peak ({f(col['first_pair']['T'], -2)} K), reddening {f(col['slope_mag_per_100d'], 2, sign=True)} ± "
                   f"{f(col['slope_err_mag_per_100d'], 2)} mag per {n.const('PER_100_DAYS')} d (rest)"),
        ("W1 / W2 excess", f"+{f(w1f['peak_frac_excess'], 1, 100)}% (z_scat {f(w1f['peak_frac_excess_z_scat'], 1)}) / +{f(w2f['peak_frac_excess'], 1, 100)}% "
                           f"(z_scat {f(w2f['peak_frac_excess_z_scat'], 1)}; best control {f(nw['controls_rank']['w2_floored:S_zscat']['ctrl_max'], 1)}); "
                           + ("still present" if W["still_present"] else "gone") + f" at the last NEOWISE visit (+{f(w1f['visits'][-1]['dt_days'], 0)} d, obs; "
                           f"z_scat {f(w1f['visits'][-1]['z_scat'], 1)})"),
        ("Dust at peak L", "; ".join(f"{lab} {f(pk[t]['T'], -2)} K ({f(pk[t]['T_p16_50_84'][0], -2)}–{f(pk[t]['T_p16_50_84'][2], -2)}), {sci(pk[t]['L'])} erg/s"
                                     for t, lab in (("bb", "blackbody"), ("mbb1", f"β = {i(ct['BETA_MBB'])}"), ("mbb2", f"β = {i(R['echo']['models'][3]['beta'])}")))
                           + f" at +{f(pk['t_rest'], 0)} d (rest)"),
        ("E_IR", f"≥ {sci(rg['E_IR_min'])} erg (p16 minimum over three models; blackbody {sci(dust['E_IR_bb_erg'])})"),
        (f"vs {s(L_['object'])}", f"{f(L_['ratio_ours_bb'], 2)}× (blackbody) to {f(L_['ratio_ours_mbb2'], 2)}× (β = {i(R['echo']['models'][3]['beta'])}) "
                                  f"at {f(L_['epoch_d'], 0)} d ({f(L_['T'], -1)} K), " + ("all within" if W["comparable"] else "not all within")
                                  + f" {f(ct['COMPARABLE_FACTOR'], 0)}×; ours at +{f(em['ours_bb']['t_rest'], 0)} d (rest)"),
    ]
    L.append("| Quantity | Value |\n| --- | --- |"); L += [f"| {k} | {v} |" for k, v in rows]; L.append("")
    L.append(f"**Timeline.** A {s(ew2['verdict'])} early W2 excess at +{f(ew2['dt_obs'], 0)} d (obs; z_scat {f(ew2['dust_z_scat_w2'], 2)} vs a null of "
             f"{f(ew2['null_pre_max_abs_z_scat_w2'], 2)}; {i(ew2['n_ctrl_ge_target'])} of {i(ew2['n_ctrl'])} controls as high); W1 then rose between +{f(rise[0], 0)} and +{f(rise[1], 0)} d (obs).\n")
    L.append(f"**Mechanism (undecided).** {mech(n, R)} {ztfdr_sentence(n, R)}\n")
    L.append(f"**SPHEREx (tentative).** At +{f(sp_span[0], 0)} to +{f(sp_span[1], 0)} d (obs), ePSF photometry puts the host "
             f"{f(sx['excess_frac'], 1, 100)} ± {f(sx['excess_err_robust'], 1, 100)}% above its pre-explosion W2 level at {f(wl[0], 1)}–{f(wl[1], 1)} µm, "
             f"{above} ({f(sx['z_robust'], 1)}σ; empirical p ≈ {f(X['empirical_p'], 2)}{pfloor}). ePSF was chosen after seeing the aperture scatter; the "
             f"pre-registered aperture test gives {f(pre['W2like']['excess_frac'], 0, 100, sign=True)} ± {f(pre['W2like']['excess_err_robust'], 0, 100)}% "
             f"({f(pre['W2like']['z_robust'], 1)}σ). If confirmed, it {ext} the NEOWISE excess.\n")
    L.append("## Tests that could have killed it\n")
    kp = [o for o in val["objects"] if o["result"] == "PASS"]
    t = [("Catalog artefact", f"W1 peak z_scat {f(w1f['peak_post_z_scat'], 1)}–{f(st['peak_post_z_scat'], 1)} vs leave-one-out nulls "
                              f"{f(w1f['loo_pre_max_abs_z_scat'], 2)}–{f(st['loo_pre_max_abs_z_scat'], 2)}"),
         ("Pixels", f"difference image S/N {f(run['snr_boot_T'], 1)} at the transient position"),
         ("Survey drift", f"{i(nw['controls_rank']['w1_floored:S_frac']['n_ctrl_ge_target'])} of {i(nw['n_controls'])} controls reach the W1 excess"),
         ("On the nucleus", f"light centroid moves {f(nw['centroid']['along'], 2)} ± {f(nw['centroid']['along_err'], 2)}\" toward the transient "
                            f"({f(nw['centroid']['predicted_offnuclear'], 2)}\" predicted); difference-image centroid χ² "
                            f"{f(run['chi2_vs_transient'], 1)} (transient) vs {f(run['chi2_vs_nucleus'], 1)} (nucleus)"),
         ("Validation battery", f"known positive {s(kp[0]['name'])} {s(kp[0]['result'])}; {i(bat['n_false_pass'])} of {i(bat['n_ran'])} controls "
                                f"also pass ({f(bat['false_pass_frac'], 0, 100)}%): {disc}"),
         ("Injection-recovery", s(val["injection_recovery"]))]
    L.append("| Test | Result |\n| --- | --- |"); L += [f"| {k} | {v} |" for k, v in t]; L.append("")
    sl = R["slsn_check"]
    L.append("## Alternatives considered\n")
    L.append(f"AGN flare: {s(host['class_N2_BPT'])} host, narrow lines, X-ray/radio limits"
             + (", off-nuclear" if W["off_nuclear"] else "") + " (a weak AGN is not excluded). Tidal disruption: "
             + ("off-nuclear, " if W["off_nuclear"] else "") + f"{f(col['first_pair']['T'], -2)} K at the earliest colour"
             + (", cooling" if W["cooling"] else "") + f". SLSN: ALeRCE's light-curve classifier ranks {s(lc_s[0]['class'])} first "
             f"({f(lc_s[0]['p'], 2)}), but M_g {f(sl['ours_M_g'], 2)} is {f(sl['mag_fainter_than_cutoff'], 1)} mag "
             f"{'fainter' if sl['fainter_than_cutoff'] else 'brighter'} than the M_g {f(sl['cutoff_Mg'], 1)} lower edge of SLSNe-I and "
             f"{f(sl['mag_fainter_than_ptf_mean'], 1)} mag fainter than the PTF mean ({s(sl['source_short'])}). SN Ia-CSM: not "
             f"excluded (Superphot+ has no such class; README).\n")
    L.append("## Prior reports\n")
    with_ctrl, without = prior_lists(n, R, G)
    groups = {}
    for a_, st_ in without:
        groups.setdefault(str(st_), (st_, []))[1].append(a_)
    L.append(f"{novelty} ({s(G['date_local'])}). Searched with a passing positive control: " + "; ".join(a_ for a_, _ in with_ctrl)
             + ". Not searched, or no control:\n\n"
             + "\n".join(f"- {s(st_)}: {'; '.join(v)}" for st_, v in groups.values()) + "\n")
    L.append("## Discussion and follow-up\n")
    L.append("A spectrum would settle the class. ZTF forced photometry (it needs an account) would settle the late optical light. "
             "Caveats: late alert photometry is biased bright; WISE colour corrections are not applied; cooler dust is missed.\n")
    L.append("## Reproduce\n")
    L.append(f"```bash\npython -I findings/code/{FID}/reproduce.py --images --validate --assets findings/assets/{FID}\n```\n\n"
             "Dependencies: this page's reproduce field. Follow-on commands: README.md.\n")
    fm_txt = yaml.safe_dump(fm, sort_keys=False, allow_unicode=True, width=120)
    fm_txt = re.sub(r"^(discovered_date|  date): (⟦\d+⟧)$", r"\1: '\2'", fm_txt, flags=re.M)  # quote dates as strings
    return "---\n" + fm_txt + "---\n\n" + "\n".join(L)


def prior_lists(n, R, G):
    """(searched with a passing control, not searched), each generated from gate0.json and results.json; entries are (label, raw tracked status)."""
    s = n.s
    w, wo = [], []
    simple = [("SIMBAD", G["simbad"]), ("NED names", G["ned_names"]), ("TNS", G["tns"]), ("arXiv", G["arxiv"]), ("OpenAlex", G["openalex"]),
              ("Zenodo", G["zenodo"]), ("Skydex main", G["skydex_main"]), ("Skydex open PRs", G["skydex_prs"])]
    for lab, g in simple:
        ok = g["control_ok"] if "control_ok" in g else g["control_hits"] > 0
        (w if ok and g["status"] == "not found" else wo).append((lab, g["status"]))
    for mc in G["manual_checks"]:
        (w if mc["control_ok"] and mc["status"] == "not found" else wo).append((s(mc["source"]), mc["status"]))
    viz_ok = [x for x in G["vizier"]["curated"] if x["catalog"] not in ("II/328", "J/ApJS/252/32")]  # AllWISE hit is the host; MIRONG is an IR catalog
    vw = [s(x["label"]) for x in viz_ok if x["control_ok"] is True and x["status"] == "not found"]
    if vw:
        w.append(("VizieR " + ", ".join(vw), None))
    for x in viz_ok:
        if not (x["control_ok"] is True and x["status"] == "not found"):
            wo.append((f"VizieR {s(x['label'])}", x["status"]))
    for x in G["ir_catalogs"]:
        nm_ = x["paper"] if len(x["paper"]) <= len(x["label"]) else x["label"]   # the shorter of the two JSON strings
        (w if x.get("control_ok") is True and x["status"] == "not found" else wo).append((s(nm_), x["status"]))
    wo.append(("VizieR all-catalog cone", G["vizier"]["status"]))
    wo.append(("Gaia alerts light curve", R["ztf_dr"]["gaia_alerts"]["status"]))
    for x in G["not_checked"]:
        if "status" in x:
            wo.append((s(x["source"]), x["status"]))
    for x in G["earlier_checks"]:
        if "status" in x:
            wo.append((s(x["source"]), x["status"]))
    return w, wo


def build_readme(n, R, G, X):
    f, i, sci, s = n.f, n.i, n.sci, n.s
    e, en, zd = R["echo"], R["echo"]["energy"], R["ztf_dr"]
    comp = R["literature"]["compilation"]; em = comp["epoch_matched"]
    L = ["# AT2021abae: detailed tables", "", "Generated by make_finding.py from results.json, gate0.json and spherex.json. Every number is read by JSON path.", ""]
    host, xr = R["host"], R["xray_radio"]
    L.append("## Host\n")
    L.append(f"BPT {s(host['class_N2_BPT'])}; WHAN marginal ({f(xr['whan_margin_sigma'], 1)}σ from the boundary); Balmer σ "
             f"{f(host['sigma_balmer_kms'], 0)} km/s; AllWISE W1−W2 {f(xr['allwise_host_w1w2_vega'], 2)} (Vega); {s(xr['toba2014']['source'])}: "
             f"{s(xr['toba2014']['host_type'])}; eRASS:3 L_X < {sci(xr['DR2_eRASSc3']['L_X_upper_erg_s'])} erg/s; D_L {f(host['D_L_Mpc'], 1)} Mpc "
             f"({s(host['cosmology'])}). Peak M_r with a blackbody K-correction {f(R['ztf']['peak_r']['M_bbK'], 2)}. Transient offset in g {f(R['ztf']['offset']['g']['off'], 2)}\", r {f(R['ztf']['offset']['r']['off'], 2)}\".\n")
    L.append("## Echo tests (grain T_eq vs the fit of matching emissivity)\n")
    L.append(hot_sentence(n, R) + "\n")
    L.append("| Grain | Epoch (d, rest) | T_eq peak light (K) | fitted T p16 (K) | light factor needed, measured colour | T_eq, hot source at fixed r flux (K) | late-light max delay (d) |")
    L.append("| --- | --- | --- | --- | --- | --- | --- |")
    for m in e["models"]:
        for x in m["epochs"]:
            hot = ", ".join(f"{n.key(x['T_eq_hot_flux_fixed'], k)} K source: {f(v, -1)}" for k, v in x["T_eq_hot_flux_fixed"].items())
            L.append(f"| {s(m['label'])} | {f(x['t_rest'], 0)} | {f(x['T_eq_peak_at_ct2'], -1)} | {f(x['T_fit_p16'], -1)} | "
                     f"{f(list(x['L_factor_needed'].values())[0], 2)} | {hot} | "
                     f"{f(x['late_echo_tau_max_rest_d'], 0) if x['late_echo_tau_max_rest_d'] is not None else 'none'} |")
    L.append("")
    L.append("## Energy budget at the fitted epochs\n")
    L.append(f"Ranges on the page are the minimum and maximum over the three dust models (blackbody, β = {i(R['constants']['BETA_MBB'])}, "
             f"β = {i(e['models'][3]['beta'])}; columns mbb1 and mbb2); p16 columns use the lower bootstrap percentile of the dust luminosity. Late epochs: rest age > {f(en['late_rest_d'], 0)} d.\n")
    L.append("| Epoch (d, rest) | L_dust bb / mbb1 / mbb2 (erg/s) | L_opt clamped (erg/s) | ratio clamped bb / mbb1 / mbb2 | ratio, fade continued bb / mbb1 / mbb2 | min p16, fade |")
    L.append("| --- | --- | --- | --- | --- | --- |")
    for x in en["per_epoch"]:
        L.append(f"| {f(x['t_rest'], 0)} | {sci(x['L_dust_bb'])} / {sci(x['L_dust_mbb1'])} / {sci(x['L_dust_mbb2'])} | {sci(x['L_opt'])} | "
                 f"{f(x['ratio_bb'], 2)} / {f(x['ratio_mbb1'], 2)} / {f(x['ratio_mbb2'], 2)} | {f(x['ratio_bb_fade'], 2)} / {f(x['ratio_mbb1_fade'], 2)} / "
                 f"{f(x['ratio_mbb2_fade'], 2)} | {f(tmin(x[f'ratio_{t}_fade_p16'] for t in MODELS), 2)} |")
    L.append(f"\nE_IR/E_opt: {f(en['E_IR_min_over_E_opt'], 2)}–{f(en['E_IR_bb_over_E_opt'], 2)}. E_IR at p16: "
             + ", ".join(f"{n.key(R['dust']['E_IR_p16_erg'], t)} {sci(v)} erg" for t, v in R["dust"]["E_IR_p16_erg"].items()) + ".\n")
    L.append("## ZTF data-release late light\n")
    mc, cf, fd = zd["method_check"], zd["control_floor"], zd["false_detections_pre"]
    L.append(f"The DR light curve is of the source {f(zd['source_sep_from_nucleus_range_arcsec'][0], 2)}–{f(zd['source_sep_from_nucleus_range_arcsec'][1], 2)}″ "
             f"from the host nucleus and {f(zd['source_sep_from_sn_range_arcsec'][0], 2)}–{f(zd['source_sep_from_sn_range_arcsec'][1], 2)}″ from the "
             f"supernova{', so it is the host nucleus' if zd['source_is_nucleus'] else ''}. Method check against ALeRCE in the alert era (pass needs a median "
             f"flux ratio near unity and rms pull ≤ {f(R['constants']['ZTFDR_MAX_RMS_PULL'], 0)}): "
             + "; ".join(f"{lab} ratio {f(mc[fc]['median_ratio_dr_over_alerce'], 2)}, rms pull {f(mc[fc]['rms_pull'], 2)}, "
                         f"{'pass' if mc[fc]['pass'] else 'fail'}" for fc, lab in (("zg", "g"), ("zr", "r")))
             + f". Method check {'passed' if zd['method_ok'] else 'failed, so these bins are not used on the page'}. Floor = max(target "
             f"pre-explosion robust SD, control robust SD): "
             + "; ".join(f"{lab} max({f(cf[fc]['target_pre_robust_sd_ujy'], 1)}, {f(cf[fc]['robust_sd_ujy'], 1)}) = {f(cf[fc]['floor_used_ujy'], 1)} µJy"
                         for fc, lab in (("zg", "g"), ("zr", "r")))
             + ". The same detection rule on pre-explosion bins: "
             + "; ".join(f"{lab} {i(fd[fc]['n_false_detections'])} of {i(fd[fc]['n_pre_bins'])} false detections, largest bin "
                         f"{f(fd[fc]['max_pre_bin_ujy'], 1)} µJy" for fc, lab in (("zg", "g"), ("zr", "r")))
             + f". Gaia alerts: {s(zd['gaia_alerts']['status'])}.\n")
    L.append("Detected = above three sigma (sigma including the floor) and above the largest pre-explosion bin of that band.\n")
    L.append("| Band | Bin (d, rest) | N | flux (µJy) | σ incl. floor (µJy) | above pre-explosion max | detected |")
    L.append("| --- | --- | --- | --- | --- | --- | --- |")
    for fc, lab in (("zg", "g"), ("zr", "r")):
        for b in zd["late"][fc]:
            L.append(f"| {lab} | {f(b['dt_rest'], 0)} | {i(b['n'])} | {f(b['flux_ujy'], 1)} | {f(b['sigma_tot_ujy'], 1)} | "
                     f"{'yes' if b['above_pre_max'] else 'no'} | {'yes' if b['detected'] else 'no'} |")
    L.append("")
    L.append("## Luminosity comparison (epoch-matched)\n")
    L.append("| Object | L (erg/s) | T (K) | epoch (d) | zero point | paper |\n| --- | --- | --- | --- | --- | --- |")
    for c in em["objects"][:8]:
        L.append(f"| {s(c['object'])} | {sci(c['L_erg_s'])} | {f(c['T_K'], -1) if c['T_K'] is not None else '–'} | {f(c['epoch_d'], 0)} | {s(c['zero_point'])} | {s(c['paper'])} |")
    L.append(f"\nOurs ranks {i(em['rank_bb'])} (blackbody), {i(em['rank_mbb1'])} (β = {i(R['constants']['BETA_MBB'])}), {i(em['rank_bb_planck18'])} / {i(em['rank_mbb1_planck18'])} "
             f"after Planck18 rescaling, of {i(em['n_ranked'])}; among epoch-matched values with T ≥ {f(em['T_match_min_K'], -1)} K it ranks "
             f"{i(em['hot_rank_bb'])} of {i(em['hot_n_ranked'])}. Against Fox et al. graphite fits our β = {i(R['echo']['models'][3]['beta'])} value ranks "
             f"{i(comp['fox_graphite']['rank_mbb2'])} of {i(comp['fox_graphite']['n_ranked'])} ({f(comp['fox_graphite']['ratio_to_top'], 2)}× "
             f"{s(comp['fox_graphite']['top'][0]['object'])}). Excluded higher entries: "
             + "; ".join(f"{s(x['object'])} ({s(x['flag'])})" for x in comp["excluded_higher"]) + ".\n")
    L.append(f"{s(em['leader']['object'])} rows in the compilation: "
             + "; ".join(f"{s(r_['paper'])}: {sci(r_['L_erg_s'])} erg/s at {s(r_['day'])} d ("
                         + ("derived here from the printed T and R, not printed" if r_["limit_flag"] == "derived_from_T_R" else "as printed") + ")"
                         for r_ in comp["SN2010jl_rows"]) + ".\n")
    tb = comp["top_band_ranks"]
    L.append(f"Rank variants (top band = every rank ≤ {i(R['constants']['TOP_BAND_RANK'])}: "
             f"{'yes' if comp['top_band_all_variants'] else 'no'}): " + "; ".join(f"{n.key(tb, k)} {i(v)}" for k, v in tb.items())
             + f". Largest neighbour ratio {f(comp['margins_max_ratio'], 2)}×.\n")
    L.append(f"SN Ia-CSM and mid-IR excesses: {s(R['constants']['SHARMA2023'])}.\n")
    L.append("## Validation battery\n")
    bat = R["validation"]["impostor_battery"]
    L.append(f"Frozen rule: {s(R['validation']['rule'])}. Known positives: "
             + "; ".join(f"{s(o['name'])} {s(o['result'])}" for o in R["validation"]["objects"])
             + f". Controls passing (false passes): {i(bat['n_false_pass'])} of {i(bat['n_ran'])}, z = "
             + ", ".join(f(x, 1) for x in bat["false_pass_z"]) + ".\n")
    L.append("## SPHEREx variants\n")
    L.append(f"Pre-registered set ({i(X['preregistered']['n_controls'])} controls): aperture {f(X['preregistered']['W2like']['excess_frac'], 1, 100, sign=True)} ± "
             f"{f(X['preregistered']['W2like']['excess_err_robust'], 1, 100)}%; ePSF {f(X['preregistered']['W2like_psf_primary10']['excess_frac'], 1, 100, sign=True)} ± "
             f"{f(X['preregistered']['W2like_psf_primary10']['excess_err_robust'], 1, 100)}%.\n")
    L.append(f"Excess range across statistics {f(X['W2like_excess_range'][0], 0, 100)}–{f(X['W2like_excess_range'][1], 0, 100)}%; hot-pixel rule shift "
             f"{f(X['hot_pixel_shift_pts'], 1, sign=True)} points; {f(X['sub_windows_psf']['w3p45-3p9']['window_um'][0], 2)}–{f(X['sub_windows_psf']['w3p45-3p9']['window_um'][1], 1)} µm "
             f"(PAH) {f(X['sub_windows_psf']['w3p45-3p9']['excess_frac'], 0, 100, sign=True)}%; "
             f"{f(X['sub_windows_psf']['w3p0-3p45']['window_um'][0], 1)}–{f(X['sub_windows_psf']['w3p0-3p45']['window_um'][1], 2)} µm "
             f"{f(X['sub_windows_psf']['w3p0-3p45']['excess_frac'], 0, 100, sign=True)}%; fit with the PAH bin T ≈ "
             f"{f(X['bbfit_psf']['T_1sig_range_K'][0], -1)}–{f(X['bbfit_psf']['T_1sig_range_K'][1], -1)} K; without the PAH bin T ≈ "
             f"{f(X['bbfit_psf_nopah']['T_best_K'], -1)} K ({f(X['bbfit_psf_nopah']['T_1sig_range_K'][0], -1)}–{f(X['bbfit_psf_nopah']['T_1sig_range_K'][1], -1)} K).\n")
    L.append("## Commands after reproduce.py\n")
    L.append("```bash\n"
             f"uv run --no-project --with requests --with pandas --with numpy --with scipy --with astropy python -I findings/code/{FID}/spherex.py\n"
             f"uv run --no-project --with requests --with pandas python -I findings/code/{FID}/gate0.py --final --skydex-tree <Skydex origin/main checkout>\n"
             f"uv run --no-project --with pyyaml python -I findings/code/{FID}/make_finding.py --out findings/{FID}.md\n"
             f"uv run --no-project --with pyyaml --with astropy python -I findings/code/{FID}/check_numbers.py findings/{FID}.md\n"
             f"uv run --no-project --with pyyaml --with astropy python -I findings/code/{FID}/tamper_tests.py findings/{FID}.md\n```\n")
    L.append("## Prior-report details\n")
    fa = G["vizier"]["all_catalog_failure"]
    L.append("IR-transient catalogs: " + "; ".join(f"{s(x['label'])}: {s(x['status'])}" for x in G["ir_catalogs"])
             + f". VizieR all-catalog batches not checked: {', '.join(s(b) for b in fa['batches_failed'])}. Skydex open PR diffs read: "
             f"{i(G['skydex_prs']['n_diffs_read'])} of {i(G['skydex_prs']['n_open_prs'])}.\n")
    return "\n".join(L)


if __name__ == "__main__":
    main()
