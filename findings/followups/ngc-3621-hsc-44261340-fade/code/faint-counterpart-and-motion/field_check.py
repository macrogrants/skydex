"""Compare same-aperture ACS and Ks changes for the published optical controls.
Run in the full audit workspace after run.py, with its code directory on PYTHONPATH.
"""

from register import *
from ks import img, ph
from photutils.aperture import CircularAperture, CircularAnnulus

df = pd.read_csv("opt_controls.csv")
xy = df[["x", "y"]].values
center = radius(xy) < 0.01
ref = np.load("ref.npz")["loc"]
results = {}
for f in folder("*flc.fits"):
    h0 = fits.getheader(f)
    if "814" not in (h0["FILTER1"] + h0["FILTER2"]):
        continue
    d, o, w, loc, h = hstdat(f)
    A, n, rms = fit_map(ref, loc, lim=1.0, blur=0.05, minrad=0.038)
    zp = -2.5 * np.log10(h["PHOTFLAM"]) - 5 * np.log10(h["PHOTPLAM"]) - 2.408
    positions = topix(w, xy @ A[:2] + A[2]) - o
    ann = CircularAnnulus(positions, r_in=6.5, r_out=10.5)
    bk = np.array([np.nanmedian(m.get_values(d)) for m in ann.to_mask(method="center")])
    for r in (1.6, 2.1, 2.6, 3.1):
        ap = CircularAperture(positions, r=r)
        v = ap.do_photometry(np.nan_to_num(d, nan=0))[0]
        a = ap.do_photometry(np.isfinite(d).astype(float))[0]
        rate = (v - bk * a) * 10 ** (-0.4 * (zp - 25.953794))
        rate[a / ap.area < 0.80] = np.nan
        results.setdefault((f[:2], r), []).append(rate)
for r in (1.6, 2.1, 2.6, 3.1):
    for fid in ["j8", "je"]:
        v = np.array(results[(fid, r)])
        med = np.nanmedian(v, axis=0)
        med[np.isfinite(v).sum(axis=0) < 3] = np.nan
        df[f"{fid}_{r}"] = med
    df[f"ratio_{r}"] = df[f"je_{r}"] / df[f"j8_{r}"]
df["ks04"] = np.nan
ok = np.abs(xy).max(axis=1) < 17.0
for epoch, ff in [
    ("ks04", "stack_2004*Ks*.npz"),
    ("ks13a", "stack_2013-01-01*Ks_10.0.npz"),
    ("ks13b", "stack_2013-01-02*Ks_10.0.npz"),
]:
    f = folder(ff)[0]
    tab = pd.read_csv("ks.csv")
    gain = tab.loc[tab.group == f, "gain"].iloc[0]
    df.loc[ok, epoch] = ph(img(f), xy[ok] / 0.12 + 165, 0.3) / gain
for k in ["ks13a", "ks13b"]:
    df[k + "_ratio"] = df[k] / df.ks04
cols = [
    "x",
    "y",
    "vi",
    "rel",
    "j8_2.1",
    "je_2.1",
    "ratio_2.1",
    "ks04",
    "ks13a_ratio",
    "ks13b_ratio",
]
print("Target")
print(df.loc[center, cols].round(3).to_string())
for c in [0.08, 0.10, 0.13, 0.2]:
    sel = (df.vi > 0) & (df.vi < c) & (df.rel > 0.4) & (df.rel < 2.5) & (~center)
    print("color", c, "selected", sel.sum())
    for r in (1.6, 2.1, 2.6, 3.1):
        q = df.loc[sel, f"ratio_{r}"].dropna()
        print(
            "r, N, min, median, max, target",
            r,
            len(q),
            np.round(
                [q.min(), q.median(), q.max(), df.loc[center, f"ratio_{r}"].iloc[0]], 4
            ),
        )
    if c == 0.13:
        print(df.loc[sel, cols].sort_values("ratio_2.1").round(3).to_string())
        print("Ks bright match:")
        print(
            df.loc[sel & (df.ks04 > 25), cols]
            .sort_values("ks13b_ratio")
            .round(3)
            .to_string()
        )
sel = (df.rel > 0.4) & ~center
print("all rel>.4, incl different colors", df.loc[sel, "ratio_2.1"].count())
print(df[sel].nsmallest(4, "ratio_2.1")[cols].round(3).to_string())
df.to_csv("local_field.csv", index=False)
