"""Search for moved sources; use negative controls with a low fixed-position flux ratio."""

from register import *
from photutils.aperture import CircularAperture, CircularAnnulus

ref = np.load("ref.npz")["loc"]
df = pd.read_csv("local_field.csv")


def load_frame(f):
    d, o, w, loc, h = hstdat(f)
    A, n, rms = fit_map(ref, loc, lim=1.0, blur=0.05, minrad=0.038)
    zp = -2.5 * np.log10(h["PHOTFLAM"]) - 5 * np.log10(h["PHOTPLAM"]) - 2.408
    return (
        d,
        o,
        w,
        (loc - A[2]) @ np.linalg.inv(A[:2]),
        A,
        10 ** (-0.4 * (zp - 25.953794)),
    )


def phot(data, xy):
    d, o, w, loc, A, factor = data
    c = topix(w, xy @ A[:2] + A[2]) - o
    ap = CircularAperture(c, r=2.1)
    ann = CircularAnnulus(c, r_in=6.5, r_out=10.5)
    bk = np.array([np.nanmedian(m.get_values(d)) for m in ann.to_mask(method="center")])
    a = ap.do_photometry(np.isfinite(d).astype(float))[0]
    flux = (ap.do_photometry(np.nan_to_num(d, nan=0))[0] - bk * a) * factor
    flux[a / ap.area < 0.80] = np.nan
    return flux


early = [load_frame(f) for f in folder("j8*flc.fits")]
late = [load_frame(f) for f in folder("jez*flc.fits")]
primary = late[1][3]
distance = radius(primary)
sel = distance < 21
primary = primary[sel]
seps, ids = cKDTree(late[3][3]).query(primary)
primary = (primary[seps < 0.045] + late[3][3][ids[seps < 0.045]]) * 0.5
q = cKDTree(primary)
ixs = [26, 3, 8, 28, 56]
for i in ixs:
    row = df.loc[i]
    qpos = row[["x", "y"]].values
    dist, k = q.query(qpos)
    flux = np.nanmedian([phot(d, [primary[k]])[0] for d in late])
    print(
        "check",
        i,
        "2003",
        qpos.round(3),
        "2023 nearest peak shift",
        np.round(primary[k] - qpos, 3),
        round(dist, 3),
        "fixed %.3f recovered %.3f" % (row["ratio_2.1"], flux / row["j8_2.1"]),
    )
denom = df.loc[26, "j8_2.1"]
f1 = np.nanmedian([phot(d, primary) for d in early], axis=0)
f2 = np.nanmedian([phot(d, primary) for d in late], axis=0)
sep0, ix0 = cKDTree(ref).query(primary)
out = pd.DataFrame(
    dict(
        east=primary[:, 0],
        north=primary[:, 1],
        r=radius(primary),
        y2003=f1,
        y2023=f2,
        rel=f2 / denom,
        sep_to_03=sep0,
        origin_e=ref[ix0, 0],
        origin_n=ref[ix0, 1],
    )
).sort_values("r")
out.to_csv("motion_candidates.csv", index=False)
print("matched peaks", len(out))
print(out[(out.r < 3) & (out.rel > 0.15)].round(3).to_string())
for rad in [1, 3, 5, 10, 20]:
    sub = out[(out.rel >= 0.5) & (out.r < rad)]
    print(rad, "within range/moved", len(sub), len(sub[sub.sep_to_03 > 0.065]))
print(out[(out.sep_to_03 > 0.065) & (out.rel >= 0.5)].round(3).to_string())
