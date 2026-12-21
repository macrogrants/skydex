from register import *
from photutils.aperture import CircularAperture, CircularAnnulus

ref = np.load("ref.npz")["loc"]
rows = []
for f in folder("*flc.fits"):
    if "814" not in str(fits.getheader(f)["FILTER1"]) + str(
        fits.getheader(f)["FILTER2"]
    ):
        continue
    d, o, w, loc, h = hstdat(f)
    A, n, rms = fit_map(ref, loc, lim=1.0, blur=0.05, minrad=0.038)
    zp = -2.5 * np.log10(h["PHOTFLAM"]) - 5 * np.log10(h["PHOTPLAM"]) - 2.408
    positions = topix(w, [[0, 0] @ A[:2] + A[2], [-0.0643, 0.2774] @ A[:2] + A[2]]) - o
    p = positions[0]
    print(f, n, rms.round(4), A[2].round(3), (p + o).round(2), zp)

    def phot(positions, r):
        ann = CircularAnnulus(positions, r_in=6.5, r_out=10.5)
        bk = np.array(
            [np.nanmedian(m.get_values(d)) for m in ann.to_mask(method="center")]
        )
        ap = CircularAperture(positions, r=r)
        s = ap.do_photometry(np.nan_to_num(d, nan=0))[0]
        a = ap.do_photometry(np.isfinite(d).astype(float))[0]
        return (s - bk * a) * 10 ** (-0.4 * (zp - 25.953794))

    row = [f]
    for r in [1.6, 2.1, 2.6, 3.1]:
        v = phot(positions, r)
        row.extend(v.tolist())
    print(np.round(row[1:], 3))
    rows.append(row)
    g = grid(90, 0.024)
    xy = topix(w, g.reshape(-1, 2) @ A[:2] + A[2]).reshape(g.shape) - o
    np.save(
        f[:-5],
        sample(np.nan_to_num(d, nan=np.nanmedian(d)), xy)
        - np.nanmedian(d[600:680, 600:680]),
    )
df = pd.DataFrame(
    rows,
    columns=["frame"]
    + [f"{s}_{r}" for r in (1.6, 2.1, 2.6, 3.1) for s in ["target", "neighbor"]],
)
df.to_csv("acs.csv", index=False)
m = df.groupby(df.frame.str[:2]).median(numeric_only=True)
print(m.to_string())
print(2.5 * np.log10(m.iloc[0] / m.iloc[1]))
