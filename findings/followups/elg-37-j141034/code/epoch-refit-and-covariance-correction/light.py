from audit import *

for k in "AB":
    path = root / ("zt" + k + "clean.csv")
    for band in "gri":
        f = root / ("zt" + band + ".csv")
        if k == "A" and f.exists():
            src = f
        elif path.exists():
            src = path
        else:
            continue
        rows = [
            r
            for r in csv.DictReader(open(src))
            if r["filtercode"] == "z" + band and int(r["catflags"]) == 0
        ]
        if not rows:
            continue
        y = np.array([float(r["mag"]) for r in rows])
        err = np.array([float(r["magerr"]) for r in rows])
        t = np.array([float(r["mjd"]) for r in rows])
        x = np.c_[np.cos(t * 2 * np.pi / P), np.sin(t * 2 * np.pi / P), np.ones(len(y))]
        keep = abs(y - np.median(y)) < 5 * np.median(abs(y - np.median(y)))
        amp = np.linalg.norm(np.linalg.lstsq(x[keep], y[keep], rcond=None)[0][:2])
        print(
            k,
            band,
            "n,MAD,median reported uncertainty,clean sinusoid semi-amplitude",
            len(y),
            np.median(abs(y - np.median(y))),
            np.median(err),
            amp,
        )
