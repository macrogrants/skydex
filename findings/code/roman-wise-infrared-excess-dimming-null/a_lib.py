"""Shared helpers for Channel A (infrared excess)."""
import json, numpy as np, pandas as pd
from scipy.spatial import cKDTree
import os
OUT = os.environ.get("DYSON_OUT", "work/dyson/chanA")
UA = {"User-Agent": "dyson-ir-check/1.0"}
def unit(ra, dec):
    a, d = np.radians(ra), np.radians(dec); return np.c_[np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)]
def chord(deg): return 2 * np.sin(np.radians(deg) / 2)
def sep_arcsec(ra1, dec1, ra2, dec2):
    a1, d1, a2, d2 = map(np.radians, (ra1, dec1, ra2, dec2))
    h = np.sin((d2 - d1) / 2) ** 2 + np.cos(d1) * np.cos(d2) * np.sin((a2 - a1) / 2) ** 2
    return np.degrees(2 * np.arcsin(np.sqrt(h))) * 3600
def tp(ra, dec, ra0, dec0):
    a, d, a0, d0 = map(np.radians, (ra, dec, ra0, dec0)); c = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a - a0)
    return np.degrees(np.cos(d) * np.sin(a - a0) / c), np.degrees((np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(a - a0)) / c)
def _inpoly(x, y, P):
    P = np.asarray(P); n = len(P); s = np.zeros(len(x), bool)
    for i in range(n):
        x1, y1 = P[i]; x2, y2 = P[(i + 1) % n]
        c = ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-30) + x1); s ^= c
    return s
class Footprint:
    """coverage test from the detector layout (a01) and the pointing list (a02). margin_deg shrinks nothing; exact polygons."""
    def __init__(self, pointings):
        L = json.load(open(OUT + "/wfi_layout.json")); self.L = {int(k): np.array(v) for k, v in L["layout"].items()}
        self.p = pointings.reset_index(drop=True); self.tree = cKDTree(unit(self.p.ra1.values, self.p.dec1.values))
    def cover(self, ra, dec, first_only=True):
        """returns array n_cover (number of pointings covering each position) and index of first covering pointing, detector"""
        ra = np.asarray(ra, float); dec = np.asarray(dec, float); n = np.zeros(len(ra), int); ip = np.full(len(ra), -1); idet = np.zeros(len(ra), int)
        t2 = cKDTree(unit(ra, dec)); pairs = self.tree.query_ball_tree(t2, chord(0.75))
        for j, idx in enumerate(pairs):
            if not idx: continue
            idx = np.array(idx); r = self.p.iloc[j]; xi, eta = tp(ra[idx], dec[idx], r.ra1, r.dec1); t = np.radians(r.roll)
            u = xi * np.cos(t) - eta * np.sin(t); v = xi * np.sin(t) + eta * np.cos(t); hit = np.zeros(len(idx), bool); dd = np.zeros(len(idx), int)
            for d, P in self.L.items():
                h = _inpoly(u, v, P); dd[h & ~hit] = d; hit |= h
            first = hit & (n[idx] == 0); idet[idx[first]] = dd[first]; ip[idx[first]] = j; n[idx[hit]] += 1
        return n, ip, idet
