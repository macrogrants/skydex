"""Rebuild the measurement table from the named MAST FACE product."""
from pathlib import Path
import csv
import hashlib
import sys
import asdf
import numpy as np

path = Path(sys.argv[1])
digest = "331b5a165fca41c8e13b629033088fd9a21edcc1b033a903a23d03a37cfd37af"
if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
    sys.exit("Input differs from the archived version used here")
with asdf.open(path) as af:
    roman = af["roman"]
    assert roman["meta"]["filename"] == "r0101801003001001029_1_f146_face.asdf"
    data = roman["face_data"]
    keys = ["centroid_times", "attitude_estimate_quality", "num_stars_used", "epsilon"]
    cols = [np.asarray(data[k]) for k in keys]
    with Path(__file__).with_name("rotation.csv").open("w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["timestamp", "quality", "stars", "epsilon_rad"])
        for t, flag, n, angle in zip(*cols, strict=True):
            writer.writerow([str(t), str(flag), int(n), repr(float(angle))])
