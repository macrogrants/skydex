"""Pure-stdlib verification of N1 single-exposure photometry table (JWST/NIRCam GO 10790)."""
import csv
import math
from pathlib import Path

DATA = Path(__file__).resolve().parent


def main():
    with (DATA / "exposures.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))

    assert len(rows) == 16, f"Expected 16 exposures, got {len(rows)}"
    by_vf = {}
    fwhms = {}
    dets = {}

    for r in rows:
        flux = float(r["flux"])
        err = float(r["err"])
        ab = float(r["AB"])
        sn = float(r["sn"])
        fwhm = float(r["fwhm"])
        xdet = float(r["xdet"])
        ydet = float(r["ydet"])
        assert abs((31.4 - 2.5 * math.log10(flux)) - ab) < 1e-9, r["exposure"]
        assert abs((flux / err) - sn) < 1e-9, r["exposure"]
        assert 5.5 < sn < 22.0, f"Unexpected S/N {sn} in {r['exposure']}"

        filt = r["filt"]
        day = r["mid"][:10]
        by_vf.setdefault((filt, day), []).append(r)
        fwhms.setdefault(filt, []).append(fwhm)
        dets.setdefault(r["det"], []).append((xdet, ydet))

    assert sorted(by_vf.keys()) == [
        ("F200W", "2026-11-07"),
        ("F200W", "2026-11-13"),
        ("F356W", "2026-11-13"),
        ("F444W", "2026-11-07"),
    ]
    assert sorted(dets.keys()) == ["NRCB2", "NRCB4", "NRCBLONG"]

    print("=== JWST/NIRCam N1 Single-Exposure Verification ===")
    print(f"Total exposures: {len(rows)} across detectors {sorted(dets.keys())}")
    for (filt, day), grp in sorted(by_vf.items()):
        assert len(grp) == 4
        clean = [r for r in grp if "DO_NOT_USE" not in r["flags"]]
        ws = [1.0 / (float(r["err"]) ** 2) for r in clean]
        wsum = sum(ws)
        mu = sum(float(r["flux"]) * w for r, w in zip(clean, ws)) / wsum
        sig = wsum ** -0.5
        chi2 = sum(((float(r["flux"]) - mu) / float(r["err"])) ** 2 for r in clean)
        ab_mu = 31.4 - 2.5 * math.log10(mu)
        ab_sig = 1.0857362047581294 * sig / mu
        mjd_mean = sum(float(r["mjd"]) for r in clean) / len(clean)
        excl = len(grp) - len(clean)
        print(
            f"{filt} {day} (MJD {mjd_mean:.4f}, n={len(clean)} clean, {excl} flagged): "
            f"total={mu:.1f} +/- {sig:.1f} nJy (AB {ab_mu:.2f} +/- {ab_sig:.2f}), chi2={chi2:.1f}/{len(clean)-1}"
        )

    for filt, vals in sorted(fwhms.items()):
        print(f"FWHM {filt}: {min(vals):.3f}..{max(vals):.3f} arcsec")

    for det, pts in sorted(dets.items()):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        span = max(math.hypot(a[0] - b[0], a[1] - b[1]) for a in pts for b in pts)
        print(f"Detector {det} (n={len(pts)}): x={min(xs):.1f}..{max(xs):.1f}, y={min(ys):.1f}..{max(ys):.1f}, max sep={span:.1f} px")

    drop_pct = (1.0 - 100.0 / 112.0) * 100.0
    print(f"Difference-photometry F200W decline: 112 -> 100 nJy ({drop_pct:.1f}% over 6.85 d)")
    print("ALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
