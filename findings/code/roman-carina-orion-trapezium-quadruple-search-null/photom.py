"""Photometry helpers: near-infrared catalogue look-ups and APPROXIMATE masses.

Mass method (stated wherever a mass is quoted): the star is moved back along the extinction vector in the Gaia
(BP-RP, M_G) diagram at the adopted distance until it meets the main-sequence locus of the Pecaut & Mamajek table
(EEM_dwarf_UBVIJHK_colors_Teff.txt, version 2022.04.16, fetched live and saved under queries/); the mass is the table's
Msun at that point.  Adopted extinction ratios (R_V = 3.1 type law; approximately Wang & Chen 2019): A_G = 0.789 A_V,
A_BP = 1.002 A_V, A_RP = 0.589 A_V, A_J = 0.243 A_V, A_Ks = 0.078 A_V.  Where the table has no Gaia colours (O/B stars) the
same construction is done in (J-Ks, M_Ks) with 2MASS.  Assumptions: single star, on the main sequence, at the adopted
distance.  Pre-main-sequence stars are over-luminous for their mass, so for young low-mass members the number is an
over-estimate; unresolved binaries also bias it high.  Treat every value as approximate (factor ~1.5).

Inputs : work/trapezium/queries/mamajek_EEM_dwarf_table.txt     Outputs: none (library)     Run: not run directly.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tlib import *
import pandas as pd

KG, KBP, KRP, KJ, KKS = 0.789, 1.002, 0.589, 0.243, 0.078
_tab = None


def mamajek():
    global _tab
    if _tab is None:
        lines = open(os.path.join(W, "queries/mamajek_EEM_dwarf_table.txt"), errors="replace").read().splitlines()
        h = next(i for i, l in enumerate(lines) if l.startswith("#SpT"))
        cols = lines[h][1:].split()
        rows = []
        for l in lines[h + 1:]:
            if l.startswith("#SpT"): break
            p = l.split()
            if len(p) >= len(cols) - 1 and not l.startswith("#"):
                rows.append(p[:len(cols)])
        t = pd.DataFrame(rows, columns=cols[:len(rows[0])])
        for c in ("Teff", "Bp-Rp", "M_G", "M_J", "M_Ks", "Msun", "Mv"):
            t[c] = pd.to_numeric(t[c].str.replace(":", "", regex=False), errors="coerce")
        _tab = t
    return _tab


def _deredden(color, absmag, cms, mms, mass, kE, kA, avmax=10.0):
    """Slide (color, absmag) back along the extinction vector to the locus (cms, mms); returns (A_V, mass) or (nan, nan)."""
    o = np.argsort(cms); cms, mms, mass = cms[o], mms[o], mass[o]
    av = np.arange(0, avmax + 0.005, 0.01)
    c0 = color - kE * av; m0 = absmag - kA * av
    inside = (c0 >= cms[0]) & (c0 <= cms[-1])
    diff = m0 - np.interp(c0, cms, mms)             # >0: fainter than the MS at that colour
    ok = np.flatnonzero(inside)
    if len(ok) == 0: return np.nan, np.nan
    # first sign change (smallest A_V) ; else closest approach if within 0.3 mag
    d = diff[ok]
    sc = np.flatnonzero(np.sign(d[:-1]) != np.sign(d[1:]))
    if len(sc):
        k = ok[sc[0]]
    else:
        k = ok[np.argmin(np.abs(d))]
        if abs(diff[k]) > 0.3: return np.nan, np.nan
    # mass by interpolation in absolute magnitude along the locus
    mo = np.argsort(mms)
    return float(av[k]), float(np.interp(m0[k], mms[mo], mass[mo]))


def mass_estimate(G, bprp, dpc, J=np.nan, Ks=np.nan):
    """Returns (mass_Msun, A_V, method string).  NaN where the construction fails."""
    t = mamajek()
    dm = 5 * np.log10(dpc / 10.0)
    g = t.dropna(subset=["Bp-Rp", "M_G", "Msun"])
    if np.isfinite(G) and np.isfinite(bprp):
        av, m = _deredden(bprp, G - dm, g["Bp-Rp"].values, g["M_G"].values, g["Msun"].values, KBP - KRP, KG)
        if np.isfinite(m):
            return m, av, "Gaia CMD"
    k = t.dropna(subset=["M_J", "M_Ks", "Msun"])
    if np.isfinite(J) and np.isfinite(Ks):
        av, m = _deredden(J - Ks, Ks - dm, (k["M_J"] - k["M_Ks"]).values, k["M_Ks"].values, k["Msun"].values, KJ - KKS, KKS, avmax=30)
        if np.isfinite(m):
            return m, av, "2MASS CMD"
    # brighter than the blue end of the Gaia-colour part of the table (B9V) for any A_V >= 0: only a lower limit can be given
    if np.isfinite(G) and len(g):
        gb = g.sort_values("Bp-Rp").iloc[0]
        av_b = max(0.0, (bprp - gb["Bp-Rp"]) / (KBP - KRP)) if np.isfinite(bprp) else 0.0     # A_V that moves the star to the blue end
        if G - dm - KG * av_b < gb["M_G"]:
            return float(gb["Msun"]), np.nan, "lower limit (dereddened onto the blue end of the Gaia-colour table, %s, the star is still brighter)" % str(gb["SpT"]).strip()
    return np.nan, np.nan, "none (outside table)"
