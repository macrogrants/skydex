from basis import *
import pandas as pd, time, sys


def read(parts):
    a = pd.concat([pd.read_csv(f"d24_{i}.csv") for i in parts], ignore_index=True)
    assert a["source_id"].is_unique
    mag = a.phot_g_mean_mag.where(a.unreliable_g == False).fillna(a.raw_g_mean_mag)
    print("total", len(a), sum(mag <= 20.5), "unreliable", sum(a.unreliable_g == True))
    assert len(a) == 2827696 and sum(mag <= 20.5) == 1677317
    return a.loc[mag <= 20.5].assign(mag=mag[mag <= 20.5]).reset_index(drop=True)


def white(t):
    u, e, n = tri(t.ra.values, t.dec.values)
    r = t.pmra_pmdec_corr.values
    W = np.zeros((len(t), 2, 2))
    W[:, 0, 0] = 0.001 / t.pmra_error.values
    W[:, 1, 1] = 0.001 / t.pmdec_error.values / np.sqrt(1 - r * r)
    W[:, 1, 0] = -W[:, 0, 0] * r / np.sqrt(1 - r * r)
    y = np.einsum("bij,bj->bi", W, t[["pmra", "pmdec"]].values * 1e3)
    return u, e, n, W, y


def solve(t, L=10):
    u, e, n, W, y = white(t)
    k = 2 * L * (L + 2)
    N = len(y)
    step = 12500
    sections = [slice(i, min(N, i + step)) for i in range(0, N, step)]
    A = np.zeros((k, k))
    b = np.zeros(k)
    d = np.linalg.norm(y, axis=1)
    use = d < 3 * np.median(d)

    def design(ix):
        return (W[ix] @ vsh(u[ix], e[ix], n[ix], L)).reshape(-1, k)

    if Path("design.bin").exists():
        raise FileExistsError("Use a clean working directory")
    X = np.memmap("design.bin", dtype="float32", mode="w+", shape=(N, 2, k))
    for ix in sections:
        x = design(ix)
        X[ix] = x.reshape(-1, 2, k)
        mask = np.repeat(use[ix], 2)
        x = x[mask]
        A += x.T @ x
        b += x.T @ y[ix].ravel()[mask]
    print("normal", time.ctime(), use.sum(), flush=True)
    r = y.copy()
    for it in range(12):
        p = np.linalg.solve(A, b)
        for ix in sections:
            r[ix] = y[ix] - np.einsum("ijk,k->ij", X[ix], p)
        d = np.linalg.norm(r, axis=1)
        upd = d < 3 * np.median(d)
        diff = upd != use
        print(it, p[:3], p[6:16], sum(upd), diff.sum(), flush=True)
        if not diff.any():
            break
        x = design(diff)
        sgn = (upd[diff] * 2.0 - 1).repeat(2)
        A += x.T @ (x * sgn[:, None])
        b += x.T @ (sgn * y[diff].ravel())
        use = upd
    assert not diff.any()
    cov = np.linalg.inv(A)
    # partial influence for dipole and l2, robust empirical sandwich
    H = np.empty((N, 2, 16))
    for ix in sections:
        H[ix] = (X[ix].reshape(-1, k).astype(float) @ cov[:, :16]).reshape(-1, 2, 16)
    H[~use] = 0.0
    scores = np.einsum("nik,ni->nk", H, r)
    V = scores.T @ scores
    print("formal, sandwich", np.sqrt(cov.diagonal()[:16]), np.sqrt(V.diagonal()))
    np.savez("full", p=p, cov=cov, V=V)
    np.savez("response", u=u, H=np.swapaxes(W, 1, 2) @ H, scores=scores)
    np.savez("stars", u=u, e=e, n=n, y=y, W=W, use=use, mag=t.mag.values)
    del X
    Path("design.bin").unlink()


if __name__ == "__main__":
    solve(read(range(int(sys.argv[1]) if len(sys.argv) > 1 else 24)))
