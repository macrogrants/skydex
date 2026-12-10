"""Public inputs for KIC 5808229, downloaded once into RUN_DIR/inputs and checked against their SHA-256.

KBonus-BKG v1.0 light curve and Kepler Q5 and Q7 target pixel files from MAST; ZTF DR23 light curves from IRSA.
Kepler PRF files come from lkprf, which downloads them on first use.
"""
import hashlib
import sys
import urllib.request
from pathlib import Path

import numpy as np
from astropy.io import fits

SID = 2076809312618262272
KIC = 5808229
TARGET = (296.48860068090517, 41.085650775600875)
NEIGHBOUR = ("2076809312618263424", 296.4902079931386, 41.08527878065398)

MAST = "https://archive.stsci.edu/"
ZTF = "https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?ID={}&COLLECTION=ztf_dr23&FORMAT=CSV&BAD_CATFLAGS_MASK=65535"
FILES = {
    "kbonus": (MAST + "hlsps/kbonus-bkg/lcs/0058/005808229/hlsp_kbonus-bkg_kepler_kepler_kic-005808229_kepler_v1.0_lc.fits",
               "7b2ca2ba7782f1716de23e015872ede316b22a377c8831f750c155b9a35f473f"),
    "tpf_q5": (MAST + "missions/kepler/target_pixel_files/0058/005808241/kplr005808241-2010174085026_lpd-targ.fits.gz",
               "2ddda2c27bb68b2a9550ce4fd6b7b1ac25c60e057b6fb2b0c03d990e6f0b236c"),
    "tpf_q7": (MAST + "missions/kepler/target_pixel_files/0058/005808241/kplr005808241-2010355172524_lpd-targ.fits.gz",
               "c936f8806b874ff43c2437fb72e8826226bc78b2aaa61b528f07ecca706a912f"),
    "ztf_g": (ZTF.format("728110300060560"), "a42b9c1110ef114e01f6a508283d3d984f85d88a69e75384b8f05e4a77360199"),
    "ztf_r": (ZTF.format("728210300063960"), "970361b328c6399ae9d5bd67d96189c988813e0fccee094a53d379a1ce333857"),
    "ztf_728210300051216": (ZTF.format("728210300051216"), "9c2c88e8f0e240f5ec967a22c89785a61c196ddb7716bce873c8e8f8287d0b41"),
    "ztf_728210300020733": (ZTF.format("728210300020733"), "166b3fbc8d5d8023f7fdc7b4ea23aa15c89f986dd1585f415335a7c6d2f564a4"),
    "ztf_728210300020620": (ZTF.format("728210300020620"), "e51e97b91cc34aee748feb7874da1b2b20f4233e563094c4a9b3e3a47af8a57a"),
    "ztf_728210300022732": (ZTF.format("728210300022732"), "3ade9ecde43321d29f46bb7449396376eb8caebb4d5e513806a0a65ab10288b1"),
}
CONTROLS = {
    "selection": "Four nearest ZTF r sources with >200 good observations, 14.5 < refmag < 16 and separation > 10 arcsec, chosen before reading their light curves.",
    "sources": [
        dict(oid="728210300051216", ra="296.4956158", dec="41.0737506", separation_arcsec=46.87911380316931),
        dict(oid="728210300020733", ra="296.5009275", dec="41.1048261", separation_arcsec=76.70761784616275),
        dict(oid="728210300020620", ra="296.5017990", dec="41.1068890", separation_arcsec=84.42929258550687),
        dict(oid="728210300022732", ra="296.5096080", dec="41.0657624", separation_arcsec=91.51771114310134),
    ],
}
STITCHED = dict(TIME="time_bkjd", CADENCENO="cadenceno", QUARTER="quarter", FLUX="psf_stitched_flux",
                FLUX_ERR="psf_stitched_flux_err", SAP_FLUX="sap_stitched_flux", SAP_FLUX_ERR="sap_stitched_flux_err",
                SAP_QUALITY="sap_quality")


def run_dir():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else Path("run")
    out.mkdir(parents=True, exist_ok=True)
    return out


def fetch(name, out):
    url, sha = FILES[name]
    folder = Path(out) / "inputs"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / (name + (".csv" if name.startswith("ztf") else ".fits.gz" if url.endswith(".gz") else ".fits"))
    if not path.exists():
        req = urllib.request.Request(url, headers={"User-Agent": "kic-5808229-reproduce/1.0"})
        path.write_bytes(urllib.request.urlopen(req, timeout=600).read())
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != sha:
        raise SystemExit(f"{path}: sha256 {digest} does not match {sha}")
    return path


def lightcurve(out):
    with fits.open(fetch("kbonus", out)) as h:
        d = h["LIGHTCURVE_STITCHED"].data
        return {column: np.asarray(d[name]) for name, column in STITCHED.items()}
