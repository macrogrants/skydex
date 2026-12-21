from model import *
import json


def original():
    t, a, pf, y, e, *_ = np.delete(np.array(B["transits"]), 16, axis=0).T
    a = np.radians(a)
    X = base(t, a, pf, "35")
    ss = [np.array(i) for i in B["kmt_daily"].values()]
    g = np.array([r for r in B["gaia_phot"] if r[3] < 16.90], float)
    sol = np.vstack(
        [i[:, -2:] for i in ss + [g, np.delete(np.array(B["transits"]), 16, axis=0)]]
    ).T
    ts = np.r_[np.concatenate([i[:, 0] - 5197.5 for i in ss]), g[:, 0], t] - t0
    j = 0
    S = []
    for i, sc in zip(ss, [1.082, 1.127, 1.181]):
        S.append((slice(j, j + len(i)), i[:, 1], np.diag(1 / i[:, 2] / sc)))
        j += len(i)
    S.append(
        (slice(j, j + len(g)), g[:, 1], np.diag(1 / np.hypot(g[:, 2], 0.006 * g[:, 1])))
    )
    return ts, sol, S, t, a, X, y, e * 1.346


if __name__ == "__main__":
    d = json.load(open("results.json"))["coupled_and_luminous_lens_audit"]
    print(list(B["kmt_daily"]))
    print({k: v for k, v in d["transit_clean57_5p35_dark"].items() if k != "profile"})
    for j in [1, 2]:
        for a in d["luminous_lens_dominik_sahu_clean57"]["profile_%dMS" % j]:
            if a["M_L_msun"] in ([1, 1.15] if j == 1 else [2.5]):
                print(a)
