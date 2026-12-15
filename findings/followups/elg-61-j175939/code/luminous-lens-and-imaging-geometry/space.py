from joint import *


def exact():
    data = []
    for r in rows("ASTROMETRY"):
        if not r["obs_time_bary_corr"]:
            continue
        t = (
            np.nanmedian(np.fromstring(r["obs_time_tcb"].strip("()"), sep=","))
            / 8.64e13
            + float(r["obs_time_bary_corr"]) / 8.64e13
        )
        a = np.radians(
            np.nanmedian(np.fromstring(r["scan_pos_angle"].strip("()"), sep=","))
        )
        s, c = np.sin(a), np.cos(a)
        al, ac = float(r["parallax_factor_al"]), float(r["parallax_factor_ac"])
        data.append([t, c * al + s * ac, s * al - c * ac])
    data = np.array(data)
    D = list(prepare("fresh"))
    T = D[0] + t0
    n = D[2]
    matched = np.abs(T[n:, None] - data[:, 0])
    assert matched.min(1).max() < 0.001
    offsets = data[matched.argmin(1), 1:].T + pos(T[n:])[0]
    print("Gaia-Earth rms AU", np.mean(offsets**2, axis=1) ** 0.5)
    assert abs(offsets).max() < 0.03
    D[1][:, n:] += offsets
    return D


if __name__ == "__main__":
    D = exact()
    with open(root / "space.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(
            "mode,kind,mass,chi,I,G,AL,dt,te,u,phi,th,pe,dl,fi,fg,mu,lg,li,lk".split(
                ","
            )
        )
        for kind in ["free", "dark", "MS", "MSdust"]:
            for M in (
                [0.3, 0.5, 0.6, 0.7, 0.8, 0.9, 1, 1.2]
                if kind.startswith("MS")
                else [0.6, 1, 1.4, 2, 3, 5, 8, 15, 0]
            ):
                result = fit(D, M, kind, True)
                out.writerow(["space", kind, M, *result])
                f.flush()
                print(kind, M, round(result[0], 4), flush=True)
