#!/usr/bin/env python3
"""Number, word and registry check for the rendered finding and its README.

make_finding.py reads every number through a tracked JSON value and records the exact path it read, with the rounding,
in numbers_map.json; it writes page_template.txt / readme_template.txt with numbered placeholders. This script:
 0. re-runs make_finding.py on the JSON (in a temporary copy) and requires the page, README, both templates and
    numbers_map.json to equal the files on disk byte for byte - so every number AND every yes/no word that make_finding
    derives from a JSON flag must match the JSON, and the registry cannot be repointed;
 1. re-derives every placeholder's display from its JSON path (results.json, gate0.json, spherex.json) - no value search;
 2. substitutes the re-derived displays into each template and requires the result to equal the output byte for byte;
 3. requires the templates to contain no number outside a placeholder (letter-prefixed tokens such as W1 excepted);
 4. recomputes derived JSON values from their inputs (E_IR from its integrand, energy ratios, ranges, peak-L visit);
 5. recomputes every flag and derived value the page words depend on from its raw inputs: NEOWISE visit excess and z_scat,
    offset sigma/kpc/off_nuclear, D_L and kpc/arcsec (astropy Planck18), SPHEREx z and empirical p, the ZTF DR method check
    and detections, the validation battery, the SLSN check, the literature ranks / leader ratios / top-band flag, and every
    gate0 status and control_ok.
Exits 1 on any failure.  Usage: python -I check_numbers.py <finding.md> [code_dir] [json_dir]
"""
import json
import math
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

md_path = pathlib.Path(sys.argv[1])
CD = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else pathlib.Path(__file__).resolve().parent
JD = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else CD
reg = json.loads((CD / "numbers_map.json").read_text())
J = {k: json.loads((JD / f"{k}.json").read_text()) for k in ("results", "gate0", "spherex")}
CONSTS = {"make_finding.DISCOVERED": "2026-12-17", "make_finding.PER_100_DAYS": "100", "make_finding.SCALE_BAR_ARCSEC": "5"}
PH = lambda k: f"⟦{k}⟧"
DOCS = {"page": (CD / "page_template.txt", md_path), "readme": (CD / "readme_template.txt", CD / "README.md")}


def resolve(path):
    if path.endswith("#key"):
        parent, key = path[:-4].rsplit(".", 1)
        if key not in resolve(parent):
            raise KeyError(key)
        return key
    root, rest = path.split(".", 1)
    o = J[root]
    for part in re.findall(r"[^.\[\]]+|\[\d+\]", rest):
        o = o[int(part[1:-1])] if part.startswith("[") else o[part]
    return o


def render(e, v):
    if e["kind"] == "sci":
        ex = int(math.floor(math.log10(abs(v))))
        return f"{v / 10 ** ex:.{e['decimals']}f}e{ex}"
    if e["kind"] == "num":
        x = float(v) * e["scale"]; d = e["decimals"]
        return f"{int(round(x, d)):d}" if d < 0 else (f"{x:+.{d}f}" if e["sign"] else f"{x:.{d}f}")
    if e["kind"] == "list":
        return json.dumps(v)
    return str(v)


bad, disp = [], []
for k, e in enumerate(reg):
    try:
        want = CONSTS[e["path"]] if e["kind"] == "const" else render(e, resolve(e["path"]))
    except (KeyError, IndexError, TypeError, ValueError) as ex:
        bad.append(f"#{k}: path {e['path']} not resolvable ({ex})"); want = None
    if want is not None and want != e["display"]:
        bad.append(f"#{k}: recorded {e['display']!r} != re-derived {want!r} ({e['path']})")
    disp.append(want if want is not None else e["display"])
# 0. re-run make_finding on the JSON and diff every output byte for byte
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td)
    shutil.copy(CD / "make_finding.py", td / "make_finding.py")
    for k in ("results", "gate0", "spherex"):
        shutil.copy(JD / f"{k}.json", td / f"{k}.json")
    r = subprocess.run([sys.executable, "-I", str(td / "make_finding.py"), "--out", str(td / "page.md")], capture_output=True, text=True, cwd=td)
    if r.returncode != 0:
        bad.append(f"make_finding re-run failed: {r.stderr.strip().splitlines()[-1] if r.stderr.strip() else r.returncode}")
    else:
        for new_, old_ in (("page.md", md_path), ("README.md", CD / "README.md"), ("page_template.txt", CD / "page_template.txt"),
                           ("readme_template.txt", CD / "readme_template.txt"), ("numbers_map.json", CD / "numbers_map.json")):
            a_, b_ = (td / new_).read_bytes(), old_.read_bytes()
            if a_ != b_:
                la, lb = a_.decode("utf-8").splitlines(), b_.decode("utf-8").splitlines()
                ln = next((i for i, (x, y) in enumerate(zip(la, lb), 1) if x != y), min(len(la), len(lb)) + 1)
                x = la[ln - 1][:150] if ln <= len(la) else "<end>"; y = lb[ln - 1][:150] if ln <= len(lb) else "<end>"
                bad.append(f"re-run of make_finding differs from {old_.name} at line {ln}:\n    re-run: {x}\n    on disk: {y}")


# 4. derived values recomputed from their inputs
def trapz(y, x):
    return sum((x[k + 1] - x[k]) * (y[k + 1] + y[k]) / 2 for k in range(len(x) - 1))


def close(a, b, what, rtol=1e-9):
    if a is None or b is None or abs(a - b) > rtol * max(abs(a), abs(b)):
        bad.append(f"derived {what}: stored {b!r} != recomputed {a!r}")


try:
    Rr = J["results"]; d = Rr["dust"]; DAY_S = 86400.0
    good = [v for v in d["per_visit"] if v["bb"]["T"] is not None and v["z_scat_w1"] >= 3 and v["z_scat_w2"] >= 3]
    tt = [v["t_rest"] * DAY_S for v in good]
    close(trapz([v["bb"]["L"] for v in good], tt), d["E_IR_bb_erg"], "dust.E_IR_bb_erg")
    for t in ("bb", "mbb1", "mbb2"):
        close(trapz([v[t]["L_p16_50_84"][0] for v in good], tt), d["E_IR_p16_erg"][t], f"dust.E_IR_p16_erg.{t}")
    close(min(d["E_IR_p16_erg"].values()), d["E_IR_min_erg"], "dust.E_IR_min_erg")
    pk = max(good, key=lambda v: v["bb"]["L"])
    if pk != d["peak_L_visit"]:
        bad.append("derived dust.peak_L_visit is not the fitted visit of largest blackbody L")
    en = Rr["echo"]["energy"]
    for x in en["per_epoch"]:
        for t in ("bb", "mbb1", "mbb2"):
            close(x[f"L_dust_{t}"] / x["L_opt"], x[f"ratio_{t}"], f"ratio_{t} at {x['t_rest']:.0f} d")
            close(x[f"L_dust_{t}"] / x["L_opt_fade"], x[f"ratio_{t}_fade"], f"ratio_{t}_fade at {x['t_rest']:.0f} d")
    late = [x for x in en["per_epoch"] if x["t_rest"] > en["late_rest_d"]]
    fr = [x[f"ratio_{t}_fade"] for x in late for t in ("bb", "mbb1", "mbb2")]
    close(min(fr), en["late_fade_ratio_range"][0], "late_fade_ratio_range[0]"); close(max(fr), en["late_fade_ratio_range"][1], "late_fade_ratio_range[1]")
    close(min(x[f"ratio_{t}_fade_p16"] for x in late for t in ("bb", "mbb1", "mbb2")), en["late_fade_ratio_min_p16"], "late_fade_ratio_min_p16")
except (KeyError, IndexError, TypeError, ValueError, ZeroDivisionError) as ex:
    bad.append(f"derived-value recomputation failed: {ex!r}")

# 5. flags and derived values recomputed from their raw inputs (results.json, spherex.json, gate0.json)
def same(a, b, what):
    if a != b:
        bad.append(f"recomputed {what}: stored {b!r} != recomputed {a!r}")


def summarize(items):
    st = [x["status"] for x in items]
    if any(x == "could not check" for x in st):
        return "could not check (partial)" if any(x != "could not check" for x in st) else "could not check"
    return "found" if any(x == "found" for x in st) else "not found"


try:
    Rr, X, G = J["results"], J["spherex"], J["gate0"]; C = Rr["constants"]
    # NEOWISE visits: excess, fractional excess and z_scat from the visit flux and the pre-peak baseline
    for cut, cc in Rr["neowise"]["cuts"].items():
        for band, b in cc.items():
            if not isinstance(b, dict) or "visits" not in b:
                continue
            for k, v in enumerate(b["visits"]):
                w = f"neowise.cuts.{cut}.{band}.visits[{k}]"
                close(v["flux_ujy"] - b["baseline_ujy"], v["excess_ujy"], w + ".excess_ujy", 1e-9)
                close(v["excess_ujy"] / b["sigma_pre_scatter_ujy"], v["z_scat"], w + ".z_scat", 1e-9)
                close(v["excess_ujy"] / b["baseline_ujy"], v["frac_excess"], w + ".frac_excess", 1e-9)
    # offset and distance
    o, h = Rr["ztf"]["offset"], Rr["host"]
    close(o["all"]["off"] / o["err_total"], o["sigma"], "ztf.offset.sigma")
    close(o["all"]["off"] * h["kpc_per_arcsec"], o["kpc"], "ztf.offset.kpc")
    close(o["err_total"] * h["kpc_per_arcsec"], o["kpc_err"], "ztf.offset.kpc_err")
    same(o["sigma"] >= C["OFFSET_SIGMA_MIN"], o["off_nuclear"], "ztf.offset.off_nuclear")
    from astropy.cosmology import Planck18
    zz = h["sdss"]["z"]
    close(float(Planck18.luminosity_distance(zz).value), h["D_L_Mpc"], "host.D_L_Mpc", 1e-6)
    close(1 / float(Planck18.arcsec_per_kpc_proper(zz).value), h["kpc_per_arcsec"], "host.kpc_per_arcsec", 1e-6)
    close(5 * h["kpc_per_arcsec"], h["kpc_per_5arcsec"], "host.kpc_per_5arcsec")
    # SPHEREx
    for k, x in [("W2like_psf", X["W2like_psf"])] + [(f"preregistered.{k}", v) for k, v in X["preregistered"].items() if isinstance(v, dict) and "z_robust" in v]:
        close(x["excess_frac"] / x["excess_err_robust"], x["z_robust"], f"spherex.{k}.z_robust")
    close((X["W2like_psf"]["n_ctrl_ge_target"] + 1) / (X["n_controls"] + 1), X["empirical_p"], "spherex.empirical_p")
    # ZTF DR method check
    zd = Rr["ztf_dr"]
    for fc, m in zd["method_check"].items():
        ro = m["median_ratio_dr_over_alerce"]
        same(m["n_bins"] > 0 and C["ZTFDR_CHECK_RATIO"][0] <= ro <= C["ZTFDR_CHECK_RATIO"][1], m["ratio_ok"], f"ztf_dr.method_check.{fc}.ratio_ok")
        same(m["rms_pull"] is not None and m["rms_pull"] <= C["ZTFDR_MAX_RMS_PULL"], m["pull_ok"], f"ztf_dr.method_check.{fc}.pull_ok")
        same(m["ratio_ok"] and m["pull_ok"], m["pass"], f"ztf_dr.method_check.{fc}.pass")
    same(all(m["pass"] for m in zd["method_check"].values() if m["n_bins"]), zd["method_ok"], "ztf_dr.method_ok")
    same(max(zd["source_sep_from_nucleus_range_arcsec"]) < min(zd["source_sep_from_sn_range_arcsec"]), zd["source_is_nucleus"], "ztf_dr.source_is_nucleus")
    for fc, bins in zd["late"].items():
        pmax = zd["false_detections_pre"][fc]["max_pre_bin_ujy"]
        for k, b in enumerate(bins):
            same(b["flux_ujy"] > 3 * b["sigma_tot_ujy"] and (pmax is None or b["flux_ujy"] > pmax), b["detected"], f"ztf_dr.late.{fc}[{k}].detected")
    # validation battery
    bat = Rr["validation"]["impostor_battery"]
    ran = [b for b in bat["controls"] if b["result"] in ("PASS", "FAIL")]
    same(len(ran), bat["n_ran"], "validation.impostor_battery.n_ran")
    same(sum(b["result"] == "PASS" for b in ran), bat["n_false_pass"], "validation.impostor_battery.n_false_pass")
    close(bat["n_false_pass"] / bat["n_ran"], bat["false_pass_frac"], "validation.impostor_battery.false_pass_frac")
    same(bat["false_pass_frac"] == 0, Rr["validation"]["discriminating"], "validation.discriminating")
    # SLSN check
    sl = Rr["slsn_check"]
    close(Rr["ztf"]["peak_g"]["M"], sl["ours_M_g"], "slsn_check.ours_M_g")
    same(sl["ours_M_g"] > sl["cutoff_Mg"], sl["fainter_than_cutoff"], "slsn_check.fainter_than_cutoff")
    close(sl["ours_M_g"] - sl["cutoff_Mg"], sl["mag_fainter_than_cutoff"], "slsn_check.mag_fainter_than_cutoff")
    close(sl["ours_M_g"] - sl["ptf_mean_Mg"], sl["mag_fainter_than_ptf_mean"], "slsn_check.mag_fainter_than_ptf_mean")
    # literature ranks, leader ratios, top band
    comp = Rr["literature"]["compilation"]; em = comp["epoch_matched"]; ld = em["leader"]
    for t in ("bb", "mbb1", "mbb2"):
        close(em[f"ours_{t}"]["L"] / ld["L"], ld[f"ratio_ours_{t}"], f"epoch_matched.leader.ratio_ours_{t}")
    same(all(1 / C["COMPARABLE_FACTOR"] <= ld[f"ratio_ours_{t}"] <= C["COMPARABLE_FACTOR"] for t in ("bb", "mbb1", "mbb2")), ld["comparable"],
         "epoch_matched.leader.comparable")
    tb = comp["top_band_ranks"]
    for k, v in tb.items():
        src = {"epoch_matched/rank_max": em["rank_max"], "fox_graphite/rank_mbb2": comp["fox_graphite"]["rank_mbb2"]}.get(k)
        if src is None:
            _, mk, field = k.split("/")
            src = comp["margins"][mk][field]
        same(src, v, f"literature.compilation.top_band_ranks.{k}")
    same(set(tb), {f"margins/{k}/{fl}" for k in comp["margins"] for fl in ("rank", "rank_with_excluded")}
         | {"epoch_matched/rank_max", "fox_graphite/rank_mbb2"}, "literature.compilation.top_band_ranks keys")
    same(all(v <= C["TOP_BAND_RANK"] for v in tb.values()), comp["top_band_all_variants"], "literature.compilation.top_band_all_variants")
    pkL = Rr["dust"]["peak_L_visit"]
    for k, v in comp["margins"].items():
        Lx = pkL[k.rsplit("_", 1)[1]]["L"]
        same(v["rank"] + sum(e["L_erg_s"] > Lx for e in comp["excluded_all"]), v["rank_with_excluded"], f"margins.{k}.rank_with_excluded")
        same(v["n_ranked"] + len(comp["excluded_all"]), v["n_ranked_with_excluded"], f"margins.{k}.n_ranked_with_excluded")
    same(min(em[k] for k in ("rank_bb", "rank_mbb1", "rank_bb_planck18", "rank_mbb1_planck18")), em["rank_min"], "epoch_matched.rank_min")
    same(max(em[k] for k in ("rank_bb", "rank_mbb1", "rank_bb_planck18", "rank_mbb1_planck18")), em["rank_max"], "epoch_matched.rank_max")
    mr = [x for v in comp["margins"].values() for x in ([v["next_above"]["ratio_it_to_us"]] if v["next_above"] else [])
          + ([v["next_below"]["ratio_us_to_it"]] if v["next_below"] else [])]
    close(max(mr), comp["margins_max_ratio"], "literature.compilation.margins_max_ratio")
    # gate0: every status and control_ok from its raw fields
    st, ct = G["simbad"]["target"], G["simbad"]["control"]
    cok = ct["names"]["status"] == "found" and ct["cone"]["status"] == "found"
    same(("found" if st["names"]["rows"] else "not found"), st["names"]["status"], "gate0.simbad.target.names.status")
    same(cok, G["simbad"]["control_ok"], "gate0.simbad.control_ok")
    tt = st["names"]["status"] == "found" or sum(r_["flag"] for r_ in st["cone"].get("refs", [])) > 0 or \
        any(x["otype"] not in ("G", "GiC", "GiG", "GiP") for x in st["cone"].get("objects", []))
    same("could not check" if (not cok or "could not check" in (st["names"]["status"], st["cone"]["status"])) else ("found" if tt else "not found"),
         G["simbad"]["status"], "gate0.simbad.status")
    for src in ("arxiv", "openalex", "zenodo"):
        for side in ("target", "control"):
            for k, q in enumerate(G[src][side]):
                if q["status"] != "could not check":
                    hit = q["n_astronomy_relevant"] > 0 if src == "openalex" else q["n"] >= 1
                    same("found" if hit else "not found", q["status"], f"gate0.{src}.{side}[{k}].status")
        cok = all(x["status"] == "found" for x in G[src]["control"])
        same(cok, G[src]["control_ok"], f"gate0.{src}.control_ok")
        same(summarize(G[src]["target"]) if cok else "could not check (control failed)", G[src]["status"], f"gate0.{src}.status")
    nn = G["ned_names"]
    for side in ("target", "control"):
        for k, x in enumerate(nn[side]):
            if "result_code" in x:
                same(x["result_code"] == 3, x["resolved"], f"gate0.ned_names.{side}[{k}].resolved")
    cok = any(x.get("resolved") for x in nn["control"])
    same(cok, nn["control_ok"], "gate0.ned_names.control_ok")
    same(("could not check" if any("status" in x for x in nn["target"]) else ("found" if any(x.get("resolved") for x in nn["target"]) else "not found"))
         if cok else "could not check (control failed)", nn["status"], "gate0.ned_names.status")
    same(nn["status"], G["ned"]["status"], "gate0.ned.status")
    tn = G["tns"]
    cok = not tn["control"]["classification_reports_no_data"]
    same(cok, tn["control_ok"], "gate0.tns.control_ok")
    same(("not found" if tn["target"]["classification_reports_no_data"] and tn["target"]["spectra_no_data"] else "found") if cok
         else "could not check (control failed)", tn["status"], "gate0.tns.status")
    sm = G["skydex_main"]
    same(len(sm["control_hits"]) > 0, sm["control_ok"], "gate0.skydex_main.control_ok")
    same(("found" if sm["hits"] else "not found") if sm["control_ok"] else "could not check (control failed)", sm["status"], "gate0.skydex_main.status")
    sp_ = G["skydex_prs"]
    same(len(sp_["control"]["found_in_prs"]) > 0, sp_["control"]["found"], "gate0.skydex_prs.control.found")
    same(sp_["control"]["found"], sp_["control_ok"], "gate0.skydex_prs.control_ok")
    same(("found" if sp_["hits"] else ("not found" if not sp_["failed"] else "could not check (partial)")) if sp_["control_ok"]
         else "could not check (control failed)", sp_["status"], "gate0.skydex_prs.status")
    same(sp_["n_open_prs"], sp_["n_diffs_read"] + len(sp_["failed"]), "gate0.skydex_prs.n_open_prs")
    for k, x in enumerate(G["ir_catalogs"]):
        if x.get("catalog") and "n_rows" in x.get("target", {}):
            same(x["control"]["n_rows"] > 0, x["control_ok"], f"gate0.ir_catalogs[{k}].control_ok")
            same(("found" if x["target"]["n_rows"] > 0 else "not found") if x["control_ok"] else "could not check (control failed)", x["status"],
                 f"gate0.ir_catalogs[{k}].status")
    srcs = ("simbad", "arxiv", "openalex", "zenodo", "vizier", "ned", "skydex_main", "skydex_prs", "tns")
    same({k: G[k]["status"] == "not found" for k in srcs}, G["closed"], "gate0.closed")
    same(any(G[k]["status"] == "found" for k in srcs) or G["ir_catalogs_status"] == "found", G["any_found"], "gate0.any_found")
except (KeyError, IndexError, TypeError, ValueError, ZeroDivisionError) as ex:
    bad.append(f"flag/derived recomputation failed: {ex!r}")

TOK = re.compile(r"(?<![A-Za-z0-9_.:\-/⟦])[-+]?\d+(?:\.\d+)?(?![A-Za-z]*[0-9])")
n_free = 0
for doc, (tp, op) in DOCS.items():
    template = tp.read_text(encoding="utf-8")
    page = template
    for k in range(len(reg) - 1, -1, -1):
        if reg[k].get("doc") != doc:
            continue
        if reg[k].get("yaml_num"):
            page = page.replace(f"'{PH(k)}'", disp[k])
        page = page.replace(PH(k), disp[k])
    actual = op.read_text(encoding="utf-8")
    if page != actual:
        for ln, (x, y) in enumerate(zip(page.splitlines(), actual.splitlines()), 1):
            if x != y:
                bad.append(f"{doc} differs from its re-rendered template at line {ln}:\n    expected: {x[:150]}\n    found:    {y[:150]}")
                break
        else:
            bad.append(f"{doc}: length differs from the re-rendered template")
    stripped = re.sub(r"⟦\d+⟧", " ", template)
    for ln, line in enumerate(stripped.splitlines(), 1):
        for m in TOK.finditer(line):
            n_free += 1
            bad.append(f"{doc} template line {ln}: number {m.group(0)!r} outside a placeholder | {line.strip()[:90]}")
print(f"make_finding re-run diffed (page, README, templates, map); {len(reg)} placeholders re-derived from their JSON paths; "
      f"{n_free} numbers outside placeholders; derived values and flags recomputed from raw inputs; {len(bad)} failures")
for b in bad:
    print("  FAIL:", b)
sys.exit(1 if bad else 0)
