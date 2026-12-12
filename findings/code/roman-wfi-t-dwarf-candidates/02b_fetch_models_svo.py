"""Fetch model spectra from the SVO theoretical-spectra server (SSAP): ATMO 2020 (Phillips et al. 2020; chemical equilibrium and
weak non-equilibrium) for T and Y dwarfs, and BT-Settl CIFIST (Baraffe et al. 2015 / Allard et al.) for M and L dwarfs.
Output: work/ucd/templates/svo/<model>/<model>_t<teff>_g<logg>.txt (wavelength Angstrom, flux erg/cm2/s/A at the surface), index.csv"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
from astropy.io.votable import parse_single_table
S = "https://svo2.cab.inta-csic.es/theory/newov2/ssap.php"
T = W + "/templates/svo"; rows = []
want = {"atmo2020_ceq": (lambda t, g: 200 <= t <= 2000 and g in (4.5, 5.0)), "atmo2020_neq_weak": (lambda t, g: 200 <= t <= 1500 and g in (4.5, 5.0)),
        "bt-settl-cifist": (lambda t, g: 1200 <= t <= 4000 and g == 5.0 and (t % 100 == 0))}
for model, keep in want.items():
    os.makedirs(T + "/" + model, exist_ok=True)
    x = T + "/" + model + "/ssap.xml"
    http_get(S, x, ctx="svo_ssap", params={"model": model, "REQUEST": "queryData"})
    t = parse_single_table(x).to_table()
    if model == list(want)[0]: print(t.colnames)
    mcol = [c for c in t.colnames if c.lower() in ("meta", "mh", "feh")]
    for r in t:
        te = float(r["teff"]); g = float(r["logg"])
        if not keep(te, g): continue
        if mcol and abs(float(r[mcol[0]])) > 1e-6: continue
        if "alpha" in t.colnames and abs(float(r["alpha"])) > 1e-6: continue
        url = str(r["Access.Reference"])
        dest = T + "/%s/%s_t%04d_g%.1f.txt" % (model, model, te, g)
        try:
            http_get(url + ("&format=ascii" if "format=" not in url else ""), dest, ctx="svo_spec", timeout=600)
            rows.append(dict(model=model, teff=te, logg=g, file=os.path.relpath(dest, W), url=url))
        except Exception as e:
            print("FAILED", model, te, g, e, flush=True)
    print(model, sum(1 for q in rows if q["model"] == model), flush=True)
pd.DataFrame(rows).to_csv(T + "/index.csv", index=False)
