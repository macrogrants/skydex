"""Kurucz ODFNEW/NOVER model spectra of ordinary stars (SVO; Teff 3500..9000 K, log g 4.5 and 2.5, [M/H] 0 and -1) -> synthetic AB colours between
Roman and 2MASS / VISTA / UKIDSS / Gaia bands, used for the colour terms of the field-star zero-point check (rule C1).
-> work/wd/svo/kurucz/*.txt, work/wd/star_grid.csv"""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
from wdsyn import *
import re, time, pandas as pd
H_ = {"User-Agent": "python-requests"}
idx = open(W + "/svo/idx_Kurucz2003all.xml").read()
rows = re.findall(r"<TR>\s*<TD>(\d+)</TD><TD>([\d.]+)</TD><TD>([-\d.]+)</TD><TD>([\d.]+)</TD><TD>([\d.]+)</TD><TD>([-\d.]+)</TD>.*?<!\[CDATA\[([^\]]+)\]\]>", idx, re.S)
print("index rows", len(rows)); os.makedirs(W + "/svo/kurucz", exist_ok=True); sel = []
for t, g, m, lh, vt, al, url in rows:
    if 3500 <= int(t) <= 9000 and float(g) in (4.5, 2.5) and float(m) in (0.0, -1.0) and float(al) == 0 and float(vt) == 2.0 and float(lh) == 1.25: sel.append((int(t), float(g), float(m), url))
print("selected", len(sel)); out = []
for t, g, m, url in sorted(set(sel)):
    dest = W + "/svo/kurucz/%d_%.1f_%+.1f.txt" % (t, g, m)
    if not os.path.exists(dest):
        for a in range(4):
            try:
                r = requests.get(url + "&format=ascii", headers=H_, timeout=120); r.raise_for_status()
                if len(r.content) < 5000: raise IOError("short")
                open(dest, "wb").write(r.content); break
            except Exception as ex:
                if a == 3: print("FAILED", t, g, m, ex)
                time.sleep(3)
        time.sleep(0.2)
    if not os.path.exists(dest): continue
    a = np.loadtxt(dest); lam, fl = a[:, 0], a[:, 1]; k = np.argsort(lam); lam, fl = lam[k], fl[k]; r = dict(teff=t, logg=g, mh=m)
    for b in SVO: r[b] = abmag_from_fnu(synth_fnu(lam, fl, b))
    out.append(r)
d = pd.DataFrame(out); d.to_csv(W + "/star_grid.csv", index=False); print(len(d))
v = {b: vega_to_ab(b) for b in SVO}
s = d[(d.logg == 4.5) & (d.mh == 0)]
for r in s.itertuples():
    if r.teff % 500 == 0: print("%5d K: J-Ks(2MASS,Vega) %.3f | F129-J2 %.3f F158-H2 %.3f F213-K2 %.3f F106-J2 %.3f F184-H2 %.3f F184-K2 %.3f (AB-AB) | G-RP(Vega) %.3f" % (
        r.teff, (r.J2 - v["J2"]) - (r.K2 - v["K2"]), r.F129 - r.J2, r.F158 - r.H2, r.F213 - r.K2, r.F106 - r.J2, r.F184 - r.H2, r.F184 - r.K2, (r.G - v["G"]) - (r.RP - v["RP"])))
