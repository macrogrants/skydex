#!/usr/bin/env python3
"""Reproduce exact dual-survey area, Planck18 physical scales, Bell+03 stellar masses,
control comparisons, and symmetric PSF-filtered GC audit statistics from summary.json."""
import json, math
from pathlib import Path

data = json.loads((Path(__file__).resolve().parent / "summary.json").read_text(encoding="utf-8"))
print(f"Exact DR10-South intersect Roman L4 area: {data['survey_area_exact']['total_dual_survey_cell_union_deg2']:.3f} deg^2")
for pid, v in data["survey_area_exact"]["by_pid"].items():
    print(f"  PID {pid}: {v['cells_in_dr10']:4d}/{v['cells_total']:4d} cells -> {v['dr10_overlap_deg2']:.3f} deg^2")

print("\nObjects:")
for obj in data["objects"]:
    s = obj["roman_sersic"]
    gc = s["gc_audit_symmetric"]
    tag = "NOVEL" if obj["is_novel"] else "CTRL "
    d_min = 1.5 / (s["re_arcsec"] * 4.848137e-3)
    print(
        f"  [{tag}] {obj['name']:15s} | PID {obj['pid']} | r_e={s['re_arcsec']:4.2f}\" n={s['n_sersic']:.2f} "
        f"mu0_g={obj['ls_dr10']['mu0_g']:.2f} diff={s['diffuse_snr_1p5re']:+6.1f}sig inv={s['inverted_null_snr']:+6.1f}sig "
        f"| d_UDG>={d_min:5.1f} Mpc | re_kpc={obj['re_kpc_if_assoc']} | GC_sym={gc['n_psf_in_2re']} vs {gc['expected_bg']} ({gc['poisson_sigma']:+.1f}sig)"
    )
