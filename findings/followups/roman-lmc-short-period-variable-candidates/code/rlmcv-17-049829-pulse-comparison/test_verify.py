#!/usr/bin/env python3
"""Unit and end-to-end synthetic tests for verify.py (stdlib + numpy only)."""

from __future__ import annotations

import csv
import io
import json
import math
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

import numpy as np

import verify

HERE = Path(__file__).resolve().parent
INPUT = HERE.parent / "rlmcv-17-049829-pulse-strength"


def make_synthetic_lc(
    t: np.ndarray,
    f1: float,
    f2: float,
    a1: float,
    b1: float,
    a2: float,
    b2: float,
    phi0_1: float = 0.73,
    phi0_2: float = -1.21,
    m0: float = 18.5,
    extra_quad: float = 0.004,
) -> np.ndarray:
    """Generate noiseless OGLE magnitudes with exact known phase-locked modulation."""
    t_c = t - np.median(t)
    th1 = 2.0 * np.pi * f1 * t_c - phi0_1
    th2 = 2.0 * np.pi * f2 * t_c - phi0_2
    # Relative flux y with strong fundamental parents, harmonics, trend, and explicit products.
    y = (
        0.002 + 1e-6 * t_c
        + 0.08 * np.cos(th1) + 0.015 * np.cos(2.0 * th1 + 0.4) + 0.005 * np.sin(3.0 * th1)
        + 0.04 * np.cos(th2) + 0.006 * np.cos(2.0 * th2 - 0.3)
        + (a1 * np.cos(th1) + b1 * np.sin(th1) + a2 * np.cos(2.0 * th1) + b2 * np.sin(2.0 * th1)) * np.cos(th2)
        + extra_quad * (np.cos(th1) - 0.5 * np.sin(2.0 * th1)) * np.sin(th2)
    )
    # Make the median magnitude exactly m0. Even counts use the geometric
    # mean of the two center fluxes. Change only the additive constant.
    z = np.sort(y)
    low, high = z[(len(z)-1)//2], z[len(z)//2]
    y = y - (low+high)/2 + np.hypot(1, (high-low)/2) - 1
    return m0 - 2.5 * np.log10(1.0 + y)


def make_catalog_line(star_id: str, p1: float, p2: float | None = None, p3: float | None = None) -> str:
    """Format an OGLE-IV DSCT catalog row (11, 19, or 27 whitespace tokens)."""
    base = f"{star_id}  18.500 18.900  {p1:.8f} 0.00000005  7000.01000  0.250  0.400 3.900  0.150 1.600"
    if p2 is not None:
        base += f"  {p2:.8f} 0.00000005  7000.02000  0.120  0.200 3.100  0.000 -"
    if p3 is not None:
        base += f"  {p3:.8f} 0.00000005  7000.03000  0.050  0.000 -  0.000 -"
    return base


def write_tar_gz(tar_path: Path, files: dict[str, str], add_non_regular: bool = True) -> None:
    """Create a .tar.gz archive with optional directory/symlink entries to test regular-file streaming."""
    with tarfile.open(tar_path, mode="w:gz") as tf:
        if add_non_regular:
            d_info = tarfile.TarInfo("phot/I")
            d_info.type = tarfile.DIRTYPE
            tf.addfile(d_info)
            s_info = tarfile.TarInfo("phot/I/SYMLINK-STAR.dat")
            s_info.type = tarfile.SYMTYPE
            s_info.linkname = "phot/I/OTHER.dat"
            tf.addfile(s_info)
        for name, text in files.items():
            raw = text.encode("utf-8")
            info = tarfile.TarInfo(name)
            info.size = len(raw)
            tf.addfile(info, io.BytesIO(raw))


class VerifyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.roman = verify.fit_roman_reference(INPUT / "frozen.csv", INPUT / "train.csv")
        cls.rm = cls.roman["mean_AB"]

    def test_roman_reference_reproducible(self) -> None:
        self.assertEqual(self.roman["id"], "RLMCV 17-049829")
        self.assertEqual(self.roman["epoch_A"]["n"], 150)
        self.assertEqual(self.roman["epoch_B"]["n"], 408)
        self.assertEqual(self.roman["epoch_A"]["rank1"], 26)
        self.assertEqual(self.roman["epoch_B"]["rank1"], 26)
        self.assertTrue(self.rm["peak_ge_075"])
        self.assertAlmostEqual(self.rm["peak_phase"], 0.875, places=3)
        self.assertLess(self.rm["b1"], 0.0)
        self.assertLess(self.rm["b2"], 0.0)
        self.assertAlmostEqual(
            self.rm["b1"], 0.5 * (self.roman["epoch_A"]["b1"] + self.roman["epoch_B"]["b1"]), places=14
        )

    def test_binom_upper_tail_exact_and_large_n(self) -> None:
        self.assertIsNone(verify.binom_upper_tail(0, 0))
        self.assertEqual(verify.binom_upper_tail(0, 10), 1.0)
        self.assertEqual(verify.binom_upper_tail(11, 10), 0.0)
        self.assertAlmostEqual(verify.binom_upper_tail(8, 10, 1, 2), 56 / 1024, places=15)
        self.assertAlmostEqual(verify.binom_upper_tail(2, 3, 1, 4), 10 / 64, places=15)
        # Ensure large n does not overflow float(math.comb(...)).
        p_large = verify.binom_upper_tail(700, 1200, 1, 2)
        self.assertIsNotNone(p_large)
        self.assertGreater(p_large, 0.0)
        self.assertLess(p_large, 1e-8)

    def test_synthetic_forward_reverse_and_fixed1_rss(self) -> None:
        rng = np.random.default_rng(42)
        t = np.sort(rng.uniform(7000.0, 9500.0, 320))
        p_slow, p_fast = 0.080, 0.062  # ratio = 0.775
        f1, f2 = 1.0 / p_slow, 1.0 / p_fast
        meta = (p_slow, p_fast, p_fast / p_slow, f1, f2)
        a1, b1, a2, b2 = self.rm["a1"], self.rm["b1"], self.rm["a2"], self.rm["b2"]

        # 1) Forward signal matching Roman (scale = +1), shuffled rows to check chronological sort.
        m_fwd = make_synthetic_lc(t, f1, f2, a1, b1, a2, b2)
        perm = rng.permutation(t.size)
        row_fwd = verify.analyze_star("LMC", "SYN-FWD", meta, t[perm], m_fwd[perm], t.size, b1, b2)
        self.assertEqual(row_fwd["status"], "ok")
        self.assertAlmostEqual(row_fwd["D"], 1.0, places=9)
        self.assertTrue(row_fwd["D_pos"])
        self.assertAlmostEqual(row_fwd["peak_phase"], self.rm["peak_phase"], places=3)
        self.assertTrue(row_fwd["peak_ge_075"])
        self.assertTrue(row_fwd["fwd_valid"] and row_fwd["rev_valid"])
        self.assertAlmostEqual(row_fwd["fwd_coef"], 1.0, places=9)
        self.assertAlmostEqual(row_fwd["rev_coef"], 1.0, places=9)
        self.assertGreater(row_fwd["fwd_rss_gain"], 0.0)
        self.assertGreater(row_fwd["rev_rss_gain"], 0.0)
        self.assertTrue(row_fwd["both_half_coef_pos"] and row_fwd["either_half_coef_pos"])

        # 2) Reverse signal (opposite odd modulation b -> -b).
        m_rev = make_synthetic_lc(t, f1, f2, a1, -b1, a2, -b2)
        row_rev = verify.analyze_star("LMC", "SYN-REV", meta, t, m_rev, t.size, b1, b2)
        self.assertEqual(row_rev["status"], "ok")
        self.assertAlmostEqual(row_rev["D"], -1.0, places=9)
        self.assertFalse(row_rev["D_pos"])
        self.assertAlmostEqual(row_rev["peak_phase"], 0.125, places=3)
        self.assertFalse(row_rev["peak_ge_075"])
        self.assertAlmostEqual(row_rev["fwd_coef"], -1.0, places=9)
        self.assertAlmostEqual(row_rev["rev_coef"], -1.0, places=9)
        # For scale=-1, RSS_gain = -3 * ||P_perp pred||^2 = -3 * fwd_rss_gain(scale=+1).
        self.assertAlmostEqual(row_rev["fwd_rss_gain"], -3.0 * row_fwd["fwd_rss_gain"], places=9)
        self.assertAlmostEqual(row_rev["rev_rss_gain"], -3.0 * row_fwd["rev_rss_gain"], places=9)
        self.assertFalse(row_rev["both_half_coef_pos"] or row_rev["either_half_coef_pos"])

        # 3) Weak positive signal (scale = +0.25): coef > 0, fixed-1 RSS gain < 0 (proves no rescaling).
        m_weak = make_synthetic_lc(t, f1, f2, a1, 0.25 * b1, a2, 0.25 * b2)
        row_weak = verify.analyze_star("LMC", "SYN-WEAK", meta, t, m_weak, t.size, b1, b2)
        self.assertAlmostEqual(row_weak["fwd_coef"], 0.25, places=9)
        self.assertTrue(row_weak["fwd_coef_pos"])
        self.assertAlmostEqual(row_weak["fwd_rss_gain"], -0.5 * row_fwd["fwd_rss_gain"], places=9)
        self.assertFalse(row_weak["fwd_rss_gain_pos"])

    def test_end_to_end_cli_streaming_filters_and_rejections(self) -> None:
        rng = np.random.default_rng(7)
        a1, b1, a2, b2 = self.rm["a1"], self.rm["b1"], self.rm["a2"], self.rm["b2"]

        def lc_text(t: np.ndarray, m: np.ndarray, extra_bad: bool = False) -> str:
            lines = [f"  {ti:.5f}\t {mi:.5f}   0.015  " for ti, mi in zip(t, m)]
            if extra_bad:
                lines.extend([
                    "7100.0 0.000 0.010",      # mag == 0 -> filtered
                    "7101.0 99.000 0.010",     # mag == 99 -> filtered
                    "7102.0 99.999 0.010",     # mag >= 99 -> filtered
                    "7103.0 18.500 0.000",     # err <= 0 -> filtered
                    "7104.0 18.500 0.301",     # err > 0.3 -> filtered
                    "7105.0 nan 0.010",        # non-finite -> filtered
                ])
            return "\n".join(lines) + "\n"

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copyfile(INPUT / "frozen.csv", root / "frozen.csv")
            shutil.copyfile(INPUT / "train.csv", root / "train.csv")

            t_ok = np.sort(rng.uniform(7000.0, 9000.0, 260))
            t_short = np.sort(rng.uniform(7000.0, 9000.0, 199))
            t_rank = np.full(220, 7500.0)  # singular design matrix

            # LMC: 1-period, 3-period, out-of-ratio, forward boundary 0.76, reverse boundary 0.79 (swapped),
            # missing LC, <200 valid, rank-deficient.
            lmc_cat = [
                make_catalog_line("LMC-1P", 0.080),
                make_catalog_line("LMC-3P", 0.080, 0.062, 0.050),
                make_catalog_line("LMC-LO", 0.100, 0.075),
                make_catalog_line("LMC-HI", 0.100, 0.080),
                make_catalog_line("LMC-FWD", 0.2500, 0.1900),
                make_catalog_line("LMC-REV", 0.1975, 0.2500),
                make_catalog_line("LMC-MISS", 0.100, 0.077),
                make_catalog_line("LMC-SHORT", 0.100, 0.077),
                make_catalog_line("LMC-RANK", 0.100, 0.077),
            ]
            (root / "LMC.dat").write_text("\n".join(lmc_cat) + "\n", encoding="utf-8")
            m_lmc_fwd = make_synthetic_lc(t_ok, 4.0, 1.0 / 0.1900, a1, b1, a2, b2)
            m_lmc_rev = make_synthetic_lc(t_ok, 4.0, 1.0 / 0.1975, a1, -b1, a2, -b2)
            write_tar_gz(root / "LMC.tar.gz", {
                "phot/V/LMC-FWD.dat": "bad v-band ignored\n",
                "./phot/I/LMC-FWD.dat": lc_text(t_ok, m_lmc_fwd, extra_bad=True),
                "lmc/phot/I/LMC-REV.dat": lc_text(t_ok, m_lmc_rev),
                "phot/I/LMC-SHORT.dat": lc_text(t_short, np.full_like(t_short, 18.5), extra_bad=True),
                "phot/I/LMC-RANK.dat": lc_text(t_rank, np.full_like(t_rank, 18.5)),
            })

            # SMC: one clean forward star + one symlink-only missing star.
            smc_cat = [
                make_catalog_line("SMC-FWD", 0.090, 0.070),
                make_catalog_line("SYMLINK-STAR", 0.090, 0.070),
            ]
            (root / "SMC.dat").write_text("\n".join(smc_cat) + "\n", encoding="utf-8")
            m_smc_fwd = make_synthetic_lc(t_ok, 1.0 / 0.090, 1.0 / 0.070, a1, b1, a2, b2)
            write_tar_gz(root / "SMC.tar.gz", {"phot/I/SMC-FWD.dat": lc_text(t_ok, m_smc_fwd)})

            out_dir = root / "results"
            proc = subprocess.run(
                [sys.executable, "-u", str(HERE / "verify.py"), "--data-dir", str(root), "--out-dir", str(out_dir)],
                capture_output=True, text=True, check=True,
            )
            self.assertIn("Roman mean_AB:", proc.stdout)
            self.assertFalse((root / "phot").exists(), "Tarball must not be extracted to disk.")

            summary = json.loads((out_dir / "summary.json").read_text(encoding="utf-8"))
            lmc_c = summary["fields"]["LMC"]["counts"]
            self.assertEqual(lmc_c["catalog_rows"], 9)
            self.assertEqual(lmc_c["exact_two_period"], 7)
            self.assertEqual(lmc_c["ratio_selected"], 5)
            self.assertEqual(lmc_c["rejected_missing_lc"], 1)
            self.assertEqual(lmc_c["rejected_lt_200"], 1)
            self.assertEqual(lmc_c["rejected_rank"], 1)
            self.assertEqual(lmc_c["analyzed"], 2)
            self.assertEqual(summary["fields"]["LMC"]["full"]["d_pos_count"], 1)
            self.assertEqual(summary["fields"]["LMC"]["full"]["peak_ge_075_count"], 1)
            self.assertEqual(summary["fields"]["LMC"]["half_pair"]["both_coef_pos_count"], 1)
            self.assertEqual(summary["fields"]["LMC"]["half_pair"]["either_coef_pos_count"], 1)

            smc_c = summary["fields"]["SMC"]["counts"]
            self.assertEqual(smc_c["ratio_selected"], 2)
            self.assertEqual(smc_c["rejected_missing_lc"], 1)  # symlink ignored!
            self.assertEqual(smc_c["analyzed"], 1)
            self.assertEqual(summary["fields"]["SMC"]["full"]["d_pos_count"], 1)
            self.assertGreater(summary["fields"]["SMC"]["half_forward"]["rss_gain_total"], 0.0)
            self.assertGreater(summary["fields"]["SMC"]["half_reverse"]["rss_gain_total"], 0.0)

            with (out_dir / "per_star.csv").open("r", encoding="utf-8", newline="") as fh:
                csv_rows = list(csv.DictReader(fh))
            self.assertEqual(len(csv_rows), 7)
            by_id = {r["star_id"]: r for r in csv_rows}
            self.assertEqual(by_id["LMC-FWD"]["n_raw"], "266")
            self.assertEqual(by_id["LMC-FWD"]["n_valid"], "260")
            self.assertEqual(by_id["LMC-MISS"]["status"], "rejected_missing_lc")
            self.assertEqual(by_id["LMC-SHORT"]["status"], "rejected_lt_200")
            self.assertEqual(by_id["LMC-RANK"]["status"], "rejected_rank")
            self.assertEqual(by_id["SYMLINK-STAR"]["status"], "rejected_missing_lc")

    def test_no_clipping_and_half_split_rank_guard(self) -> None:
        rng = np.random.default_rng(99)
        t1 = np.sort(rng.uniform(7000.0, 7500.0, 120))
        t2 = np.full(120, 8000.0)  # Second half collapses to 1 timestamp -> half-split rank failure.
        t = np.concatenate([t1, t2])
        p_slow, p_fast = 0.080, 0.062
        f1, f2 = 1.0 / p_slow, 1.0 / p_fast
        m = make_synthetic_lc(t, f1, f2, self.rm["a1"], self.rm["b1"], self.rm["a2"], self.rm["b2"])
        # Inject an extreme valid magnitude outlier (err <= 0.3, 0 < m < 99); must NOT be clipped.
        m_out = m.copy()
        m_out[5] = 15.0
        row = verify.analyze_star("LMC", "HALF-RANK", (p_slow, p_fast, p_fast / p_slow, f1, f2), t, m_out, t.size, self.rm["b1"], self.rm["b2"])
        self.assertEqual(row["status"], "ok")
        self.assertEqual(row["n_valid"], 240)
        self.assertFalse(row["fwd_valid"])
        self.assertFalse(row["rev_valid"])
        self.assertEqual(row["fwd_phase_rank"], 26)
        self.assertLess(row["fwd_base_rank"], 24)
        self.assertLess(row["rev_phase_rank"], 26)
        self.assertNotIn("both_half_coef_pos", row)


if __name__ == "__main__":
    unittest.main()
