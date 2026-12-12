"""Step 1a: read the AVM (Astronomy Visualization Metadata) embedded in the full-resolution release TIFF,
turn it into an array-coordinate TAN WCS, and write the footprint polygon (plus a padded polygon used for
the Gaia download so that the isolation annuli of quartets near the edge are complete).

Inputs : work/trapezium/images/release/carina_fullres.tif (NASA/STScI release 2026-211a, 45680 x 28406 px)
Outputs: work/trapezium/images/release/carina_fullres.tif.xmp   (raw XMP packet)
         work/trapezium/avm_wcs.json   (AVM values, array-convention WCS, footprint corners, padded polygon)
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/01_release_wcs.py
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tlib import *
import tifffile

with tifffile.TiffFile(TIF) as t:
    p = t.pages[0]
    assert p.shape == (NY, NX, 3), p.shape
    x = p.tags[700].value
    xmp = x if isinstance(x, bytes) else bytes(x)
    info = dict(shape=list(p.shape), compression=int(p.compression), rowsperstrip=int(p.rowsperstrip),
                description=str(p.tags[270].value))
open(TIF + ".xmp", "wb").write(xmp)
txt = xmp.decode("utf8", "replace")
avm = avm_from_xmp(txt)
import re
credit = re.search(r"<photoshop:Credit>([^<]+)<", txt)
avm_id = re.search(r"<avm:ID>([^<]+)<", txt)
w = wcs_from_avm(avm)
corners_pix = [(-0.5, -0.5), (NX - 0.5, -0.5), (NX - 0.5, NY - 0.5), (-0.5, NY - 0.5)]
corners = [tuple(float(v) for v in w.pix2world(cx, cy)) for cx, cy in corners_pix]
PAD = 2000.0     # px = 220 arcsec
padded = [tuple(float(v) for v in w.pix2world(cx, cy)) for cx, cy in
          [(-PAD, -PAD), (NX + PAD, -PAD), (NX + PAD, NY + PAD), (-PAD, NY + PAD)]]
cen = [float(v) for v in w.pix2world((NX - 1) / 2, (NY - 1) / 2)]
scale = float(np.sqrt(abs(np.linalg.det(w.cd))) * 3600)
# position angle of the image "up" direction (towards row 0), east of north
ra_c, dec_c = w.pix2world((NX - 1) / 2, (NY - 1) / 2)
ra_u, dec_u = w.pix2world((NX - 1) / 2, (NY - 1) / 2 - 100)
dx, dy = local_xy(ra_u, dec_u, ra_c, dec_c)
pa_up = float(np.degrees(np.arctan2(dx, dy)) % 360)
out = dict(source="AVM XMP in Full-Res-For-Print.tif", avm=avm, avm_id=avm_id.group(1) if avm_id else None,
           credit=credit.group(1) if credit else None, tiff=info,
           array_wcs=w.to_json(), center_radec=cen, scale_arcsec_per_px=scale, pa_of_image_up_deg_EofN=pa_up,
           corners_radec=corners, padded_polygon_radec=padded, pad_px=PAD,
           note="array convention: x = 0-based column, y = 0-based row from the top of the image")
json.dump(out, open(os.path.join(W, "avm_wcs.json"), "w"), indent=1)
print(json.dumps({k: out[k] for k in ("avm_id", "credit", "center_radec", "scale_arcsec_per_px", "pa_of_image_up_deg_EofN", "corners_radec")}, indent=1))
