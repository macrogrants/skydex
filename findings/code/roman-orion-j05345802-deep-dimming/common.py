"""Shared helpers for the near-infrared large-amplitude variability search (code/irvar).
Run everything from the project root with: nice -n 19 ionice -c3 .venv/bin/python code/irvar/<script>.py
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time, json, warnings
import numpy as np
try:
    import pyarrow as _pa
    _pa.set_cpu_count(1); _pa.set_io_thread_count(1)      # pyarrow keeps its own thread pools; hold them to one core
except Exception:
    pass

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, "work", "irvar")
BUCKET = "https://stpubdata.s3.amazonaws.com/"
UA = {"User-Agent": "astro-research-script/1.0"}

# Vega -> AB offsets (2MASS system; Blanton & Roweis 2007), used only for display; the search itself is differential.
VEGA2AB = dict(J=0.91, H=1.39, K=1.85)

# field definitions: program, visit prefix filter, label
FIELDS = {
    "orion": dict(prog=1083, prefix="r0108303", name="Orion A / ONC (program 1083)"),
    "carina": dict(prog=1059, prefix="r01059", name="Gum 31 / NGC 3324, Carina complex (program 1059)"),
    "p1019": dict(prog=1019, prefix="r01019", name="Galactic plane l=296 (program 1019)"),
    "p1053": dict(prog=1053, prefix="r01053", name="High-extinction plane fields (program 1053)"),
}


def loadavg():
    return float(open("/proc/loadavg").read().split()[0])


def gate(limit=27.0):
    """True if a new analysis worker may be started. Machine ceiling (AGENTS_COMMON.md, section added 2026-12-12
    04:45 UTC): start only while the 1-minute load is below 27; at 32 or above start nothing. Call before EACH new worker."""
    return loadavg() < limit


def wait_gate(limit=27.0, poll=20.0, maxwait=7200.0):
    """Block (without spinning) until the gate opens; used by launchers before each new worker process."""
    t0 = time.time()
    while not gate(limit):
        if time.time() - t0 > maxwait:
            raise RuntimeError("load gate closed for %.0f s (load %.1f)" % (maxwait, loadavg()))
        time.sleep(poll)
    return loadavg()


def ab(flux_njy):
    with np.errstate(all="ignore"):
        return 31.4 - 2.5 * np.log10(flux_njy)


def sph_sep_arcsec(ra1, dec1, ra2, dec2):
    """Great-circle separation in arcsec (inputs in degrees). Tested in 00_selftest.py against a known pair."""
    r1, d1, r2, d2 = map(np.radians, (ra1, dec1, ra2, dec2))
    s = np.sin((d2 - d1) / 2) ** 2 + np.cos(d1) * np.cos(d2) * np.sin((r2 - r1) / 2) ** 2
    return np.degrees(2 * np.arcsin(np.sqrt(s))) * 3600.0


def unit_xyz(ra, dec):
    r, d = np.radians(ra), np.radians(dec)
    return np.c_[np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)]


def chord(arcsec):
    return 2 * np.sin(np.radians(arcsec / 3600.0) / 2)
