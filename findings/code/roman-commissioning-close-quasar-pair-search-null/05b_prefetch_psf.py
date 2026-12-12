"""Fetch and reduce the CRDS ePSF reference files roman_wfi_epsf_0289 ... 0432 (18 detectors x 8 elements) that are
not yet in work/qsopair/crds/. Same reduction as 05_harvest.ensure_psf. usage: 05b_prefetch_psf.py [threads]"""
import os, sys, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qlib import *
import requests
from concurrent.futures import ThreadPoolExecutor
os.chdir(ROOT)


def one(n):
    name = "roman_wfi_epsf_%04d.asdf" % n; out = WORK + "/crds/" + name.replace(".asdf", ".npz")
    if os.path.exists(out):
        return
    try:
        import asdf
        r = requests.get("https://roman-crds.stsci.edu/unchecked_get/references/roman/" + name, headers=UA, timeout=600); r.raise_for_status()
        with asdf.open(io.BytesIO(r.content)) as af:
            R = af["roman"]; grid = np.asarray(R["psf"])[0, 0].astype("f4")
            px = np.array(R["meta"]["pixel_x"], float); py = np.array(R["meta"]["pixel_y"], float)
            det = str(R["meta"]["instrument"]["detector"]); el = str(R["meta"]["instrument"]["optical_element"])
        if os.path.exists(out):
            return
        tmp = out + ".tmp%d_%d.npz" % (os.getpid(), n); np.savez(tmp, grid=grid, px=px, py=py, det=det, filt=el); os.replace(tmp, out)
        print(name, det, el, flush=True)
    except Exception as e:
        print(name, "failed", repr(e)[:100], flush=True)


with ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 3) as ex:
    list(ex.map(one, range(289, 433)))
