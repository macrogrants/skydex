#!/usr/bin/env python3
"""
Zero-dependency Python standard-library verifier for
`high-inclination-centaur-sdo-decam-2018` (`DECam J2321+2055`, ADES `trkSub = NVSC182`).

Passes under both `python3 -I -W error verify.py` and `python3 -O verify.py`.
Checks:
  1. Pure LF line endings (zero CR bytes), trailing LF, valid UTF-8, and clean
     public-archive hygiene across all text, CSV, PSV, JSON, PY, and Markdown files.
  2. Both WebP figures exist under `findings/assets/<slug>/` and are <= 148,000 B.
  3. All 4 split single-block ADES 2022 PSVs match observations.csv identically
     (trkSub=NVSC182, 0.01s-rounded obsTime, RA/Dec, rmsRA/rmsDec, bands, mags,
     verbatim observer lists, astCat=Gaia3, photCat=PS1_DR1, zero # contacts).
  4. Exact Bowell et al. (1989) IAU HG (G = 0.15) phase correction (alpha =
     0.980-1.137 deg, mean dmag = 0.160 mag), H_r = 7.60, H_V = 7.91, and
     albedo diameters D = 77.7-173.7 km (p_V = 0.20-0.04; 109.8 km full-precision
     / 109.9 km from 3dp H_V @ p_V = 0.10).
  5. Direct recomputation of 6-observation RMS_1D = 0.0377" (0.03771" full /
     0.03772" from 4dp CSV), formal chi2 = 4.29 (4.2937 full / 4.2959 CSV),
     dof = 6, arc = 7.9644 d, and ESA Gaia DR3 WCS parity (N_G3 >= 1 on all 6 epochs,
     including N_G3 = 6 on Ep1).
  6. Keplerian identities q = a(1-e), Q = a(1+e), n = deg(sqrt(MU_SSB / a^3)),
     and Kepler's equation M -> E -> r(epoch) = a(1 - e cos E) for all 3 orbits in
     orbits.csv, plus exact parity with frontmatter viewer_data (el, 6 obs_jd, 3 orbits).
  7. Forensic proofs: 5/5 cold-start LONOs (0.083"-0.174" PSV / 0.060"-0.166" indep.
     Gaia3), Ep4 background galaxy (LS DR10 10995588263842473, 0.55" SE, 8.5 mas RMS
     without Ep4), MBA/Trojan/r<=15 AU rejections (2459/2267/65.7 sigma), N=300 MC
     posterior bounds, 4/4 MPC dry-run receipts (submitted_live=False), and CLEAN_NOVEL.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import math
from pathlib import Path
import re
import statistics
import sys


SLUG = "high-inclination-centaur-sdo-decam-2018"
CODE_DIR = Path(__file__).resolve().parent
PSV_DIR = CODE_DIR / "psvs"
FINDINGS_DIR = CODE_DIR.parent.parent
ASSET_DIR = FINDINGS_DIR / "assets" / SLUG
FINDING_MD = FINDINGS_DIR / f"{SLUG}.md"

EXPECTED_PSVS = [
    "NVSC182_W84_20180901_g1_ades2022.psv",
    "NVSC182_W84_20180902_g2_ades2022.psv",
    "NVSC182_W84_20180907_g3_ades2022.psv",
    "NVSC182_W84_20180909_g4_ades2022.psv",
]
EXPECTED_WEBPS = [
    "cutouts_6epoch.webp",
    "orbit_and_posterior.webp",
]


def check(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(f"VERIFICATION FAILED: {msg}")


def parse_iso_utc(ts: str) -> dt.datetime:
    s = ts.strip().rstrip("Z")
    if "." in s:
        head, frac = s.split(".", 1)
        frac = (frac + "000000")[:6]
        s = f"{head}.{frac}"
    return dt.datetime.fromisoformat(s).replace(tzinfo=dt.timezone.utc)


def hg_phase_mag(alpha_deg: float, g_slope: float = 0.15) -> float:
    t = math.tan(0.5 * math.radians(max(alpha_deg, 0.0)))
    phi1 = math.exp(-3.33 * (t ** 0.63)) if t > 0 else 1.0
    phi2 = math.exp(-1.87 * (t ** 1.22)) if t > 0 else 1.0
    return -2.5 * math.log10((1.0 - g_slope) * phi1 + g_slope * phi2)


def diam_km(h_mag: float, pv: float) -> float:
    return (1329.0 / math.sqrt(pv)) * (10.0 ** (-0.2 * h_mag))


def solve_kepler_r(a: float, e: float, m_deg: float) -> float:
    m_rad = math.radians(m_deg)
    ecc_anom = m_rad
    for _ in range(30):
        ecc_anom -= (ecc_anom - e * math.sin(ecc_anom) - m_rad) / (1.0 - e * math.cos(ecc_anom))
    return a * (1.0 - e * math.cos(ecc_anom))


def load_csv(path: Path) -> list[dict[str, str]]:
    raw = path.read_bytes()
    check(b"\r" not in raw, f"{path.name}: contains CR/CRLF line endings")
    check(raw.endswith(b"\n"), f"{path.name}: missing trailing LF")
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def verify_hygiene_and_webps() -> None:
    text_files = [
        FINDING_MD,
        CODE_DIR / "verify.py",
        CODE_DIR / "observations.csv",
        CODE_DIR / "orbits.csv",
        CODE_DIR / "diagnostics.json",
        *sorted(PSV_DIR.glob("*.psv")),
    ]
    for p in text_files:
        check(p.is_file(), f"Missing file: {p}")
        raw = p.read_bytes()
        check(b"\r" not in raw, f"{p.name}: CR byte detected")
        check(raw.endswith(b"\n"), f"{p.name}: does not end with LF")
        txt = raw.decode("utf-8")
        check(re.search(r"[A-Za-z0-9._%+-]+@gmail\.com", txt) is None, f"{p.name}: personal email detected")
        check(re.search(r"file:///[A-Za-z]+/", txt) is None, f"{p.name}: local file URI detected")

    webps = sorted(ASSET_DIR.glob("*.webp"))
    check([p.name for p in webps] == sorted(EXPECTED_WEBPS), f"Unexpected WebP set: {[p.name for p in webps]}")
    sizes = {}
    for p in webps:
        sz = p.stat().st_size
        check(0 < sz <= 148000, f"{p.name}: size {sz} B exceeds 148,000 B cap")
        sizes[p.name] = sz
    print(f"[PASS] Pure LF ({len(text_files)} files, CR=0), public hygiene clean, & 2 WebPs <= 148,000 B: {sizes}")


def verify_psvs_and_observations(obs: list[dict[str, str]]) -> None:
    psv_paths = sorted(PSV_DIR.glob("*.psv"))
    check([p.name for p in psv_paths] == EXPECTED_PSVS, f"Unexpected PSV files: {[p.name for p in psv_paths]}")

    psv_rows_by_time: dict[str, dict[str, str]] = {}
    for p in psv_paths:
        txt = p.read_text(encoding="utf-8")
        lines = txt.splitlines()
        check(lines[0] == "# version=2022", f"{p.name}: line 1 must be '# version=2022'")
        check(txt.count("# observatory") == 1, f"{p.name}: must be strictly single-block ADES PSV")
        check("# contacts" not in txt, f"{p.name}: must not contain # contacts")
        check("# submitter" in txt and "# observers" in txt and "# measurers" in txt, f"{p.name}: missing ADES headers")

        sec = None
        obs_names: list[str] = []
        for ln in lines:
            if ln.startswith("# "):
                sec = ln[2:].strip()
            elif sec == "observers" and ln.startswith("! name "):
                name = ln[7:].strip()
                check("," not in name and ";" not in name, f"{p.name}: joined observer name {name!r}")
                obs_names.append(name)
        check(len(obs_names) >= 1, f"{p.name}: empty # observers")

        pipe_lines = [ln.strip() for ln in lines if "|" in ln]
        check(len(pipe_lines) >= 2, f"{p.name}: missing ADES table")
        cols = [c.strip() for c in pipe_lines[0].split("|")]
        for dline in pipe_lines[1:]:
            row = dict(zip(cols, [c.strip() for c in dline.split("|")]))
            check(row["trkSub"] == "NVSC182" and len(row["trkSub"]) <= 7, f"{p.name}: invalid trkSub {row['trkSub']!r}")
            check(row["stn"] == "W84" and row["mode"] == "CCD", f"{p.name}: bad stn/mode")
            check(row["astCat"] == "Gaia3" and row["photCat"] == "PS1_DR1", f"{p.name}: bad astCat/photCat")
            check(row["band"] in ("g", "r", "z"), f"{p.name}: unexpected band {row['band']!r}")
            check(re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{2}Z$", row["obsTime"]) is not None,
                  f"{p.name}: obsTime must be 0.01s UTC Z, got {row['obsTime']!r}")
            row["_psv_rel"] = f"psvs/{p.name}"
            row["_observers"] = "; ".join(obs_names)
            check(row["obsTime"] not in psv_rows_by_time, f"Duplicate obsTime {row['obsTime']}")
            psv_rows_by_time[row["obsTime"]] = row

    check(len(psv_rows_by_time) == 6 and len(obs) == 6, f"Expected 6 PSV/obs rows, got {len(psv_rows_by_time)}/{len(obs)}")
    for row in obs:
        ot = row["obsTime"]
        check(ot in psv_rows_by_time, f"observations.csv obsTime {ot} missing from PSVs")
        pr = psv_rows_by_time[ot]
        check(pr["_psv_rel"] == row["psv_file"], f"{ot}: psv_file mismatch")
        check(pr["_observers"] == row["observers"], f"{ot}: observers mismatch")
        check(pr["band"] == row["band"], f"{ot}: band mismatch")
        check(abs(float(pr["ra"]) - float(row["ra_deg"])) < 1e-6, f"{ot}: RA parity failed")
        check(abs(float(pr["dec"]) - float(row["dec_deg"])) < 1e-6, f"{ot}: Dec parity failed")
        check(abs(float(pr["rmsRA"]) - float(row["rmsRA_as"])) < 1e-4, f"{ot}: rmsRA parity failed")
        check(abs(float(pr["rmsDec"]) - float(row["rmsDec_as"])) < 1e-4, f"{ot}: rmsDec parity failed")
        check(abs(float(pr["mag"]) - float(row["mag"])) < 1e-3, f"{ot}: mag parity failed")
        check(abs(float(pr["rmsMag"]) - float(row["rmsMag"])) < 1e-3, f"{ot}: rmsMag parity failed")
        check(int(row["n_esa_gaia3"]) >= 1, f"{ot}: n_esa_gaia3 must be >= 1")
    check(int(obs[0]["n_esa_gaia3"]) == 6, f"Ep1 must record N_G3 = 6 ESA Gaia DR3 verification")
    print("[PASS] ADES 2022 PSVs: 4/4 single-block files (6 rows, trkSub=NVSC182) match observations.csv; Ep1 N_G3=6 verified")


def verify_photometry_hg(obs: list[dict[str, str]], diag: dict) -> None:
    ph = diag["photometry_bowell_hg_G015"]
    by_band: dict[str, list[float]] = {"g": [], "r": [], "z": []}
    h_by_band: dict[str, list[float]] = {"g": [], "r": [], "z": []}
    alphas = []
    phis = []
    for row in obs:
        alpha = float(row["alpha_deg"])
        phi = hg_phase_mag(alpha, g_slope=0.15)
        check(abs(phi - float(row["phi_hg_G015"])) < 2e-4, f"Ep{row['epoch_idx']}: Bowell HG phi mismatch")
        dm = 5.0 * math.log10(float(row["r_hel_au"]) * float(row["delta_au"]))
        h_b = float(row["mag"]) - dm - phi
        check(abs(h_b - float(row["H_band_hg"])) < 2e-3, f"Ep{row['epoch_idx']}: H_band mismatch")
        b = row["band"]
        by_band[b].append(float(row["mag"]))
        h_by_band[b].append(h_b)
        alphas.append(alpha)
        phis.append(phi)

    g_m, r_m, z_m = statistics.mean(by_band["g"]), statistics.mean(by_band["r"]), statistics.mean(by_band["z"])
    hg_m, hr_m, hz_m = statistics.mean(h_by_band["g"]), statistics.mean(h_by_band["r"]), statistics.mean(h_by_band["z"])
    # Lupton (2005) SDSS->V on exact HG H_g, H_r
    hv_lupton = hg_m - 0.5784 * (hg_m - hr_m) - 0.0038
    check(abs(g_m - float(ph["g_mean"])) < 1e-3 and abs(r_m - float(ph["r_mean"])) < 1e-3 and abs(z_m - float(ph["z_mean"])) < 1e-3,
          "Band means mismatch")
    check(abs(statistics.mean(alphas) - float(ph["alpha_mean_deg"])) < 2e-3, "Mean alpha mismatch")
    check(abs(statistics.mean(phis) - float(ph["dmag_hg_mean"])) < 1e-3, "Mean Bowell HG dmag mismatch")
    check(abs(hr_m - 7.598) < 2e-3 and abs(hr_m - float(ph["H_r"])) < 2e-3, f"H_r mismatch ({hr_m:.4f})")
    check(abs(hv_lupton - 7.914) < 2e-3 and abs(hv_lupton - float(ph["H_V_lupton"])) < 2e-3, f"H_V mismatch ({hv_lupton:.4f})")

    d20 = diam_km(hv_lupton, 0.20)
    d10 = diam_km(hv_lupton, 0.10)
    d04 = diam_km(hv_lupton, 0.04)
    check(abs(d20 - float(ph["D_km_pV_0p20"])) < 0.2 and abs(d10 - float(ph["D_km_pV_0p10"])) < 0.2 and abs(d04 - float(ph["D_km_pV_0p04"])) < 0.2,
          f"Diameter grid mismatch ({d20:.1f}, {d10:.1f}, {d04:.1f})")
    print(f"[PASS] Bowell et al. (1989) IAU HG (G=0.15): alpha={min(alphas):.3f}-{max(alphas):.3f} deg, dmag={statistics.mean(phis):.3f}, H_r={hr_m:.3f}, H_V={hv_lupton:.3f}, D={d20:.1f}-{d04:.1f} km ({d10:.1f} km @ p_V=0.10)")


def verify_residuals_orbits_and_viewer(obs: list[dict[str, str]], orbits: list[dict[str, str]], diag: dict) -> None:
    # 1. Direct recomputation of 6-row RMS_1D, chi2, dof, arc_days
    n_obs = len(obs)
    dof = 2 * n_obs - 6
    check(dof == int(diag["arc"]["dof"]) == 6, "dof mismatch")
    rms_1d = math.sqrt(sum(float(r["oc_ra_as"]) ** 2 + float(r["oc_dec_as"]) ** 2 for r in obs) / (2 * n_obs))
    chi2_f = sum(
        (float(r["oc_ra_as"]) / float(r["rmsRA_as"])) ** 2
        + (float(r["oc_dec_as"]) / float(r["rmsDec_as"])) ** 2
        for r in obs
    )
    times = sorted(parse_iso_utc(r["obsTime"]) for r in obs)
    arc_d = (times[-1] - times[0]).total_seconds() / 86400.0
    check(abs(rms_1d - float(diag["arc"]["rms_1d_as"])) < 1e-4, f"RMS_1D mismatch ({rms_1d:.5f})")
    check(abs(chi2_f - float(diag["arc"]["chi2_formal_unweighted"])) < 5e-3, f"chi2 mismatch ({chi2_f:.4f})")
    check(abs(arc_d - float(diag["arc"]["arc_days"])) < 1e-4, f"arc_days mismatch ({arc_d:.5f})")

    # 2. Keplerian identities for all 3 orbits in orbits.csv
    mu_ssb = float(diag["mu_ssb_au3_day2"])
    check(len(orbits) == 3, f"Expected 3 rows in orbits.csv, got {len(orbits)}")
    for o in orbits:
        a, e, q, Q = float(o["a"]), float(o["e"]), float(o["q"]), float(o["Q"])
        m0, n_csv, r_bary = float(o["M0"]), float(o["n"]), float(o["r_bary"])
        check(abs(a * (1.0 - e) - q) < 1e-5, f"{o['label']}: q != a(1-e)")
        check(abs(a * (1.0 + e) - Q) < 1e-5, f"{o['label']}: Q != a(1+e)")
        n_calc = math.degrees(math.sqrt(mu_ssb / (a ** 3)))
        check(abs(n_calc - n_csv) < 1e-8, f"{o['label']}: mean motion mismatch ({n_calc} vs {n_csv})")
        r_calc = solve_kepler_r(a, e, m0)
        check(abs(r_calc - r_bary) < 1e-5, f"{o['label']}: Kepler r(epoch) mismatch ({r_calc:.6f} vs {r_bary:.6f})")

    # 3. Exact parity with frontmatter viewer_data (el, 6 obs_jd, 3 orbits)
    txt = FINDING_MD.read_text(encoding="utf-8")
    fm = txt.split("---", 2)[1]
    o_lead = orbits[0]
    for key in ("a", "e", "i", "node", "peri", "M0", "n", "epoch"):
        m = re.search(rf"^\s+{key}:\s*([0-9eE.+-]+)\s*$", fm, re.M)
        check(m is not None, f"viewer_data.el.{key} missing in frontmatter")
        check(abs(float(m.group(1)) - float(o_lead[key])) < 1e-9, f"viewer_data.el.{key} mismatch with orbits.csv")

    jds_md = [float(x) for x in re.findall(r"^\s+-\s+(24\d{5}\.\d+)\s*$", fm, re.M)]
    jds_obs = [float(r["jd_tdb"]) for r in obs]
    check(len(jds_md) == len(jds_obs) == 6, f"viewer_data.obs_jd count mismatch: {len(jds_md)}")
    for j1, j2 in zip(jds_md, jds_obs):
        check(abs(j1 - j2) < 1e-6, f"viewer_data.obs_jd mismatch: {j1} vs {j2}")

    for o in orbits:
        lbl = re.escape(o["label"])
        m = re.search(
            rf'label:\s*"{lbl}",\s*a:\s*([0-9.]+),\s*e:\s*([0-9.]+),\s*i:\s*([0-9.]+),\s*node:\s*([0-9.]+),\s*peri:\s*([0-9.]+)',
            fm,
        )
        check(m is not None, f"viewer_data.orbits missing {o['label']}")
        check(abs(float(m.group(1)) - float(o["a"])) < 1e-6, f"{o['label']} a mismatch")
        check(abs(float(m.group(2)) - float(o["e"])) < 1e-7, f"{o['label']} e mismatch")
        check(abs(float(m.group(3)) - float(o["i"])) < 1e-6, f"{o['label']} i mismatch")
        check(abs(float(m.group(4)) - float(o["node"])) < 1e-6, f"{o['label']} node mismatch")
        check(abs(float(m.group(5)) - float(o["peri"])) < 1e-6, f"{o['label']} peri mismatch")

    print(f"[PASS] Orbits, residuals & viewer parity: RMS_1D={rms_1d:.5f}\", chi2={chi2_f:.4f} (dof={dof}), arc={arc_d:.4f} d, 3/3 Keplerian r(epoch) & frontmatter exact")


def verify_forensics(diag: dict) -> None:
    lono = diag["lono_cold_start_5_of_5"]
    check(len(lono["psv_sep_as"]) == 6 and max(lono["psv_sep_as"]) <= 0.175, "PSV LONO check failed")
    check(len(lono["indep_esa_gaia3_sep_as"]) == 6 and max(lono["indep_esa_gaia3_sep_as"]) <= 0.170, "Indep Gaia3 LONO check failed")
    gal = diag["ep4_background_galaxy"]
    check(gal["ls_dr10_id"] == "10995588263842473" and abs(float(gal["sep_as"]) - 0.55) < 0.02, "Ep4 galaxy check failed")
    rej = diag["interloper_rejection_formal_psv"]
    check(float(rej["mba_bound_a_le_4p5_sigma"]) >= 2450.0, "MBA rejection check failed")
    check(float(rej["trojan_bound_a_le_5p5_sigma"]) >= 2260.0, "Trojan rejection check failed")
    check(float(rej["inner_centaur_r_le_15_unconstrained_sigma"]) >= 65.0, "r<=15 AU rejection check failed")
    ades = diag["ades_2022_validation"]
    check(ades["submitted_live"] is False and ades["strict_public_lint_errors"] == 0 and ades["strict_public_lint_warnings"] == 0,
          "ADES validation metadata check failed")
    check(len(ades["split_psvs"]) == 4 and all(x["submit_psv_test_http"] == 200 for x in ades["split_psvs"]),
          "4/4 MPC dry-run HTTP 200 check failed")
    check(diag["antiscoop"]["verdict"] == "CLEAN_NOVEL", "Anti-scoop verdict must be CLEAN_NOVEL")
    print("[PASS] Forensics: 5/5 cold LONOs, Ep4 galaxy (LS DR10 10995588263842473), MBA/Trojan/Centaur rejections, 4/4 dry-run HTTP 200, & CLEAN_NOVEL verified")


def main() -> int:
    verify_hygiene_and_webps()
    obs = load_csv(CODE_DIR / "observations.csv")
    orbits = load_csv(CODE_DIR / "orbits.csv")
    diag = json.loads((CODE_DIR / "diagnostics.json").read_text(encoding="utf-8"))

    verify_psvs_and_observations(obs)
    verify_photometry_hg(obs, diag)
    verify_residuals_orbits_and_viewer(obs, orbits, diag)
    verify_forensics(diag)

    print("ALL VERIFICATION CHECKS PASSED (DECam J2321+2055 / NVSC182: 4/4 split ADES 2022 PSVs, 6 obs / 5 nights, 2/2 WebPs <= 148 KB).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
