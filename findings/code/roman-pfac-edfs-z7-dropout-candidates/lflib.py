"""UV luminosity functions parsed from the ar5iv HTML copies of the papers (fetched by 02_fetch_ext.py / listed in the manifest):
  Bouwens et al. 2021 (AJ 162, 47; arXiv:2102.07775) Table 5: Schechter parameters at z ~ 7, 8, 9 (and Oesch et al. 2018 at z ~ 10)
  Harikane et al. 2022 (ApJS 259, 20; arXiv:2108.01090) Table 7: galaxy double power law at z ~ 7
  Bowler et al. 2020 (MNRAS 493, 2059; arXiv:1911.12832) Table 7: double power law at z = 8 and 9
The numbers are read from the fetched files by pattern, not typed in; parse() prints them and fails if a pattern is not found."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import re, html, numpy as np
D = "work/highz/ext/lf"
def _rows(f, n):
    s = open("%s/%s" % (D, f), encoding="utf-8", errors="replace").read()
    tabs = list(re.finditer(r'<figure[^>]*class="ltx_table[^"]*"[^>]*>(.*?)</figure>', s, re.S)); out = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", tabs[n - 1].group(1), re.S):
        cells = []
        for td in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S):
            td = re.sub(r'<annotation[^>]*encoding="application/x-tex"[^>]*>(.*?)</annotation>', lambda m: " TEX{" + m.group(1) + "} ", td, flags=re.S)
            td = re.sub(r"<math.*?(TEX\{.*?\})\s*</semantics>\s*</math>", r"\1", td, flags=re.S)
            cells.append(html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", td))).strip())
        out.append(cells)
    return out
def _num(s):
    s = s.replace("TEX{-}", "-").replace("TEX{", "").replace("}", "")
    return float(re.search(r"-?\d+\.?\d*", s).group(0))
def parse():
    P = {}
    for c in _rows("ar5iv_2102.07775.html", 5):
        if len(c) >= 5 and re.fullmatch(r"\d+\.\d", c[1] or ""):
            z = float(c[1])
            if z >= 6: P[("B21 Schechter", z)] = dict(kind="schechter", Ms=_num(c[2]), phis=_num(c[3]) * 1e-3, alpha=_num(c[4]))
    r = _rows("ar5iv_2108.01090.html", 7)
    for c in r:
        if len(c) >= 6 and "z\\sim 7" in c[0] and c[1].strip() == "DPL":
            P[("H22 DPL", 7.0)] = dict(kind="dpl", Ms=_num(c[2]), phis=10 ** _num(c[3]), alpha=_num(c[4]), beta=_num(c[5]))
    for c in _rows("ar5iv_1911.12832.html", 7):
        if len(c) >= 5 and re.search(r"^(TEX\{)?[89]\}?$", c[0].strip()) and "–" not in c[4] and re.search(r"\d", c[4]):
            P[("Bo20 DPL", float(re.search(r"[89]", c[0]).group(0)))] = dict(kind="dpl", phis=_num(c[1]) * 1e-4, Ms=_num(c[2]), alpha=_num(c[3]), beta=_num(c[4]))
    need = [("B21 Schechter", 6.8), ("B21 Schechter", 7.9), ("B21 Schechter", 8.9), ("B21 Schechter", 10.2), ("H22 DPL", 7.0), ("Bo20 DPL", 8.0), ("Bo20 DPL", 9.0)]
    for k in need: assert k in P, ("LF parameters not found in the fetched file", k, sorted(P))
    return P
def phi(M, p):
    """number per Mpc^3 per mag"""
    x = 10 ** (-0.4 * (M - p["Ms"]))
    if p["kind"] == "schechter": return 0.4 * np.log(10) * p["phis"] * x ** (p["alpha"] + 1) * np.exp(-x)
    return p["phis"] / (10 ** (0.4 * (p["alpha"] + 1) * (M - p["Ms"])) + 10 ** (0.4 * (p["beta"] + 1) * (M - p["Ms"])))
def interp_params(P, family, z):
    """linear interpolation of the parameters (log phi*) in redshift between the tabulated redshifts of one family; clamped at the ends"""
    zs = sorted(k[1] for k in P if k[0] == family); z = min(max(z, zs[0]), zs[-1]); i = max(1, np.searchsorted(zs, z)) if len(zs) > 1 else 0
    if len(zs) == 1: return dict(P[(family, zs[0])])
    a, b = P[(family, zs[i - 1])], P[(family, zs[i])]; t = (z - zs[i - 1]) / (zs[i] - zs[i - 1]); out = dict(kind=a["kind"])
    for k in a:
        if k == "kind": continue
        out[k] = 10 ** ((1 - t) * np.log10(a[k]) + t * np.log10(b[k])) if k == "phis" else (1 - t) * a[k] + t * b[k]
    return out
if __name__ == "__main__":
    for k, v in sorted(parse().items()): print(k, v)
