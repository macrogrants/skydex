#!/usr/bin/env python3
"""Tamper tests for check_numbers.py: each tamper must make the check FAIL.
Each test works on a temporary copy of the code directory and the page, changes one thing, and runs check_numbers.py.
"plain" tests change only the JSON (or page); "coordinated" tests change the JSON and then re-render the page, README,
templates and map with make_finding.py, as an attacker who keeps everything self-consistent would:
 - JSON numbers: change one value (ranks, control counts, a SPHEREx temperature);
 - JSON flags: flip one yes/no flag that make_finding turns into words (SPHEREx control count, gate0 any_found,
   ZTF DR method_ok, echo excluded / excluded_hot_all);
 - derived input: double one E_IR p16 integral without changing its integrand;
 - registry: repoint one numbers_map.json entry to another JSON path;
 - page: swap one number, and one generated word;
 - coordinated: a raw or derived value changed and everything re-rendered (offset kpc, D_L, SPHEREx z, the ZTF DR pull,
   the battery false passes, the SN 2010jl ratio, the last W1 visit, E_IR p16, method_ok, the top-band flag, the
   PR control, the TNS raw flag); these are caught only by check_numbers' recomputation from raw inputs.
Usage: python -I tamper_tests.py <finding.md>   (prints one line per test; exits 1 if any tamper is NOT caught)"""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
md = pathlib.Path(sys.argv[1]).resolve()
FILES = ("make_finding.py", "check_numbers.py", "results.json", "gate0.json", "spherex.json", "numbers_map.json",
         "page_template.txt", "readme_template.txt", "README.md")


def json_edit(root, path, fn):
    def f(td):
        J = json.loads((td / f"{root}.json").read_text())
        o = J
        for p in path[:-1]:
            o = o[p]
        old = o[path[-1]]; o[path[-1]] = fn(old)
        (td / f"{root}.json").write_text(json.dumps(J))
        return f"{root}.{'.'.join(map(str, path))} {old!r} -> {o[path[-1]]!r}"
    return f


def repoint(td):
    reg = json.loads((td / "numbers_map.json").read_text())
    by = {}
    for k, e in enumerate(reg):
        if e["kind"] == "num":
            by.setdefault((e["display"], e["decimals"], e["scale"], e["sign"]), []).append(k)
    same = [ks for ks in by.values() if len({reg[k]["path"] for k in ks}) > 1]
    if same:   # the hardest case: the new path renders to the same display
        k, j = next((a, b) for ks in same for a in ks for b in ks if reg[a]["path"] != reg[b]["path"])
    else:
        k, j = 0, 1
    old = reg[k]["path"]; reg[k]["path"] = reg[j]["path"]
    (td / "numbers_map.json").write_text(json.dumps(reg, indent=0))
    return f"#{k} {old} -> {reg[k]['path']} (display {reg[k]['display']!r} unchanged)"


def page_swap(a, b):
    def f(td):
        t = td / "page.md"; txt = t.read_text()
        if a not in txt:
            raise SystemExit(f"page tamper anchor not found: {a!r}")
        t.write_text(txt.replace(a, b, 1))
        return f"{a!r} -> {b!r}"
    return f


TESTS = [
    ("JSON number", json_edit("results", ["literature", "compilation", "epoch_matched", "rank_bb"], lambda v: v + 1)),
    ("JSON number", json_edit("results", ["literature", "compilation", "epoch_matched", "rank_mbb1"], lambda v: v + 1)),
    ("JSON number", json_edit("results", ["literature", "compilation", "epoch_matched", "hot_rank_bb"], lambda v: v + 1)),
    ("JSON number", json_edit("results", ["neowise", "controls_rank", "w1_floored:S_frac", "n_ctrl_ge_target"], lambda v: v + 1)),
    ("JSON number", json_edit("spherex", ["bbfit_psf", "T_1sig_range_K", 1], lambda v: v + 100.0)),
    ("JSON flag", json_edit("spherex", ["W2like_psf", "n_ctrl_ge_target"], lambda v: v + 1)),
    ("JSON flag", json_edit("gate0", ["any_found"], lambda v: not v)),
    ("JSON flag", json_edit("results", ["ztf_dr", "method_ok"], lambda v: not v)),
    ("JSON flag", json_edit("results", ["echo", "peak_echo_by_beta", "0", "excluded_hot_all"], lambda v: not v)),
    ("JSON flag", json_edit("results", ["echo", "peak_echo_by_beta", "1", "excluded"], lambda v: not v)),
    ("JSON flag", json_edit("results", ["validation", "discriminating"], lambda v: not v)),
    ("derived input", json_edit("results", ["dust", "E_IR_p16_erg", "mbb2"], lambda v: 2 * v)),
    ("registry", repoint),
    ("page number", page_swap("p(IIn) 0.823", "p(IIn) 0.51")),
    ("page word", page_swap("excluded for blackbody", "allowed for blackbody")),
    ("plain raw", json_edit("results", ["neowise", "cuts", "session", "w1_floored", "visits", -1, "excess_ujy"], lambda v: -50.0)),
    ("plain raw", json_edit("gate0", ["tns", "target", "classification_reports_no_data"], lambda v: not v)),
    ("plain raw", json_edit("gate0", ["skydex_prs", "control", "found"], lambda v: not v)),
    ("plain raw", json_edit("results", ["slsn_check", "fainter_than_cutoff"], lambda v: not v)),
    ("plain raw", json_edit("gate0", ["manual_checks", 0, "control_ok"], lambda v: not v)),
    ("plain raw", json_edit("results", ["ztf", "offset", "kpc"], lambda v: 5.0)),
]
COORD = [
    json_edit("results", ["ztf", "offset", "kpc"], lambda v: 5.0),
    json_edit("results", ["host", "D_L_Mpc"], lambda v: 200.0),
    json_edit("spherex", ["W2like_psf", "z_robust"], lambda v: 6.0),
    json_edit("results", ["ztf_dr", "method_check", "zg", "rms_pull"], lambda v: 1.0),
    json_edit("results", ["validation", "impostor_battery", "n_false_pass"], lambda v: 0),
    json_edit("results", ["literature", "compilation", "epoch_matched", "leader", "ratio_ours_bb"], lambda v: 0.10),
    json_edit("results", ["neowise", "cuts", "session", "w1_floored", "visits", -1, "excess_ujy"], lambda v: -50.0),
    json_edit("results", ["dust", "E_IR_p16_erg", "bb"], lambda v: 2 * v),
    json_edit("results", ["ztf_dr", "method_ok"], lambda v: not v),
    json_edit("results", ["literature", "compilation", "top_band_all_variants"], lambda v: not v),
    json_edit("results", ["literature", "compilation", "epoch_matched", "leader", "comparable"], lambda v: not v),
    json_edit("results", ["ztf", "offset", "off_nuclear"], lambda v: not v),
    json_edit("results", ["validation", "discriminating"], lambda v: not v),
    json_edit("gate0", ["skydex_prs", "control", "found"], lambda v: not v),
    json_edit("gate0", ["tns", "target", "classification_reports_no_data"], lambda v: not v),
    json_edit("gate0", ["any_found"], lambda v: not v),
    json_edit("gate0", ["zenodo", "target", 0, "n"], lambda v: v + 1),
    json_edit("gate0", ["zenodo", "control", 0, "n"], lambda v: 0),
    json_edit("spherex", ["W2like_psf", "n_ctrl_ge_target"], lambda v: v + 1),
]
TESTS += [("coordinated", fn) for fn in COORD]
fails = 0
for kind, fn in TESTS:
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)
        for f_ in FILES:
            shutil.copy(HERE / f_, td / f_)
        shutil.copy(md, td / "page.md")
        what = fn(td)
        if kind == "coordinated":   # re-render page, README, templates and map from the tampered JSON
            rr = subprocess.run([sys.executable, "-I", str(td / "make_finding.py"), "--out", str(td / "page.md")], capture_output=True, text=True, cwd=td)
            if rr.returncode:
                what += " (make_finding refused to render)"
        r = subprocess.run([sys.executable, "-I", str(td / "check_numbers.py"), str(td / "page.md"), str(td), str(td)],
                           capture_output=True, text=True)
        ok = r.returncode != 0
        fails += not ok
        fl = [ln.strip() for ln in r.stdout.splitlines() if "FAIL:" in ln]
        der = [ln for ln in fl if "derived" in ln]
        print(f"{kind}: {what}: {'FAILS as required' if ok else 'NOT CAUGHT'} ({len(fl)} failures) | {(der or fl or [''])[0][:140]}")
with tempfile.TemporaryDirectory() as td:   # the untampered copy must pass, or the tests above prove nothing
    td = pathlib.Path(td)
    for f_ in FILES:
        shutil.copy(HERE / f_, td / f_)
    shutil.copy(md, td / "page.md")
    r = subprocess.run([sys.executable, "-I", str(td / "check_numbers.py"), str(td / "page.md"), str(td), str(td)], capture_output=True, text=True)
    print(f"untampered copy: {'passes' if r.returncode == 0 else 'FAILS (tests invalid)'}")
    fails += r.returncode != 0
sys.exit(1 if fails else 0)
