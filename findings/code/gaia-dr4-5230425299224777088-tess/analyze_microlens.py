#!/usr/bin/env python3
"""
Independent multi-sector NASA TESS FFI recovery, pixel-level localization,
Sector 10 & 11 control-star vetting, Sector 37 & 38 same-CCD baseline checks,
and 30-min/6-hr anomaly audit of GaiaDR4-ULENS-0008
(Gaia DR4 5230425299224777088 = TIC 344815534 = 2MASS J10273478-7142034).

Self-contained: queries ESA Gaia DR4 TAP and NASA MAST TESSCut API directly,
parses FITS binary tables with pure Python + NumPy, and reproduces all key
measurements reported in findings/gaia-dr4-5230425299224777088-tess.md.
"""

import csv
import io
import math
import zipfile
import numpy as np
import requests

SID = "5230425299224777088"
TIC = "344815534"
RA = 156.89488879
DEC = -71.70095824

GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
TESSCUT = "https://mast.stsci.edu/tesscut/api/v0.1/astrocut"


def read_fits_hdus(raw_bytes):
    pos = 0
    hdus = []
    while pos < len(raw_bytes):
        cards = []
        while True:
            block = raw_bytes[pos : pos + 2880]
            pos += 2880
            for i in range(0, 2880, 80):
                c = block[i : i + 80].decode("ascii", errors="ignore")
                cards.append(c)
                if c.startswith("END     "):
                    break
            if any(c.startswith("END     ") for c in cards[-36:]):
                break
        hdr = {}
        for c in cards:
            if "=" in c[:10]:
                k = c[:8].strip()
                v = c[10:].split("/")[0].strip().strip("'")
                hdr[k] = v
        naxis = int(hdr.get("NAXIS", 0))
        bitpix = int(hdr.get("BITPIX", 8))
        pcount = int(hdr.get("PCOUNT", 0))
        gcount = int(hdr.get("GCOUNT", 1))
        if naxis == 0:
            data_bytes = 0
        else:
            sz = 1
            for ax in range(1, naxis + 1):
                sz *= int(hdr.get(f"NAXIS{ax}", 0))
            data_bytes = abs(bitpix) // 8 * gcount * (pcount + sz)
        data = raw_bytes[pos : pos + data_bytes]
        rem = data_bytes % 2880
        pos += data_bytes + ((2880 - rem) if rem else 0)
        hdus.append((hdr, data))
    return hdus


def fetch_tesscut(ra, dec, sector, size=7):
    r = requests.get(
        TESSCUT,
        params={"ra": ra, "dec": dec, "y": size, "x": size, "sector": sector},
        timeout=60,
    )
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content), "r") as zf:
        fname = [n for n in zf.namelist() if n.endswith(".fits")][0]
        raw = zf.read(fname)
    hdus = read_fits_hdus(raw)
    hdr, data = hdus[1]
    wcs = hdus[2][0]
    tfields = int(hdr["TFIELDS"])
    nrows = int(hdr["NAXIS2"])
    rowlen = int(hdr["NAXIS1"])
    tmap = {
        "D": (">f8", 8), "E": (">f4", 4), "J": (">i4", 4),
        "I": (">i2", 2), "K": (">i8", 8), "B": ("u1", 1),
        "L": ("u1", 1), "A": ("S1", 1),
    }
    cols, off = [], 0
    for i in range(1, tfields + 1):
        name = hdr[f"TTYPE{i}"].strip()
        form = hdr[f"TFORM{i}"].strip()
        tc = form[-1]
        rep = int(form[:-1]) if len(form) > 1 else 1
        dt, sz = tmap[tc]
        cols.append((name, off, rep, dt, sz))
        off += rep * sz
    out = {}
    for name, o, rep, dt, sz in cols:
        if name in ("TIME", "FLUX", "FLUX_ERR", "QUALITY"):
            arr = np.empty((nrows, rep), dtype=dt)
            for idx in range(nrows):
                arr[idx] = np.frombuffer(data, dtype=dt, count=rep, offset=idx * rowlen + o)
            if rep == 1:
                arr = arr[:, 0]
            elif rep == size * size:
                arr = arr.reshape((nrows, size, size))
            out[name] = arr.astype(np.float64)
    return out, wcs


def sky_to_pix(ra_deg, dec_deg, w):
    ra0, dec0 = math.radians(float(w["CRVAL1"])), math.radians(float(w["CRVAL2"]))
    ra, dec = math.radians(ra_deg), math.radians(dec_deg)
    cos_c = math.sin(dec0) * math.sin(dec) + math.cos(dec0) * math.cos(dec) * math.cos(ra - ra0)
    xi = math.degrees(math.cos(dec) * math.sin(ra - ra0) / cos_c)
    eta = math.degrees((math.cos(dec0) * math.sin(dec) - math.sin(dec0) * math.cos(dec) * math.cos(ra - ra0)) / cos_c)
    cd11 = float(w["PC1_1"]) * float(w["CDELT1"])
    cd12 = float(w["PC1_2"]) * float(w["CDELT1"])
    cd21 = float(w["PC2_1"]) * float(w["CDELT2"])
    cd22 = float(w["PC2_2"]) * float(w["CDELT2"])
    det = cd11 * cd22 - cd12 * cd21
    dx = (cd22 * xi - cd12 * eta) / det
    dy = (-cd21 * xi + cd11 * eta) / det
    return float(w["CRPIX1"]) - 1.0 + dx, float(w["CRPIX2"]) - 1.0 + dy


def pacz_A(bjd, t0, tE, u0):
    u = np.sqrt(u0**2 + ((bjd - t0) / tE) ** 2)
    return (u**2 + 2.0) / (u * np.sqrt(u**2 + 4.0))


def clean_cube(d, size=7):
    t = d["TIME"] + 2457000.0
    fl = d["FLUX"]
    qf = d["QUALITY"].astype(int)
    good = np.isfinite(t) & np.all(np.isfinite(fl), axis=(1, 2)) & (qf == 0)
    t, fl = t[good], fl[good]
    bg = np.percentile(fl.reshape(len(t), size * size), 20, axis=1)
    clean = bg < np.median(bg) + 25.0
    return t[clean], fl[clean] - bg[clean, None, None], bg[clean]


def anomaly_stats(t, f, A):
    X = np.vstack([np.ones_like(A), A - 1.0]).T
    beta, _, _, _ = np.linalg.lstsq(X, f, rcond=None)
    resid = (f - X @ beta) / (beta[1] * A) * 100.0
    box6 = np.convolve(resid, np.ones(12) / 12.0, mode="valid")
    return beta, float(np.std(resid)), float(np.std(box6)), float(np.max(np.abs(box6)))


def main():
    print(f"=== Gaia DR4 {SID} (GaiaDR4-ULENS-0008) / TIC {TIC} ===")
    q_ml = f"SELECT paczynski0_g0, paczynski0_u0, paczynski0_te, paczynski0_tmax FROM gaiadr4.vari_microlensing WHERE source_id = {SID}"
    ml = list(csv.DictReader(io.StringIO(requests.get(
        GAIA_TAP, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q_ml}, timeout=30
    ).text)))[0]
    t0_p0 = float(ml["paczynski0_tmax"]) + 2455197.5
    tE_p0 = float(ml["paczynski0_te"])
    u0_p0 = float(ml["paczynski0_u0"])
    print(f"Fiducial Gaia DR4 paczynski0: t0={t0_p0:.4f}, tE={tE_p0:.2f} d, u0={u0_p0:.4f}")

    for sec in (10, 11, 12, 37, 38):
        d, wcs = fetch_tesscut(RA, DEC, sec, size=7)
        tx, ty = sky_to_pix(RA, DEC, wcs)
        tc, flc, _ = clean_cube(d, size=7)
        f1 = flc[:, 3, 3]
        f4 = flc[:, 3, 3] + flc[:, 3, 4] + flc[:, 4, 3] + flc[:, 2, 3]
        k = 30 if sec < 30 else 90
        d1 = float(np.median(f1[:k]) - np.median(f1[-k:]))
        d4 = float(np.median(f4[:k]) - np.median(f4[-k:]))
        A = pacz_A(tc, t0_p0, tE_p0, u0_p0)
        r4 = float(np.corrcoef(f4, A)[0, 1]) if sec in (10, 11, 12) else float("nan")
        print(f"Sector {sec:2d} (N_clean={len(tc):4d}, WCS=({tx:.2f},{ty:.2f})): "
              f"f(3,3) med={np.median(f1):6.1f} dF={d1:+6.1f} | "
              f"f4 med={np.median(f4):6.1f} dF={d4:+6.1f} ({d4/np.median(f4)*100:+.2f}%) | r(Pacz0)={r4:+.4f}")
        if sec in (10, 11):
            beta, rms30, rms6, max6 = anomaly_stats(tc, f4, A)
            print(f"  S{sec} anomaly audit (Pacz0): F_base={beta[0]:.1f}, F_src={beta[1]:.1f} (fs={beta[1]/beta[0]:.3f}) | "
                  f"30m_RMS={rms30:.2f}%, 6h_RMS={rms6:.2f}%, max|6h|={max6:.2f}%")
        if sec == 10:
            diff = np.median(flc[tc < 2458574.0], axis=0) - np.median(flc[tc > 2458591.0], axis=0)
            sub = np.maximum(diff[2:5, 2:5], 0.0)
            ys, xs = np.mgrid[2:5, 2:5]
            cx = float(np.sum(xs * sub) / np.sum(sub))
            cy = float(np.sum(ys * sub) / np.sum(sub))
            quiet = np.concatenate([diff[0:2, :].ravel(), diff[2:, 0:2].ravel()])
            snr = float(diff[3, 3] / np.std(quiet))
            print(f"  S10 Diff-Image: centroid=({cx:.3f},{cy:.3f}), offset={math.hypot(cx-tx, cy-ty):.3f} px, "
                  f"peak(3,3)={diff[3,3]:+.2f} e-/s (SNR={snr:.1f} sigma)")

    print("\n=== NEARBY ISOLATED CONTROL STARS (Sectors 10 & 11) ===")
    q_ctrl = f"""
    SELECT TOP 5 source_id, ra, dec, phot_g_mean_mag,
           DISTANCE(POINT(ra, dec), POINT({RA}, {DEC}))*60.0 AS sep_arcmin
    FROM gaiadr4.gaia_source
    WHERE CONTAINS(POINT(ra, dec), CIRCLE({RA}, {DEC}, 0.25)) = 1
      AND phot_g_mean_mag BETWEEN 13.7 AND 14.8
      AND DISTANCE(POINT(ra, dec), POINT({RA}, {DEC}))*60.0 > 3.0
      AND ruwe < 1.15
    ORDER BY sep_arcmin ASC
    """
    cands = list(csv.DictReader(io.StringIO(requests.get(
        GAIA_TAP, params={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q_ctrl}, timeout=30
    ).text)))
    for sec in (10, 11):
        print(f"--- Sector {sec} controls ---")
        for c in cands:
            dc, _ = fetch_tesscut(float(c["ra"]), float(c["dec"]), sec, size=5)
            tc, flc, _ = clean_cube(dc, size=5)
            f3 = np.sum(flc[:, 1:4, 1:4], axis=(1, 2))
            df3 = float(np.median(f3[:30]) - np.median(f3[-30:]))
            r3 = float(np.corrcoef(f3, pacz_A(tc, t0_p0, tE_p0, u0_p0))[0, 1])
            print(f"  sid={c['source_id']} G={float(c['phot_g_mean_mag']):.2f} sep={float(c['sep_arcmin']):.1f}': "
                  f"dF={df3:+6.1f} ({df3/np.median(f3)*100:+.2f}%) r(Pacz0)={r3:+.3f}")


if __name__ == "__main__":
    main()
