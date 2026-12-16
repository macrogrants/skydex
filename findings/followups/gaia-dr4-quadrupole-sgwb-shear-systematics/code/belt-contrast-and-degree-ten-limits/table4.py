from response import *

# Klioner et al. Table 4 in printed order
x = np.array([1.378, 0.429, -0.99, -0.742, 1.197, -0.232, -0.321, 0.832, -1.106, 0.435])
rows = [
    [0.236],
    [0.0067, 0.166],
    [0.0782, 0.0107, 0.278],
    [0.0632, -0.0498, 0.0502, 0.154],
    [0.0168, 0.0385, 0.00635, 0.00965, 0.234],
    [0.00652, 0.00882, -0.00695, -0.000269, 0.0219, 0.181],
    [-0.0163, -0.00107, -0.0229, -0.00246, 0.00317, 0.0186, 0.163],
    [0.0097, 0.0182, 0.0104, 0.01, 0.0442, 0.0338, 0.0152, 0.216],
    [0.00513, -0.000337, -0.00984, -0.00411, 0.00752, 0.0205, -0.0507, -0.00558, 0.176],
    [
        -0.0355,
        -0.0144,
        -0.0741,
        -0.0174,
        -0.00884,
        0.0153,
        0.0953,
        0.011,
        -0.00603,
        0.335,
    ],
]
V = np.zeros((16, 16))
for j, row in enumerate(rows):
    V[j + 6, 6 : j + 7] = row
    V[6 : j + 7, j + 6] = row
p = np.loadtxt("seed.csv", delimiter=",")[0]
np.set_printoptions(precision=7)
print("max abs difference", abs(p[6:] - x).max())
p[6:] = x
dat = load(690)
u, e, n, y, s, b = dat
X = vsh(u, e, n).reshape(len(y), -1)
C = kernel(*dat) - np.diag(s * s)
T = fit(X, y, np.diag(s * s), b >= 0)
for name, D in [("white", 0.0), ("proxy", T @ C @ T.T)]:
    print(name, np.round(metrics(p, V + D)[1:], 7))
w = np.loadtxt("projected.csv", delimiter=",").reshape(-1,16,16)
v, extra = w[1], w[-1]
for name, D in [("response", v), ("response and cell nugget", v + extra)]:
    print(name, np.round(metrics(p, V + D)[1:], 7))
