import numpy as np
from astropy.table import Table


def read(n):
    T = Table.read(n + "_SPECTRUM_RVS.xml", format="votable")
    T = T[(np.array([len(j) for j in T["flux"]]) == 961) & (~T["is_contaminated"])]
    a = [
        np.stack([np.ma.asarray(r, dtype=float).filled(np.nan) for r in T[k]])
        for k in ["flux", "flux_error"]
    ]
    return T, np.linspace(846, 870, 961), *a
