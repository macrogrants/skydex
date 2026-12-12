"""Known-object checks per group representative (RULES section 8): Skydex index + SIMBAD cones.
SIMBAD via Harvard mirror TAP, generic UA, read-only. Control cone (M31) must return first.
usage: 06_checks.py <prog> <all|colour>
outputs work/muse_streams/pixel/<prog>_<sample>_checks.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, subprocess, numpy as np, pandas as pd, requests
prog, sample = sys.argv[1], sys.argv[2]
G = pd.read_csv("work/muse_streams/pixel/%s_%s_groups.csv" % (prog, sample)).head(3)  # top-3 groups (pixel-panel scope, RULES amendment 2026-12-12)
sess = requests.Session(); sess.headers["User-Agent"] = "python-requests (astronomy research)"
TAP = "https://simbad.harvard.edu/simbad/sim-tap/sync"
def simbad_cone(ra, dec, rdeg, top=30):
    q = ("SELECT top %d main_id, otype_txt, ra, dec FROM basic "
         "WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1") % (top, ra, dec, rdeg)
    r = sess.get(TAP, params=dict(request="doQuery", lang="adql", format="csv", query=q), timeout=120)
    r.raise_for_status()
    lines = [l for l in r.text.strip().splitlines() if l.strip()]
    return lines[1:] if len(lines) > 1 else []
# must-return control
ctrl = simbad_cone(10.6847, 41.2692, 0.5, top=5)
print("SIMBAD control (M31 cone) rows:", len(ctrl), ctrl[:2], flush=True)
control_ok = len(ctrl) > 0
rows = []
for _, g in G.iterrows():
    ra, dec, L = float(g.ra), float(g.dec), float(g.L)
    # endpoints along theta (deg from x-axis in tangent plane, x=east)
    t = np.radians(g.theta)
    ends = []
    for sgn in (-1, 1):
        dx = sgn * L / 2 * np.cos(t); dy = sgn * L / 2 * np.sin(t)
        ends.append((ra + dx / 60 / np.cos(np.radians(dec)), dec + dy / 60))
    def skydex(ra_, dec_, rad):
        p = subprocess.run([".venv/bin/python", "code/skydex/match.py", str(ra_), str(dec_), str(rad)],
                           capture_output=True, text=True, timeout=300)
        return (p.stdout + p.stderr).strip()[:2000]
    rad = max(L / 2 * 60, 120)
    sd_c = skydex(ra, dec, rad)
    sd_e = " | ".join(skydex(a, b, 120) for a, b in ends)
    sim_c = simbad_cone(ra, dec, max(L / 2, 2) / 60.0) if control_ok else []
    sim_e = []
    if control_ok:
        for a, b in ends: sim_e += simbad_cone(a, b, 2 / 60.0, top=10)
    interesting = [s for s in sim_c + sim_e if any(k in s.lower() for k in
                   ("stream", "cluster", "globular", "spheroid", "dwarf", "tidal", "moving group",
                    "clg", "grg", "cgg", "glcl", "sstr"))]
    rows.append(dict(group=int(g.group), ra=ra, dec=dec, L=L, theta=g.theta, S=g.S,
                     skydex_centre=sd_c, skydex_ends=sd_e,
                     simbad_centre="; ".join(sim_c), simbad_ends="; ".join(sim_e),
                     simbad_interesting="; ".join(interesting), simbad_control_ok=control_ok))
    print("group", int(g.group), "interesting:", interesting[:3], flush=True)
    pd.DataFrame(rows).to_csv("work/muse_streams/pixel/%s_%s_checks.csv" % (prog, sample), index=False)
print("done; simbad control ok =", control_ok, flush=True)
