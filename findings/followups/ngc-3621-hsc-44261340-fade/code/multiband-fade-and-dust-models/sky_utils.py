import glob, numpy as np, os, warnings
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import (
    map_coordinates as mc,
    gaussian_filter as gf,
    maximum_filter,
    median_filter,
)
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
import pandas as pd
from astropy.wcs import FITSFixedWarning

warnings.filterwarnings("ignore", category=FITSFixedWarning)
coord = np.array([169.553735, -32.828286])
conv = np.array([np.cos(np.deg2rad(coord[1])), 1.0]) * 3600.0


def toloc(w, xy):
    return (w.all_pix2world(np.array(xy), 0) - coord) * conv


def topix(w, xy=[[0.0, 0.0]]):
    return w.all_world2pix(coord + np.array(xy) / conv, 0)


def mad(a, axis=None):
    return (
        np.nanmedian(abs(a - np.nanmedian(a, axis=axis, keepdims=True)), axis=axis)
        * 1.4826
    )


def cut(data, p, r):
    x, y = np.round(p).astype(int)
    return data[y - r : y + r + 1, x - r : x + r + 1].astype(float), np.array(
        [x - r, y - r]
    )


def sample(d, xy, order=3):
    return mc(d, np.moveaxis(xy[..., ::-1], -1, 0), order=order, cval=np.nan)


def grid(n, scale=1):
    y, x = np.mgrid[-n : n + 1, -n : n + 1] * scale
    return np.stack([x, y], axis=-1)


def radius(x):
    return np.linalg.norm(x, axis=-1)


def folder(files):
    return sorted(glob.glob(files))


# The pinned photutils 3.1 release warns once per aperture about the 4.0 change.
from photutils.utils.exceptions import PhotutilsDeprecationWarning

warnings.filterwarnings("ignore", category=PhotutilsDeprecationWarning)
