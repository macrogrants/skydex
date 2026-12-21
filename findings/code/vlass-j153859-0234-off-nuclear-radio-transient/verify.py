#!/usr/bin/env python3
"""Standard-library verifier for vlass-j153859-0234-off-nuclear-radio-transient."""
import csv
import hashlib
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def check_manifest():
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    for entry in manifest["files"]:
        p = ROOT / entry["path"]
        assert p.is_file(), f"Missing file: {entry['path']}"
        raw = p.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        assert digest == entry["sha256"], f"SHA-256 mismatch on {entry['path']}"
        assert len(raw) == entry["bytes"], f"Byte size mismatch on {entry['path']}"
    return len(manifest["files"])


def parse_plot_series(md_text):
    series = {}
    cur = None
    in_plot = False
    for ln in md_text.splitlines():
        if ln.startswith("  plot:"):
            in_plot = True
            continue
        if in_plot and ln and not ln.startswith(" "):
            break
        if not in_plot:
            continue
        m_lbl = re.match(r"\s+- label:\s*(.+)", ln)
        if m_lbl:
            cur = m_lbl.group(1).strip().strip('"')
            series[cur] = []
            continue
        m_pt = re.match(r"\s+- \[([+-]?\d+(?:\.\d+)?),\s*([+-]?\d+(?:\.\d+)?)", ln)
        if m_pt and cur is not None:
            series[cur].append([float(m_pt.group(1)), float(m_pt.group(2))])
    return series


def main():
    n_files = check_manifest()
    meas = json.loads((ROOT / "measurements.json").read_text(encoding="utf-8"))
    json.loads((ROOT / "searches.json").read_text(encoding="utf-8"))
    json.loads((ROOT / "archive.json").read_text(encoding="utf-8"))
    rows = list(csv.DictReader((ROOT / "radio_photometry.csv").open(encoding="utf-8")))

    by_sb = {}
    for r in rows:
        if r["survey"].startswith("ASKAP") and r["included"] == "yes" and ".SB" in r["source_file"]:
            sb = "SB" + r["source_file"].split(".SB")[1].split(".")[0]
            by_sb[sb] = r

    a = by_sb["SB21985"]
    b = by_sb["SB71863"]
    assert a["tile"] == b["tile"], "ASKAP tile mismatch"
    assert float(a["freq_MHz"]) == float(b["freq_MHz"]), "ASKAP frequency mismatch"
    df = float(b["peak_mJy_beam"]) - float(a["peak_mJy_beam"])
    df_err = math.hypot(float(a["rms_mJy_beam"]), float(b["rms_mJy_beam"]))
    sig = df / df_err
    exp_sig = 5.84
    ok_sig = abs(sig - exp_sig) < 0.05
    print(f"{'PASS' if ok_sig else 'FAIL'} ASKAP {a['tile']} {a['freq_MHz']} MHz (SB21985->SB71863): delta={df:+.3f}+-{df_err:.3f} mJy/beam ({sig:+.2f} sigma, expected {exp_sig:+.2f})")
    assert ok_sig

    # Verify VLASS peak/forced flux values
    vlass_rows = {r["epoch_label"]: r for r in rows if r["survey"] == "VLASS" and r["included"] == "yes"}
    v_det = vlass_rows["3.2_QL"]
    s3 = float(v_det["peak_mJy_beam"])
    es3 = float(v_det["rms_mJy_beam"])
    exp_s3 = 1.797
    ok_v = abs(s3 - exp_s3) < 0.02
    print(f"{'PASS' if ok_v else 'FAIL'} VLASS {v_det['epoch_label']} peak={s3:.3f}+-{es3:.3f} mJy/beam (expected {exp_s3:.3f}), S/N={s3/es3:.1f}")
    assert ok_v

    # Verify spectral index (non-simultaneous)
    s137 = float(b["peak_mJy_beam"])
    es137 = float(b["rms_mJy_beam"])
    alpha = math.log(s3 / s137) / math.log(3000.0 / float(b["freq_MHz"]))
    ealpha = math.hypot(es3 / s3, es137 / s137) / math.log(3000.0 / float(b["freq_MHz"]))
    exp_alpha = -0.26
    ok_a = abs(alpha - exp_alpha) < 0.03
    print(f"{'PASS' if ok_a else 'FAIL'} Non-simultaneous alpha(1.37-3.0 GHz)={alpha:+.2f}+-{ealpha:.2f} (expected {exp_alpha:+.2f})")
    assert ok_a

    # Verify optional luminosity
    dl_mpc = meas.get("host", {}).get("luminosity_distance_Mpc")
    z = meas.get("host", {}).get("redshift")
    if dl_mpc and z is not None:
        dl_cm = float(dl_mpc) * 3.085677581e24
        l_nu = 4.0 * math.pi * (dl_cm ** 2) * (s3 * 1e-26) / (1.0 + float(z))
        exp_l = 2.53e+29
        if exp_l is not None:
            ok_l = abs(l_nu / exp_l - 1.0) < 0.03
            print(f"{'PASS' if ok_l else 'FAIL'} L_3GHz={l_nu:.3e} erg/s/Hz (expected {exp_l:.3e})")
            assert ok_l

    # Verify markdown plot series match CSV
    md_path = ROOT / "vlass-j153859-0234-off-nuclear-radio-transient.md"
    if not md_path.is_file():
        md_path = ROOT.parents[1] / "vlass-j153859-0234-off-nuclear-radio-transient.md"
    md_text = md_path.read_text(encoding="utf-8")
    series = parse_plot_series(md_text)
    vlass_exp_series = [[float(vlass_rows[k]["mjd"]), float(vlass_rows[k]["forced_mJy_beam"])] for k in ['1.2_QL', '2.2_QL', '3.2_QL']]
    assert series["VLASS 3 GHz (QL, forced)"] == vlass_exp_series, f"VLASS plot mismatch: {series['VLASS 3 GHz (QL, forced)']} vs {vlass_exp_series}"
    ask_sbs = ['SB21985', 'SB35500', 'SB38963', 'SB51203', 'SB58000', 'SB63061', 'SB71863']
    ask_exp_series = [[float(by_sb[sb]["mjd"]), float(by_sb[sb]["peak_mJy_beam"])] for sb in ask_sbs]
    assert series["ASKAP 0.89-1.66 GHz (RACS + VAST)"] == ask_exp_series, f"ASKAP plot mismatch: {series['ASKAP 0.89-1.66 GHz (RACS + VAST)']} vs {ask_exp_series}"
    print(f"PASS Plot series match radio_photometry.csv; manifest verified ({n_files} files).")
    print("PASS ALL CHECKS")


if __name__ == "__main__":
    main()
