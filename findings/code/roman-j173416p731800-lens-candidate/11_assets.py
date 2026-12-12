"""Cutouts (512 x 512 WebP) and small tables for one candidate, for a Skydex draft.
usage: 11_assets.py <prog> <cell> <idx> <outdir> <tag> <seg:name,seg:name,...>
Writes <tag>_color.webp, <tag>_resid.webp, <tag>_<bluest>_image.webp, <tag>_resid_f158_half{A,B}.webp,
<tag>_segments.csv (every detected residual segment, named ones first), <tag>_plot.json (AB magnitudes per filter) and
<tag>_orient.txt (angle of north in the cutout, from a linear fit to the stored target positions of the cell).
Cutouts are 121 x 121 px (6.66") enlarged bicubically, cutout +y up and +x to the right (close to north up, east left)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, warnings
import numpy as np, pandas as pd
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lenslib as L, viewlib as V
warnings.filterwarnings("ignore")
WAVE = dict(f062=0.620, f087=0.869, f106=1.060, f129=1.293, f158=1.577, f184=1.842, f213=2.125)
CROP = 60


def grey(a, s, lo, hi):
    g = (np.clip((np.nan_to_num(a / s) - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)
    return np.dstack([g, g, g])


def save(im, path):
    c = L.HS
    p = Image.fromarray(im[c - CROP:c + CROP + 1, c - CROP:c + CROP + 1][::-1]).resize((512, 512), Image.BICUBIC)
    p.save(path, "WEBP", quality=82)
    assert os.path.getsize(path) < 150000, path


def main():
    prog, cell, idx, out, tag = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5]
    names = dict((int(k), v) for k, v in (p.split(":") for p in sys.argv[6].split(",")))
    os.makedirs(out, exist_ok=True)
    z = np.load("work/lens/cut/%s/%s.npz" % (prog, cell), allow_pickle=True)
    filts = [str(f) for f in z["filts"]]; cut = z["cut"][idx]; tab = pd.DataFrame(z["tab"]); t = tab.iloc[idx]
    a = L.analyze(cut, filts, keep_maps=True); M = a["M"]
    use = sorted(a["use"], key=lambda i: int(filts[i][1:]))
    u3 = use if len(use) <= 3 else [use[0], use[len(use) // 2], use[-1]]
    so = [M[(i, 0)]["so"] for i in u3]; c = L.HS
    pk = np.nanmax([np.nanpercentile(cut[i, 0][c - 3:c + 4, c - 3:c + 4] / s_, 50) for i, s_ in zip(u3, so)])
    P = os.path.join(out, tag)
    save(V.rgb_of([cut[i, 0] for i in u3], so, soft=max(60.0, 0.6 * pk)), P + "_color.webp")
    save(V.rgb_of([M[(i, 0)]["res"] for i in u3], so, soft=max(12.0, 0.04 * pk)), P + "_resid.webp")
    b = use[0]
    save(grey(cut[b, 0], M[(b, 0)]["so"], -2, 40), P + "_%s_image.webp" % filts[b])
    d = filts.index("f158")
    for h, nm in ((1, "A"), (2, "B")):
        if (d, h) in M:
            save(grey(M[(d, h)]["res"], M[(d, h)]["so"], -3, max(8, 0.02 * pk / 1.4)), P + "_resid_f158_half%s.webp" % nm)
    # orientation: linear fit of (ra, dec) against (x, y) over the cell's stored targets
    cd = np.cos(np.radians(t.dec))
    A = np.c_[tab.x - t.x, tab.y - t.y, np.ones(len(tab))]
    ce = np.linalg.lstsq(A, (tab.ra - t.ra) * cd * 3600, rcond=None)[0]      # east offset, arcsec
    cn = np.linalg.lstsq(A, (tab.dec - t.dec) * 3600, rcond=None)[0]         # north offset, arcsec
    rot = np.degrees(np.arctan2(cn[0], cn[1]))                               # angle of north from +y towards +x (west)
    res = np.hypot(A @ ce - (tab.ra - t.ra) * cd * 3600, A @ cn - (tab.dec - t.dec) * 3600)
    with open(P + "_orient.txt", "w") as f:
        f.write("cell %s target %d: d(east)/dx %.5f d(east)/dy %.5f d(north)/dx %.5f d(north)/dy %.5f arcsec/px\n" % (cell, idx, ce[0], ce[1], cn[0], cn[1]))
        f.write("north is %.2f deg from the cutout +y axis towards +x (right in the images); +x is %s; linear-fit residual over the cell max %.3f arcsec (%d targets)\n"
                % (rot, "west" if ce[0] < 0 else "east", res.max(), len(tab)))
    rows = []
    for j, s in enumerate(a["segs"]):
        e, n = ce[0] * s["x"] + ce[1] * s["y"], cn[0] * s["x"] + cn[1] * s["y"]
        r = dict(seg=j, name=names.get(j, ""), r_arcsec=s["r"] * L.PIX, pa_deg_E_of_N=np.degrees(np.arctan2(e, n)), dE_arcsec=e, dN_arcsec=n,
                 ra=t.ra + e / cd / 3600, dec=t.dec + n / 3600, npix=s["npix"], tang_len_arcsec=s["lt"] * L.PIX if "lt" in s else np.nan,
                 rad_width_arcsec=s["wr"] * L.PIX if "wr" in s else np.nan, elong_tang_over_rad=s["ep"], subtended_deg=s["dth"], sn_det=s["sn_det"])
        for i in use:
            f = filts[i]; fl, er = s["f_" + f], s["e_" + f]
            r["nJy_" + f] = fl; r["err_" + f] = er
            r["ab_" + f] = 31.4 - 2.5 * np.log10(fl) if fl > 0 else np.nan
            r["snA_" + f] = s.get("snA_" + f, np.nan); r["snB_" + f] = s.get("snB_" + f, np.nan)
        r["col_%s_f158" % a["bname"]] = s["col"] if abs(s["col"]) < 90 else np.nan; r["col_err"] = s["ecol"]
        r["col_minus_galaxy"] = s["dcol"] if abs(s["dcol"]) < 90 else np.nan
        rows.append(r)
    seg = pd.DataFrame(rows)
    seg = pd.concat([seg[seg.name != ""], seg[seg.name == ""]])
    seg.round(4).to_csv(P + "_segments.csv", index=False)
    series = [dict(label="Deflector (r = 0.6\" aperture)", color="#d97706", style="line+points",
                   points=[[WAVE[filts[i]], round(float(31.4 - 2.5 * np.log10(z["apm"][idx][i])), 3)] for i in use])]
    cols = ["#2563eb", "#7c3aed", "#059669", "#06b6d4"]
    for k, (j, nm) in enumerate(names.items()):
        s = a["segs"][j]
        pts = [[WAVE[filts[i]], round(float(31.4 - 2.5 * np.log10(s["f_" + filts[i]])), 3), round(float(1.0857 * s["e_" + filts[i]] / s["f_" + filts[i]]), 3)]
               for i in use if s["f_" + filts[i]] > 0]
        series.append(dict(label="%s (r = %.2f\")" % (nm, s["r"] * L.PIX), color=cols[k % 4], style="line+points", points=pts))
    json.dump(dict(galaxy=dict(ra=float(t.ra), dec=float(t.dec), mag15_f158=float(t.mag15), q=float(a["q"]), pa_cutout_deg=float(a["pa"]),
                               core_colour=float(a["gcol"]), colour_filter=a["bname"], machine_grade=a["grade"], visits=dict(zip(filts, [int(v) for v in z["nvis"]]))),
                   series=series), open(P + "_plot.json", "w"), indent=1)
    print(open(P + "_orient.txt").read()); print(seg.round(3).T.to_string()); print(json.dumps(series)[:1500])


if __name__ == "__main__":
    main()
