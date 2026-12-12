"""Predicted photospheric fluxes of a white dwarf in Roman bands (rule M1) from the synthetic grid of 07_modelgrid.py."""
import os
for _k in ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"]: os.environ[_k] = "1"
import numpy as np, pandas as pd, extinction
from scipy.interpolate import RegularGridInterpolator
RB = ["F062", "F087", "F106", "F129", "F146", "F158", "F184", "F213"]
ALLB = RB + ["G", "BP", "RP", "J2", "H2", "K2", "YV", "JV", "HV", "KV", "gP", "rP", "iP", "zP", "yP", "W1", "W2", "YU", "JU", "HU", "KU"]
_g = pd.read_csv("work/wd/model_grid.csv"); _m = pd.read_csv("work/wd/filters_meta.csv").set_index("band")
V2AB = _m.vega_to_ab.to_dict(); PIVOT = _m.wpivot.to_dict()
_da = _g[_g.kind == "DA"]; _T = np.sort(_da.teff.unique()); _G = np.sort(_da.logg.unique())
_cube = {b: _da.pivot(index="teff", columns="logg", values=b).loc[_T, _G].values - _da.pivot(index="teff", columns="logg", values="G").loc[_T, _G].values for b in ALLB}
assert all(np.isfinite(_cube[b]).all() for b in RB + ["BP", "RP"]), "incomplete model grid"
_itp = {b: RegularGridInterpolator((np.log10(_T), _G), _cube[b], bounds_error=False, fill_value=None) for b in ALLB}
_bb = _g[_g.kind == "BB"].sort_values("teff")
TMIN, TMAX = float(_T.min()), float(_T.max())
# extinction per unit A_V at the pivot wavelengths (Fitzpatrick 1999, R_V = 3.1)
KEXT = {b: float(extinction.fitzpatrick99(np.array([PIVOT[b]]), 1.0, 3.1)[0]) for b in ALLB}

def da_colour(band, teff, logg):
    """model (band - G) in AB, pure-hydrogen, no reddening; logg clipped to the grid"""
    teff = np.clip(np.asarray(teff, float), TMIN, TMAX); logg = np.clip(np.asarray(logg, float), _G.min(), _G.max())
    return _itp[band](np.c_[np.log10(teff), logg])

def bb_colour(band, teff):
    return np.interp(np.log10(teff), np.log10(_bb.teff.values), (_bb[band] - _bb.G).values)

def bb_teff_from_bprp(bprp_vega):
    """blackbody temperature matching a (dereddened) Gaia BP-RP colour"""
    c = (_bb.BP - V2AB["BP"]).values - (_bb.RP - V2AB["RP"]).values; o = np.argsort(c)
    return np.interp(bprp_vega, c[o], _bb.teff.values[o])

def predict(band, gmag_vega, teff, logg, av, kind="DA"):
    """predicted AB magnitude in band for a star of observed Gaia G (Vega), reddened by av"""
    col = da_colour(band, teff, logg) if kind == "DA" else bb_colour(band, teff)
    return np.asarray(gmag_vega, float) + V2AB["G"] + col + np.nan_to_num(np.asarray(av, float)) * (KEXT[band] - KEXT["G"])

def dlnF_dlnT(band, teff, logg, kind="DA", eps=0.02):
    """d ln(F_band / F_G) / d ln T"""
    f = (lambda t: da_colour(band, t, logg)) if kind == "DA" else (lambda t: bb_colour(band, t))
    t = np.asarray(teff, float); return -(f(t * (1 + eps)) - f(t * (1 - eps))) / (2 * eps) * np.log(10) / 2.5
