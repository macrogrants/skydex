from refit import *
from itertools import permutations

D = get("A")
fit, opt, design = solve(D)


def fun(z):
    return design(z[5:8]) @ np.r_[z[:5], TI(*z[8:])] / D[:, 5]


J = approx_derivative(fun, np.r_[fit(v0)[0][:5], v0, i, w, node, axis])
C = np.linalg.inv(J.T @ J)
sd = np.sqrt(C.diagonal())
F = C / np.outer(sd, sd)
R = np.eye(12)
R[np.tril_indices(12, -1)] = np.fromstring(o["correlations"].strip("()"), sep=",")
R += np.tril(R, -1).T


def cost(p):
    idx = [0, 1, 4, 2, 3] + list(p)
    return np.linalg.norm(F[np.ix_(idx, idx)] - R)


for p in sorted(permutations(range(5, 12)), key=cost)[:3]:
    print(cost(p), p, ["P T e inc w node a".split()[l - 5] for l in p])
print("F", F[5:, :5].round(2), "R", R[5:, :5].round(2))
