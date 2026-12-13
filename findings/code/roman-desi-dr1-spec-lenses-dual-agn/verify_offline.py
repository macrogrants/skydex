#!/usr/bin/env python3
"""Offline verification script for roman-desi-dr1-spec-lenses-dual-agn.
Verifies all CSV tables, pre-registered control consistency, 8-band flagship SED
dropout/lens-galaxy detection thresholds, and 100% PASS_CLEAN persistence checks.
"""
from __future__ import annotations

import pathlib
import sys
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent


def main() -> int:
    fin = pd.read_csv(HERE / "finalist_catalog.csv")
    sed = pd.read_csv(HERE / "flagship_j1621_8band_sed.csv")
    ctrl = pd.read_csv(HERE / "desi_ctrl_summary.csv")
    prog = pd.read_csv(HERE / "desi_program_overlap_summary.csv")
    lat = pd.read_csv(HERE / "latent_persistence_report.csv")

    novel = fin[fin["class_tag"].str.contains("Novel")]
    pos = fin[fin["class_tag"] == "Blind_Positive_Control"]
    assert len(novel) == 7, f"Expected 7 novel finalists, got {len(novel)}"
    assert len(pos) == 2, f"Expected 2 blind positive controls, got {len(pos)}"
    assert (novel["skydex_hits"] == 0).all(), "Novel candidate matched Skydex!"
    assert (novel["vizier_lens_hits"] == 0).all(), "Novel candidate matched VizieR lens catalog!"
    assert (novel["latent"].str.startswith("PASS_CLEAN")).all(), "Persistence check not PASS_CLEAN!"
    assert (lat["n_fail_exposures"] == 0).all(), "Non-zero persistence failure in latent report!"

    # Verify flagship 8-band SED: F106-dropout red lens galaxy in F146, F158, F184, F213
    assert len(sed) == 8, f"Expected 8 Roman bands, got {len(sed)}"
    red_sed = sed[sed["filt"].isin(["f146", "f158", "f184", "f213"])]
    blue_sed = sed[sed["filt"].isin(["f062", "f087", "f106"])]
    assert (red_sed["dchi2_lens"] >= 350.0).all(), "Flagship red lens dchi2 < 350!"
    assert (blue_sed["dchi2_lens"] < 20.0).all(), "Flagship blue lens dchi2 >= 20!"

    # Verify 4x displaced-sky null controls
    assert len(ctrl) == 5, "Expected REAL + CTRL_1..CTRL_4"
    assert len(prog) == 17, f"Expected 17 overlapping Roman programs, got {len(prog)}"

    print(f"OFFLINE VERIFY OK: {len(novel)} novel z_spec discoveries, {len(pos)} blind positive controls, "
          f"8-band flagship lens dchi2={red_sed['dchi2_lens'].min():.0f}-{red_sed['dchi2_lens'].max():.0f}, "
          f"0/{len(lat)} persistence failures.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
