"""Functions used by the other scripts."""
import numpy as np
def shared(Y, like, k, n):
    """The n strongest changes in time shared by the stars marked in `like` (star 0 = target and star k itself are never used). Y: stars x images, each star divided by its median."""
    m = like.copy(); m[0] = m[k] = False; X = Y[m] - Y[m].mean(1)[:, None]; return np.linalg.svd(X / X.std(1)[:, None], full_matrices=False)[2][:n]
def design(t, S, deg): x = t - t.mean(); return np.column_stack([x ** d for d in range(deg + 1)] + list(S))
def rest(y, A, fit): return y - A @ np.linalg.lstsq(A[fit], y[fit], rcond=None)[0]    # fitted on the images `fit`, removed from all
def dip(t, mid, length, edge, minutes):                                              # depth 1, straight edges, averaged over the exposure
    o = ((np.arange(7) + .5) / 7 - .5) * minutes / 1440; return np.mean([np.clip((length / 2 - np.abs(t + d - mid)) / edge, 0, 1) for d in o], 0)
def fitdip(y, t, A, mids, lengths, edges, minutes):
    """Best (chi2, middle, length, edge, depth) of a dip on top of the design A."""
    Q = np.linalg.qr(A)[0]; r = y - Q @ (Q.T @ y); best = (9e9,)
    for l in lengths:
        for e in edges:
            for m in mids:
                f = dip(t, m, l, e, minutes); f = f - Q @ (Q.T @ f); n = f @ f
                if n > 0 and r @ r - (f @ r) ** 2 / n < best[0]: best = (r @ r - (f @ r) ** 2 / n, m, l, e, -(f @ r) / n)
    return best
spread = lambda v: 1.4826 * np.median(np.abs(v - np.median(v)))
