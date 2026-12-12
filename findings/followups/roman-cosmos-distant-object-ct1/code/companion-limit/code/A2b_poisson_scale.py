"""Source photon-noise calibration for the fake singles.
Measured on two cal files (60 s and 310 s exposures): var_poisson / data = 0.0092 and 0.0018 (DN/s), i.e. 0.57 / exposure time, constant
from 0.2 to 30 DN/s. In nJy: variance(nJy^2) = (0.57 / t_exp) * scale * signal(nJy), with scale = nJy per DN/s of the detector and filter
(conversion_megajanskys * pixel_area * 1e15), read here from the header of one cal file per (program, detector, filter).
-> work/satellite/poisson_scale.csv"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slib
from concurrent.futures import ThreadPoolExecutor
T = pd.concat([pd.read_csv("work/satellite/targets.csv"), pd.read_csv("work/satellite/targets_1049_tmpl.csv")]); G = T.groupby(["prog", "det", "filt"]).name.first().reset_index()
def f(r):
    try: return slib.open_cal(str(r.prog), r.name)["scale"]
    except Exception as e: return np.nan
with ThreadPoolExecutor(4) as ex: G["scale"] = list(ex.map(f, G.itertuples()))
G.to_csv("work/satellite/poisson_scale.csv", index=False); print(len(G), G.scale.isna().sum(), G.groupby("filt").scale.agg(["min", "median", "max"]).round(1))
