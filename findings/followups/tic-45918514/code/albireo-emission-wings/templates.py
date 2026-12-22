from common import *
from scipy.signal import find_peaks
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
import matplotlib.pyplot as plt


def build(teff=16000, rot=150, eps=0.4):
    x, f = np.loadtxt(str(teff) + ".csv", delimiter=",").T
    dv = np.median(np.diff(np.log(x))) * C
    f = gaussian_filter1d(f - 1, C * np.sqrt(11500.0**-2 - 20000.0**-2) / 2.35482 / dv)
    u = (np.arange(-70, 71) * dv / max(rot, 0.01)) ** 2
    a = np.maximum(1 - u, 0)
    k = 2 * (1 - eps) * np.sqrt(a) + np.pi * 0.5 * eps * a
    return CubicSpline(x, np.convolve(f, k / k.sum(), mode="same"))
