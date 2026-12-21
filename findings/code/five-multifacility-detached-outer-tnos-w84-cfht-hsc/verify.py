#!/usr/bin/env python3
"""
Zero-dependency pure-stdlib 10-body (Sun + 8 planets + Pluto) N-body verifier
for five-multifacility-detached-outer-tnos-w84-cfht-hsc
(2025 ND190, 2025 NX551, 2025 LL3, 2025 NL563, 2026 GO131).

Run (both normal and -O optimized modes enforce all checks):
    python3 -I -W error findings/code/five-multifacility-detached-outer-tnos-w84-cfht-hsc/verify.py
    python3 -O -I -W error findings/code/five-multifacility-detached-outer-tnos-w84-cfht-hsc/verify.py
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import re
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent
GM_SUN = 2.959122082855911e-4  # AU^3 / day^2
INV_MASSES_10 = (
    1.0,
    1.0 / 6023600.0,
    1.0 / 408523.71,
    1.0 / 328900.56,
    1.0 / 3098708.0,
    1.0 / 1047.3486,
    1.0 / 3497.898,
    1.0 / 22902.98,
    1.0 / 19412.24,
    1.0 / 1.35e8,  # Pluto-Charon
)
GM10 = tuple(GM_SUN * x for x in INV_MASSES_10)
MU_SSB_10 = sum(GM10)
C_AU_DAY = 173.14463267424034
OBL_J2000 = math.radians(23.43929111111111)
COS_EPS = math.cos(OBL_J2000)
SIN_EPS = math.sin(OBL_J2000)

# 4th-order Yoshida symplectic coefficients
_W1 = 1.0 / (2.0 - 2.0 ** (1.0 / 3.0))
_W0 = -(2.0 ** (1.0 / 3.0)) * _W1
_CY = (0.5 * _W1, 0.5 * (_W0 + _W1), 0.5 * (_W0 + _W1), 0.5 * _W1)
_DY = (_W1, _W0, _W1)

BAND_TO_V = {
    "V": 0.0, "v": 0.0, "G": 0.05, "w": 0.10, "W": 0.10,
    "r": 0.28, "R": 0.35, "Lr": 0.28,
    "g": -0.52, "Lg": -0.52, "B": -0.95,
    "i": 0.62, "I": 0.72, "Li": 0.62,
    "z": 0.82, "Lz": 0.82, "y": 0.90, "Ly": 0.90,
}

PSV_SPECS = [
    ("2025 ND190", "W84", "decam_new", "2025_ND190_W84.psv", 5, {"i", "r"}),
    ("2025 NX551", "W84", "decam_new", "2025_NX551_W84.psv", 4, {"V"}),
    ("2025 LL3",   "W84", "decam_new", "2025_LL3_W84.psv",   2, {"i", "r"}),
    ("2025 NL563", "W84", "decam_new", "2025_NL563_W84.psv", 1, {"i"}),
    ("2025 NL563", "568", "cfht_new",  "2025_NL563_568.psv", 1, {"w"}),
    ("2026 GO131", "W84", "decam_new", "2026_GO131_W84.psv", 2, {"r"}),
]


def check(cond: bool, msg: str) -> None:
    if not cond:
        raise RuntimeError(f"VERIFICATION FAILED: {msg}")


def approx(actual: float, expected: float, tol: float, label: str) -> None:
    if abs(actual - expected) > tol:
        raise RuntimeError(
            f"VERIFICATION FAILED: {label}: actual={actual:.8g}, expected={expected:.8g} "
            f"(diff={abs(actual - expected):.3g} > tol={tol:.3g})"
        )


def _yoshida_step(r: list[list[float]], v: list[list[float]], h: float) -> None:
    for s in range(3):
        c = _CY[s] * h
        for i in range(10):
            r[i][0] += c * v[i][0]
            r[i][1] += c * v[i][1]
            r[i][2] += c * v[i][2]
        dh = _DY[s] * h
        for i in range(10):
            ri0, ri1, ri2 = r[i]
            for j in range(i + 1, 10):
                dx = r[j][0] - ri0
                dy = r[j][1] - ri1
                dz = r[j][2] - ri2
                d2 = dx * dx + dy * dy + dz * dz
                inv3 = dh / (d2 * math.sqrt(d2))
                gj = GM10[j] * inv3
                gi = GM10[i] * inv3
                v[i][0] += gj * dx
                v[i][1] += gj * dy
                v[i][2] += gj * dz
                v[j][0] -= gi * dx
                v[j][1] -= gi * dy
                v[j][2] -= gi * dz
    c = _CY[3] * h
    for i in range(10):
        r[i][0] += c * v[i][0]
        r[i][1] += c * v[i][1]
        r[i][2] += c * v[i][2]


def build_10body_ephemeris(
    r_init: list[list[float]], v_init: list[list[float]], t_ref: float
) -> tuple[float, float, list[list[list[float]]]]:
    """Integrate Sun + 8 planets + Pluto backward & forward from t_ref (MJD 57388.5 -> 56588.5..61588.5 TDB)."""
    h = 2.0
    n_bwd = 400   # 800 days back to MJD 56588.5 (2013-10-23, covering 2015-03-28 W84 2026 GO131)
    n_fwd = 2100  # 4200 days forward to MJD 61588.5 (2027-07-02, covering 2026 X05)

    rb = [x[:] for x in r_init]
    vb = [x[:] for x in v_init]
    bwd_pts: list[list[list[float]]] = []
    for _ in range(n_bwd):
        _yoshida_step(rb, vb, -h)
        bwd_pts.append([x[:] for x in rb])
    bwd_pts.reverse()

    rf = [x[:] for x in r_init]
    vf = [x[:] for x in v_init]
    fwd_pts: list[list[list[float]]] = [[x[:] for x in rf]]
    for _ in range(n_fwd):
        _yoshida_step(rf, vf, h)
        fwd_pts.append([x[:] for x in rf])

    t_start = t_ref - n_bwd * h
    return t_start, h, bwd_pts + fwd_pts


class TenBodyPropagator:
    def __init__(self, t_start: float, h: float, ephem: list[list[list[float]]]) -> None:
        self.t_start = t_start
        self.h = h
        self.ephem = ephem
        self.n_pts = len(ephem)

    def _accel(self, t: float, rx: float, ry: float, rz: float) -> tuple[float, float, float]:
        u_f = (t - self.t_start) / self.h
        i = max(1, min(self.n_pts - 3, int(math.floor(u_f))))
        u = u_f - i
        w0 = -u * (u - 1.0) * (u - 2.0) / 6.0
        w1 = (u + 1.0) * (u - 1.0) * (u - 2.0) / 2.0
        w2 = -(u + 1.0) * u * (u - 2.0) / 2.0
        w3 = (u + 1.0) * u * (u - 1.0) / 6.0
        p0, p1, p2, p3 = self.ephem[i - 1], self.ephem[i], self.ephem[i + 1], self.ephem[i + 2]
        ax = ay = az = 0.0
        for b in range(10):
            bx = w0 * p0[b][0] + w1 * p1[b][0] + w2 * p2[b][0] + w3 * p3[b][0]
            by = w0 * p0[b][1] + w1 * p1[b][1] + w2 * p2[b][1] + w3 * p3[b][1]
            bz = w0 * p0[b][2] + w1 * p1[b][2] + w2 * p2[b][2] + w3 * p3[b][2]
            dx, dy, dz = rx - bx, ry - by, rz - bz
            d2 = dx * dx + dy * dy + dz * dz
            fac = -GM10[b] / (d2 * math.sqrt(d2))
            ax += fac * dx
            ay += fac * dy
            az += fac * dz
        return ax, ay, az

    def rk4_step_to(self, st6: list[float], t_from: float, t_to: float, max_step: float = 16.0) -> list[float]:
        dt_tot = t_to - t_from
        if abs(dt_tot) < 1e-12:
            return list(st6)
        n = max(1, int(math.ceil(abs(dt_tot) / max_step)))
        dt = dt_tot / n
        rx, ry, rz, vx, vy, vz = st6
        t = t_from
        for _ in range(n):
            ax1, ay1, az1 = self._accel(t, rx, ry, rz)
            h2 = 0.5 * dt
            rx2, ry2, rz2 = rx + h2 * vx, ry + h2 * vy, rz + h2 * vz
            vx2, vy2, vz2 = vx + h2 * ax1, vy + h2 * ay1, vz + h2 * az1
            ax2, ay2, az2 = self._accel(t + h2, rx2, ry2, rz2)
            rx3, ry3, rz3 = rx + h2 * vx2, ry + h2 * vy2, rz + h2 * vz2
            vx3, vy3, vz3 = vx + h2 * ax2, vy + h2 * ay2, vz + h2 * az2
            ax3, ay3, az3 = self._accel(t + h2, rx3, ry3, rz3)
            rx4, ry4, rz4 = rx + dt * vx3, ry + dt * vy3, rz + dt * vz3
            vx4, vy4, vz4 = vx + dt * ax3, vy + dt * ay3, vz + dt * az3
            ax4, ay4, az4 = self._accel(t + dt, rx4, ry4, rz4)
            c6 = dt / 6.0
            rx += c6 * (vx + 2.0 * vx2 + 2.0 * vx3 + vx4)
            ry += c6 * (vy + 2.0 * vy2 + 2.0 * vy3 + vy4)
            rz += c6 * (vz + 2.0 * vz2 + 2.0 * vz3 + vz4)
            vx += c6 * (ax1 + 2.0 * ax2 + 2.0 * ax3 + ax4)
            vy += c6 * (ay1 + 2.0 * ay2 + 2.0 * ay3 + ay4)
            vz += c6 * (az1 + 2.0 * az2 + 2.0 * az3 + az4)
            t += dt
        return [rx, ry, rz, vx, vy, vz]

    def predict_sorted(
        self, st6: list[float], t_ep: float, t_tdbs: list[float], obs_pos: list[tuple[float, float, float]]
    ) -> list[tuple[float, float]]:
        n = len(t_tdbs)
        states: list[list[float]] = [[]] * n
        bwd = [i for i in range(n) if t_tdbs[i] < t_ep][::-1]
        fwd = [i for i in range(n) if t_tdbs[i] >= t_ep]
        cur_s, cur_t = list(st6), t_ep
        for i in bwd:
            cur_s = self.rk4_step_to(cur_s, cur_t, t_tdbs[i])
            cur_t = t_tdbs[i]
            states[i] = cur_s
        cur_s, cur_t = list(st6), t_ep
        for i in fwd:
            cur_s = self.rk4_step_to(cur_s, cur_t, t_tdbs[i])
            cur_t = t_tdbs[i]
            states[i] = cur_s

        preds: list[tuple[float, float]] = []
        for i in range(n):
            ox, oy, oz = obs_pos[i]
            s = states[i]
            t_cur = t_tdbs[i]
            tau = math.sqrt((s[0] - ox) ** 2 + (s[1] - oy) ** 2 + (s[2] - oz) ** 2) / C_AU_DAY
            se = self.rk4_step_to(s, t_cur, t_cur - tau, max_step=1.0)
            tau2 = math.sqrt((se[0] - ox) ** 2 + (se[1] - oy) ** 2 + (se[2] - oz) ** 2) / C_AU_DAY
            se = self.rk4_step_to(se, t_cur - tau, t_cur - tau2, max_step=1.0)
            vx, vy, vz = se[0] - ox, se[1] - oy, se[2] - oz
            dl = math.sqrt(vx * vx + vy * vy + vz * vz)
            ra = math.degrees(math.atan2(vy, vx)) % 360.0
            dec = math.degrees(math.asin(max(-1.0, min(1.0, vz / dl))))
            preds.append((ra, dec))
        return preds


def solve_linear_6x6(a_mat: list[list[float]], b_vec: list[float]) -> list[float]:
    n = 6
    m = [row[:] + [b_vec[i]] for i, row in enumerate(a_mat)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(m[r][col]))
        m[col], m[piv] = m[piv], m[col]
        diag = m[col][col]
        if abs(diag) < 1e-20:
            raise ValueError("Singular 6x6 normal matrix")
        for c in range(col, n + 1):
            m[col][c] /= diag
        for r in range(n):
            if r == col:
                continue
            fac = m[r][col]
            for c in range(col, n + 1):
                m[r][c] -= fac * m[col][c]
    return [m[i][n] for i in range(n)]


def lm_fit_stdlib(
    prop: TenBodyPropagator,
    st_init: list[float],
    t_ep: float,
    t_tdbs: list[float],
    obs_pos: list[tuple[float, float, float]],
    ras: list[float],
    decs: list[float],
    sigs: list[float],
    max_iter: int = 25,
) -> list[float]:
    cosds = [math.cos(math.radians(d)) for d in decs]
    eps = (1e-6, 1e-6, 1e-6, 1e-9, 1e-9, 1e-9)

    def resid(st: list[float]) -> list[float]:
        preds = prop.predict_sorted(st, t_ep, t_tdbs, obs_pos)
        out: list[float] = []
        for i, (rp, dp) in enumerate(preds):
            inv_s = 1.0 / sigs[i]
            out.append((((ras[i] - rp + 180.0) % 360.0) - 180.0) * cosds[i] * 3600.0 * inv_s)
            out.append((decs[i] - dp) * 3600.0 * inv_s)
        return out

    st = list(st_init)
    r = resid(st)
    cost = sum(x * x for x in r)
    lam = 1e-6
    for _ in range(max_iter):
        jac_cols: list[list[float]] = []
        for k in range(6):
            sp = list(st)
            sp[k] += eps[k]
            rp = resid(sp)
            jac_cols.append([(rp[m] - r[m]) / eps[k] for m in range(len(r))])
        jtj = [[sum(jac_cols[i][m] * jac_cols[j][m] for m in range(len(r))) for j in range(6)] for i in range(6)]
        jtr = [-sum(jac_cols[i][m] * r[m] for m in range(len(r))) for i in range(6)]
        accepted = False
        for _ in range(8):
            a_d = [[jtj[i][j] + (lam * max(jtj[i][i], 1e-12) if i == j else 0.0) for j in range(6)] for i in range(6)]
            try:
                step = solve_linear_6x6(a_d, jtr)
            except ValueError:
                lam *= 10.0
                continue
            cand = [st[k] + step[k] for k in range(6)]
            rc = resid(cand)
            cc = sum(x * x for x in rc)
            if cc < cost:
                st, r, cost = cand, rc, cc
                lam = max(lam * 0.3, 1e-12)
                accepted = True
                if max(abs(step[k]) / eps[k] for k in range(6)) < 1e-4:
                    return st
                break
            lam *= 10.0
        if not accepted:
            break
    return st


def state_to_bary_elements(st6: list[float]) -> dict[str, float]:
    rx, ry, rz, vx, vy, vz = st6
    r = (rx, ry * COS_EPS + rz * SIN_EPS, -ry * SIN_EPS + rz * COS_EPS)
    v = (vx, vy * COS_EPS + vz * SIN_EPS, -vy * SIN_EPS + vz * COS_EPS)
    rmag = math.sqrt(r[0] ** 2 + r[1] ** 2 + r[2] ** 2)
    vmag2 = v[0] ** 2 + v[1] ** 2 + v[2] ** 2
    h = (
        r[1] * v[2] - r[2] * v[1],
        r[2] * v[0] - r[0] * v[2],
        r[0] * v[1] - r[1] * v[0],
    )
    hmag = math.sqrt(h[0] ** 2 + h[1] ** 2 + h[2] ** 2)
    a = 1.0 / (2.0 / rmag - vmag2 / MU_SSB_10)
    vxh = (
        v[1] * h[2] - v[2] * h[1],
        v[2] * h[0] - v[0] * h[2],
        v[0] * h[1] - v[1] * h[0],
    )
    evec = tuple(vxh[k] / MU_SSB_10 - r[k] / rmag for k in range(3))
    e = math.sqrt(evec[0] ** 2 + evec[1] ** 2 + evec[2] ** 2)
    inc = math.degrees(math.acos(max(-1.0, min(1.0, h[2] / hmag))))
    nvec = (-h[1], h[0], 0.0)
    nmag = math.sqrt(nvec[0] ** 2 + nvec[1] ** 2)
    node = math.degrees(math.atan2(nvec[1], nvec[0])) % 360.0
    cosw = max(-1.0, min(1.0, (nvec[0] * evec[0] + nvec[1] * evec[1]) / (nmag * e)))
    peri = math.degrees(math.acos(cosw))
    if evec[2] < 0.0:
        peri = 360.0 - peri
    cosnu = max(-1.0, min(1.0, sum(evec[k] * r[k] for k in range(3)) / (e * rmag)))
    nu = math.acos(cosnu)
    if sum(r[k] * v[k] for k in range(3)) < 0.0:
        nu = 2.0 * math.pi - nu
    e_anom = (2.0 * math.atan(math.sqrt((1.0 - e) / (1.0 + e)) * math.tan(0.5 * nu))) % (2.0 * math.pi)
    m0 = math.degrees((e_anom - e * math.sin(e_anom)) % (2.0 * math.pi))
    n_rad = math.sqrt(MU_SSB_10 / (a ** 3))
    return {
        "a": a, "e": e, "q": a * (1.0 - e), "Q": a * (1.0 + e),
        "i": inc, "node": node, "peri": peri, "M0": m0,
        "n_deg_day": math.degrees(n_rad), "period_yr": (2.0 * math.pi / n_rad) / 365.25,
    }


def verify_psv(
    desig: str,
    stn: str,
    psv_name: str,
    expected_n: int,
    allowed_bands: set[str],
    ref_rows: list[dict[str, str]],
    pix_meta: list[dict],
) -> None:
    path = HERE / psv_name
    check(path.is_file(), f"Missing ADES PSV: {psv_name}")
    raw_bytes = path.read_bytes()
    check(b"\r" not in raw_bytes, f"{psv_name}: CRLF not allowed")
    lines = raw_bytes.decode("utf-8").splitlines()
    check(bool(lines) and lines[0].strip() == "# version=2022", f"{psv_name}: missing # version=2022")

    sec = ""
    submitter: list[str] = []
    observers: list[str] = []
    measurers: list[str] = []
    comments: list[str] = []
    cols: list[str] = []
    rows: list[dict[str, str]] = []
    for ln in lines:
        if ln.startswith("# "):
            sec = ln[2:].strip()
        elif ln.startswith("! "):
            if sec == "submitter" and ln.startswith("! name "):
                submitter.append(ln[7:].strip())
            elif sec == "observers" and ln.startswith("! name "):
                observers.append(ln[7:].strip())
            elif sec == "measurers" and ln.startswith("! name "):
                measurers.append(ln[7:].strip())
            elif sec == "comment" and ln.startswith("! line "):
                c_txt = ln[7:]
                check(len(c_txt) <= 100, f"{psv_name}: comment >100 chars")
                comments.append(c_txt)
        elif "|" in ln:
            parts = [p.strip() for p in ln.split("|")]
            if not cols:
                cols = parts
            else:
                check(len(parts) == len(cols), f"{psv_name}: column count mismatch")
                rows.append(dict(zip(cols, parts)))

    check(submitter == ["N. V. Sharma"], f"{psv_name}: unexpected # submitter {submitter}")
    check(bool(observers) and len(observers) == len(set(observers)), f"{psv_name}: invalid/duplicate # observers {observers}")
    for obs_n in observers:
        check("," not in obs_n, f"{psv_name}: comma-joined observer {obs_n}")
        check(bool(re.match(r"^(?:[A-Z]\.\s+)+[A-Za-z][A-Za-z' -]*$", obs_n)), f"{psv_name}: un-initialed observer {obs_n}")
    check(measurers == ["N. V. Sharma"], f"{psv_name}: unexpected # measurers {measurers}")
    check("N. V. Sharma" not in observers, f"{psv_name}: measurer must not be in # observers")
    if psv_name == "2025_NX551_W84.psv":
        joined_c = " ".join(comments)
        check("DR10 g-band & intra-night motion vetted" in joined_c, f"{psv_name}: expected tightened DR10 g-band & motion comment")
        check("4-band" not in joined_c, f"{psv_name}: must not claim 4-band DR10 coverage at b=-11 deg")
    if psv_name == "2025_LL3_W84.psv":
        joined_c = " ".join(comments)
        check("DR10 g/i-band blank-sky vetted" in joined_c, f"{psv_name}: expected tightened DR10 g/i-band comment")
        check("4-band" not in joined_c, f"{psv_name}: must not claim 4-band DR10 coverage")
    check("logSNR" in cols, f"{psv_name}: missing logSNR column")
    check(len(rows) == expected_n == len(ref_rows) == len(pix_meta), f"{psv_name}: row count mismatch")

    for r, ref, pm in zip(rows, ref_rows, pix_meta):
        check(r["provID"] == desig and r["stn"] == stn and r["mode"] == "CCD", f"{psv_name}: row identity mismatch")
        check(r["astCat"] == "Gaia3" and r["photCat"] == "Gaia3", f"{psv_name}: catalog mismatch")
        check(r["band"] in allowed_bands and r["band"] != "VR", f"{psv_name}: band mismatch {r['band']}")
        check(r["obsTime"] == ref["utc_mid"] == pm["obsTime"] and r["obsTime"].endswith("Z"), f"{psv_name}: obsTime mismatch")
        approx(float(r["ra"]), float(ref["ra_deg"]), 1e-6, f"{psv_name} ra")
        approx(float(r["dec"]), float(ref["dec_deg"]), 1e-6, f"{psv_name} dec")
        expected_mag = f"{float(pm['mag_exact']):.2f}"
        check(r["mag"] == expected_mag == pm["mag_psv"], f"{psv_name}: mag {r['mag']} != {expected_mag}")
        if desig == "2025 LL3" and r["obsTime"].startswith("2021-09-13"):
            check(r["mag"] == "22.43", f"{psv_name}: expected 22.43 for 2025 LL3 2021-09-13, got {r['mag']}")
        if desig == "2026 GO131" and r["obsTime"].startswith("2015-03-28"):
            check(r["mag"] == "23.30", f"{psv_name}: expected 23.30 for 2026 GO131 2015-03-28, got {r['mag']}")
        snr_opt = float(pm["snr_opt"])
        expected_logsnr = math.log10(snr_opt)
        approx(float(r["logSNR"]), expected_logsnr, 0.0011, f"{psv_name} logSNR")
        m_snr = re.search(r"\bSNR=([0-9]+(?:\.[0-9]+)?)\b", r["remarks"])
        check(m_snr is not None, f"{psv_name}: missing SNR in remarks")
        approx(float(m_snr.group(1)), snr_opt, 0.0051, f"{psv_name} remarks SNR")


def verify_markdown_consistency(orbits: list[dict[str, str]]) -> None:
    md_path = HERE.parent.parent / f"{HERE.name}.md"
    if not md_path.is_file():
        return
    txt = md_path.read_text(encoding="utf-8")
    for orb in orbits:
        desig = orb["id"]
        a_4 = f"{float(orb['a_au']):.4f}"
        q_4 = f"{float(orb['q_au']):.4f}"
        i_4 = f"{float(orb['i_deg']):.4f}"
        rms_4 = f"{float(orb['rms_1d_as']):.4f}"
        check(desig in txt, f"Markdown missing {desig}")
        check(a_4 in txt, f"Markdown missing exact a={a_4} for {desig}")
        check(q_4 in txt, f"Markdown missing exact q={q_4} for {desig}")
        check(i_4 in txt, f"Markdown missing exact i={i_4} for {desig}")
        check(rms_4 in txt, f"Markdown missing exact RMS_1D={rms_4} for {desig}")


def main() -> int:
    summary = json.loads((HERE / "summary_5t52.json").read_text(encoding="utf-8"))
    with (HERE / "orbits_5t52.csv").open("r", encoding="utf-8", newline="") as fp:
        orbits = list(csv.DictReader(fp))
    with (HERE / "astrometry_5t52.csv").open("r", encoding="utf-8", newline="") as fp:
        astro = list(csv.DictReader(fp))

    check(len(orbits) == 5, f"Expected 5 orbits, got {len(orbits)}")
    check(len(astro) == 130, f"Expected 130 observations, got {len(astro)}")
    check(summary["total_objects"] == 5 and summary["total_observations"] == 130, "Summary counts mismatch")
    check(summary["total_new_pixels"] == 15 and summary["total_psv_files"] == 6, "Summary pixel/PSV counts mismatch")

    # Privacy hygiene check across companion files
    bad_path_re = re.compile(r"(?<!\w)/(?:Users|home|tmp)/[A-Za-z0-9._-]+/")
    email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
    for fp in sorted(HERE.iterdir()):
        if fp.is_file():
            txt = fp.read_text(encoding="utf-8")
            check(not bad_path_re.search(txt), f"Local path leaked in {fp.name}")
            if fp.name != "verify.py":
                check(not email_re.search(txt), f"Email leaked in {fp.name}")

    init10 = summary["init_10body_j2016_tdb"]
    t_start, h_step, ephem10 = build_10body_ephemeris(
        init10["r10_au"], init10["v10_au_d"], float(init10["t_ref_tdb"])
    )
    prop = TenBodyPropagator(t_start, h_step, ephem10)

    by_obj: dict[str, list[dict[str, str]]] = {}
    for row in astro:
        by_obj.setdefault(row["object"], []).append(row)

    for orb in orbits:
        desig = orb["id"]
        rows = by_obj[desig]
        sobj = summary["objects"][desig]
        n = len(rows)
        check(n == int(orb["n_obs_total"]) == sobj["n_obs"], f"{desig}: obs count mismatch")

        mjds = [float(r["mjd_utc"]) for r in rows]
        check(mjds == sorted(mjds), f"{desig}: observations not sorted")
        arc_days = mjds[-1] - mjds[0]
        arc_yr = arc_days / 365.25
        approx(arc_days, float(orb["arc_days"]), 1e-4, f"{desig} arc_days")
        approx(arc_yr, float(orb["arc_yr"]), 1e-5, f"{desig} arc_yr")

        t_ep = float(sobj["t_ep_tdb"])
        st6 = [float(x) for x in sobj["state6_bary_icrf"]]
        t_tdbs = [float(r["mjd_tdb"]) for r in rows]
        obs_pos = [(float(r["obs_x_au"]), float(r["obs_y_au"]), float(r["obs_z_au"])) for r in rows]
        ras = [float(r["ra_deg"]) for r in rows]
        decs = [float(r["dec_deg"]) for r in rows]
        sigs = [float(r["sig_as"]) for r in rows]

        preds = prop.predict_sorted(st6, t_ep, t_tdbs, obs_pos)
        oc_ra: list[float] = []
        oc_dec: list[float] = []
        oc_2d: list[float] = []
        new_res: list[float] = []
        max_prop_diff = 0.0
        for i, (rp, dp) in enumerate(preds):
            cosd = math.cos(math.radians(decs[i]))
            dr = (((ras[i] - rp + 180.0) % 360.0) - 180.0) * cosd * 3600.0
            dd = (decs[i] - dp) * 3600.0
            oc_ra.append(dr)
            oc_dec.append(dd)
            oc_2d.append(math.hypot(dr, dd))
            if rows[i]["source"] in ("decam_new", "cfht_new"):
                new_res.extend([dr, dd])
            max_prop_diff = max(
                max_prop_diff,
                math.hypot(dr - float(rows[i]["oc_ra_as"]), dd - float(rows[i]["oc_dec_as"])),
            )
        check(max_prop_diff < 0.008, f"{desig}: N-body mismatch {max_prop_diff:.6f}\"")

        dof = 2 * n - 6
        rms_1d = math.sqrt(sum(x * x + y * y for x, y in zip(oc_ra, oc_dec)) / (2.0 * n))
        rms_new_1d = math.sqrt(sum(x * x for x in new_res) / len(new_res))
        rms_2d = math.sqrt(sum(d * d for d in oc_2d) / n)
        max_2d = max(oc_2d)
        chi2_dof = sum((x / s) ** 2 + (y / s) ** 2 for x, y, s in zip(oc_ra, oc_dec, sigs)) / dof

        approx(rms_1d, float(orb["rms_1d_as"]), 1e-3, f"{desig} RMS_1D")
        approx(rms_new_1d, float(orb["rms_new_1d_as"]), 1.5e-3, f"{desig} new_pix RMS_1D")
        approx(rms_2d, float(orb["rms_2d_as"]), 1.5e-3, f"{desig} RMS_2D")
        approx(max_2d, float(orb["max_2d_as"]), 6e-3, f"{desig} max_2D")
        check(dof == int(orb["dof"]), f"{desig}: dof mismatch")
        approx(chi2_dof, float(orb["chi2_dof"]), 2.5e-2, f"{desig} chi2/dof")

        el = state_to_bary_elements(st6)
        for k_el, k_csv, tol in (
            ("a", "a_au", 1e-5), ("e", "e", 1e-6), ("q", "q_au", 1e-5),
            ("Q", "Q_au", 1e-4), ("i", "i_deg", 1e-5), ("node", "node_deg", 1e-4),
            ("peri", "peri_deg", 1e-4), ("M0", "M0_deg", 1e-4),
            ("n_deg_day", "n_deg_day", 1e-7), ("period_yr", "period_yr", 1e-3),
        ):
            approx(el[k_el], float(orb[k_csv]), tol, f"{desig} {k_csv}")

        # Pure-stdlib weighted LOOpO holdouts across archival oppositions
        disc_yr = int(sobj["disc_opp"])
        loopo_summary: list[str] = []
        for yr in sobj["opps"]:
            if yr == disc_yr:
                continue
            tr_idx = [i for i, r in enumerate(rows) if int(r["opp"]) != yr]
            te_idx = [i for i, r in enumerate(rows) if int(r["opp"]) == yr]
            st_lo = lm_fit_stdlib(
                prop, st6, t_ep,
                [t_tdbs[i] for i in tr_idx], [obs_pos[i] for i in tr_idx],
                [ras[i] for i in tr_idx], [decs[i] for i in tr_idx],
                [sigs[i] for i in tr_idx],
            )
            preds_te = prop.predict_sorted(
                st_lo, t_ep, [t_tdbs[i] for i in te_idx], [obs_pos[i] for i in te_idx]
            )
            seps_te = [
                math.hypot(
                    (((ras[te_idx[k]] - rp + 180.0) % 360.0) - 180.0) * math.cos(math.radians(decs[te_idx[k]])) * 3600.0,
                    (decs[te_idx[k]] - dp) * 3600.0,
                )
                for k, (rp, dp) in enumerate(preds_te)
            ]
            first_sep = seps_te[0]
            exp_first = float(sobj["cold_start_loopo"][str(yr)]["pred_2d_first_as"])
            approx(first_sep, exp_first, max(0.05, 0.08 * exp_first), f"{desig} LOOpO {yr}")
            loopo_summary.append(f"{yr}:{first_sep:.3f}\"")

        # Verify H_V photometry & p_V = 0.20..0.04 diameter bounds
        hv_disc: list[float] = []
        hv_new_list: list[float] = []
        for r in rows:
            if not r["mag"]:
                continue
            v_mag = float(r["mag"]) + BAND_TO_V.get(r["band"], 0.20)
            hv_i = v_mag - 5.0 * math.log10(max(float(r["r_bary_au"]) * float(r["delta_au"]), 1.0))
            if r["source"].startswith("mpc_"):
                hv_disc.append(hv_i)
            elif r["source"] in ("decam_new", "cfht_new"):
                hv_new_list.append(hv_i)
        hv_d = statistics.median(hv_disc)
        hv_new = statistics.median(hv_new_list)
        d_lo = 1329.0 / math.sqrt(0.20) * (10.0 ** (-0.2 * hv_d))
        d_hi = 1329.0 / math.sqrt(0.04) * (10.0 ** (-0.2 * hv_d))
        approx(hv_d, float(orb["H_V_disc"]), 1e-3, f"{desig} H_V_disc")
        approx(hv_new, float(orb["H_V_new"]), 1e-3, f"{desig} H_V_new")
        approx(d_lo, float(orb["diameter_km_p020"]), 0.2, f"{desig} D_min")
        approx(d_hi, float(orb["diameter_km_p004"]), 0.5, f"{desig} D_max")

        n_opps = len(sobj["opps"])
        print(
            f"OK {desig:10s} | {n_opps}-opp {arc_yr:6.3f} yr | N={n:2d} | "
            f"a={el['a']:7.4f} e={el['e']:.5f} q={el['q']:.4f} Q={el['Q']:6.2f} i={el['i']:6.4f} deg | "
            f"RMS_1D={rms_1d:.4f}\" (new={rms_new_1d:.4f}\") chi2/dof={chi2_dof:.3f} (prop={max_prop_diff:.5f}\") | "
            f"LOOpO({', '.join(loopo_summary)}) | H_V={hv_d:.2f} (D={d_lo:.0f}-{d_hi:.0f} km)"
        )

    for desig, stn, src, fname, exp_n, allowed_b in PSV_SPECS:
        ref = [r for r in by_obj[desig] if r["source"] == src and r["stn"] == stn]
        pm = [p for p in summary["objects"][desig]["pixels"] if p["stn"] == stn]
        verify_psv(desig, stn, fname, exp_n, allowed_b, ref, pm)

    verify_markdown_consistency(orbits)

    print("PASS: All 5 multi-facility 10-body orbits, 130 observations, 15 strict-purity pixels (14 W84 + 1 CFHT 568), LOOpO holdouts, H_V photometry, and 6 ADES 2022 PSVs verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
