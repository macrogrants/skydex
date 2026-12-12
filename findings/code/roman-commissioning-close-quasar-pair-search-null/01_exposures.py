"""Exposure index for the high-latitude imaging programs: one row per exposure from the wfi01 *_wcs.asdf header
(read from the shared cache data/index/wcs when present, else fetched in memory), plus the focal-plane geometry
(18 detector outlines relative to the wfi01 reference frame) from one reference exposure.
Outputs: work/qsopair/exposures.csv, work/qsopair/fp_geometry.json, work/qsopair/fields.csv
usage: 01_exposures.py"""
import os, sys, io, json, re, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qlib import *
import pandas as pd, asdf
from concurrent.futures import ThreadPoolExecutor
warnings.simplefilter("ignore")
os.chdir(ROOT)
PROGS = "1009 1012 1013 1015 1016 1020 1023 1024 1028 1033 1034 1040 1042 1043 1049 1060 1061 1062 1084 1086 1088 1089 1093 1096".split()
keys = {}
for line in open("data/index/keys.tsv"):
    k = line.split("\t")[0]
    if k.endswith("_wcs.asdf") and "_wfi01_" in k and k.split("/")[2] in PROGS:
        keys[k] = 1
keys = sorted(keys)
print(len(keys), "wfi01 wcs files")


def meta_of(k):
    """Regex parse of the YAML header (a full asdf.open of each file costs about 0.5 s of CPU)."""
    loc = "data/index/wcs/" + os.path.basename(k)
    try:
        raw = open(loc, "rb").read() if os.path.exists(loc) else http_get(k)
        i = raw.find(b"\xd3BLK"); y = raw[:i if i > 0 else len(raw)].decode("utf8", "replace")
        y1 = re.sub(r"\n\s+", " ", y)                     # undo flow-style line wraps
        g = lambda pat: (re.search(pat, y1).group(1) if re.search(pat, y1) else "")
        sr = re.search(r"s_region: ['\"]?(POLYGON ICRS[\s\d.eE+\-]+)", y1)
        return dict(prog=k.split("/")[2], exp=os.path.basename(k).split("_wfi")[0], filt=g(r"optical_element: (\w+)"),
                    etype=g(r" type: (WFI_\w+)"), start=g(r"exposure:.*? start_time: !time/time-1\.\d\.\d ['\"]?([\dT:.\-]+)"),
                    exptime=float(g(r"effective_exposure_time: ([-\d.eE+]+)") or "nan"),
                    ma=g(r"ma_table_name: (\w+)"), quality=g(r"engineering_quality: (\w+)"),
                    ra_ref=float(g(r"ra_ref: ([-\d.eE+]+)")), dec_ref=float(g(r"dec_ref: ([-\d.eE+]+)")), roll_ref=float(g(r"roll_ref: ([-\d.eE+]+)")),
                    s_region=" ".join(sr.group(1).split()) if sr else "", defocus=g(r"wfi_acm_z_defocus_size: ([-\w.]+)"),
                    dither=g(r"primary_name: (\w+)"), vtype=g(r" type: (PRIME\w+|PARALLEL\w*)"))
    except Exception as e:
        return dict(prog=k.split("/")[2], exp=os.path.basename(k).split("_wfi")[0], err=repr(e)[:200])


with ThreadPoolExecutor(6) as ex:
    rows = list(ex.map(meta_of, keys))
E = pd.DataFrame(rows)
E.to_csv(WORK + "/exposures_all.csv", index=False)
print(E.etype.value_counts(dropna=False))

# focal-plane geometry from one reference exposure (all 18 detectors)
ref = "roman/public/1049/L2/r0104901001001001001_0001_wfi%02d_f062_wcs.asdf"
geo = {}
A = None
for d in range(1, 19):
    with asdf.open(io.BytesIO(http_get(ref % d))) as af:
        w = af["roman"]["meta"]["wcsinfo"]
        if d == 1:
            A = attitude(w["ra_ref"], w["dec_ref"], w["roll_ref"])
        v = [float(x) for x in str(w["s_region"]).split()[2:]]
        u = unit(v[0::2], v[1::2])
        geo["wfi%02d" % d] = (u @ A).tolist()          # corners in the wfi01 frame
json.dump(geo, open(WORK + "/fp_geometry.json", "w"))
print("geometry written")
