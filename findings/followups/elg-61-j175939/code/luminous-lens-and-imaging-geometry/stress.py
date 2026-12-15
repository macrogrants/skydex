from joint import *
from post import predict
from astropy.timeseries import LombScargle


def fits():
    D = list(prepare("parent"))
    for case in ["tail omitted", "BP days", "parallax-free-phot"]:
        F = D.copy()
        if case == "tail omitted":
            F[5] = F[5].copy()
            F[5][F[0][: F[2]] > 290] = 0
        elif case == "BP days":
            P = rows("PHOTOMETRY")
            bad = [
                float(r["g_obs_time"])
                for r in P
                if r["bp_mag"] and abs(float(r["bp_mag"]) - 18.953) > 0.5
            ]
            F[-1] = F[-1].copy()
            F[-1][np.min(abs(F[0][F[2] + F[3] :, None] + t0 - bad), axis=1) < 0.6] = 1e6
        else:
            F[1] = F[1].copy()
            F[1][:, : F[2] + F[3]] = 0
        scores = [fit(F, n, "free")[0] for n in [1, 1.4, 2, 3, 5, 15, 0]]
        ms = fit(F, 0.8, "MS")[0]
        print(
            case,
            "delta chi at 1 1.4 2 3 5 15 inf, MS0.8",
            np.round(np.r_[scores, ms] - min(scores), 3),
        )


def photcheck():
    t, m, err, see, sky = full_ogle().T
    dt = t - 2457379.59
    good = (err < 0.05) & (abs(m - 16.55) < 0.35)
    for label, ok in [
        ("all", good),
        ("good seeing", good & (see <= 5.28)),
        ("poor seeing", good & (see > 5.28)),
    ]:
        amp = 2.5 * np.log10(1 + 0 * dt)
        r = (dt / 61) ** 2 + 1.535**2
        amp = 2.5 * np.log10((r + 2) / np.sqrt(r * (r + 4)))
        mat = np.c_[np.ones(len(t)), -amp, see - 5.28, sky / 1000]
        b = np.linalg.lstsq(mat[ok], m[ok], rcond=None)[0]
        print(label, "intercept template seeing sky", b)
        if label == "all":
            r = m - mat @ b
            ls = LombScargle(t[ok], r[ok])
            print(
                "13.581 day residual sinusoid",
                np.linalg.norm(ls.model_parameters(1 / 13.581)[1:]),
            )
    print("last 25 days", sum(dt > 290), np.median(m[dt > 290]))
    for r in csv.DictReader(open(root / "profiles.csv")):
        if r["mode"] == "parent" and (
            (r["kind"] == "free" and r["mass"] in ("1.4", "5"))
            or r["kind"] == "MS"
            and r["mass"] in ("0.6", "0.8", "1.0")
        ):
            dt, te, u, phi, th, pe = [float(r[k]) for k in "dt te u phi th pe".split()]
            z, p = predict(dt, te, u, np.deg2rad(phi), th, pe, 2027.5)
            print(
                "mid 2027",
                r["kind"],
                r["mass"],
                z,
                p,
                z * np.sin(np.deg2rad(p)),
                z * np.cos(np.deg2rad(p)),
            )


if __name__ == "__main__":
    photcheck()
    fits()
