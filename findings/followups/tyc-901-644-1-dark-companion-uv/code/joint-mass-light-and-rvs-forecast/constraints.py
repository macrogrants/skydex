from joint import *
from scipy.optimize import minimize


def profile():
    r = rows("orbit_dr4")[0]
    labels = "ra dec parallax pmra pmdec period t_periastron eccentricity inclination arg_periastron pos_ascending_node semi_major_axis center_of_mass_velocity semi_amplitude_primary".split()
    C = np.eye(14)
    C[np.tril_indices(14, -1)] = arr(r, "correlations")
    C = C + C.T - np.eye(14)
    idx = [2, 5, 7, 8, 11, 13]
    center = np.array([float(r[labels[i]]) for i in idx])
    std = np.array([float(r[labels[i] + "_error"]) for i in idx])
    L = std[:, None] * np.linalg.cholesky(C[np.ix_(idx, idx)])

    def model(x):
        pl, P, e, i, a, K = center + L @ x[:6]
        m, b, _ = reduce(
            P, e, np.radians(i), 0, 0, a, pl + 0.0583081, K, 0.628 + 0.013 * x[-1]
        )
        return m, b, K

    for k in ["dark", "single", "pair", "unequal", "fixed"]:
        if k != "dark":
            q = np.loadtxt(("pair" if k == "fixed" else k) + ".csv", delimiter=",")

        def residual(x):
            m, b, K = model(x)
            target = 0 if k == "dark" else np.interp(m, q[:, 0], q[:, 1])
            return (
                [(b - target) * 100, (m - 1.063) * 10]
                if k == "fixed"
                else [(b - target) * 100]
            )

        sol = minimize(
            lambda x: x @ x,
            np.zeros(7),
            constraints=[dict(type="eq", fun=residual)],
            method="SLSQP",
            options=dict(ftol=1e-10, maxiter=500),
        )
        assert sol.success, sol.message
        print(
            k,
            "chi2",
            round(sol.fun, 3),
            "mass,beta,K",
            np.round(model(sol.x), 5),
            "primary",
            round(0.628 + 0.013 * sol.x[-1], 4),
        )


if __name__ == "__main__":
    profile()
