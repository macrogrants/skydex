from paper import *

out = []
for mode in ["parent", "pysis", "diapl"]:
    D = original() if mode == "parent" else prep(mode)
    for adj in [False, True]:
        if adj and mode == "parent":
            continue
        if adj:
            dt, te, u = z0["dt"], z0["te"], z0["u"]
            zz = A(((D[0] - dt) / te) ** 2 + u * u)
            S = []
            for j, (i, Y, W) in enumerate(D[2]):
                r, _, _ = linear(Y, W.diagonal(), zz[i])
                sc = np.sqrt(np.mean(r**2)) if j < 3 else 1
                S.append((i, Y, W / sc))
            D = (*D[:2], S, *D[3:])
        for k, m in [
            ("zero", 0),
            ("photo", 0),
            ("dark", 0),
            ("dark", 1),
            ("dark", 1.5),
            ("dark", 3),
            ("ms1", 1.15),
            ("ms2", 2.5),
        ]:
            z = fit(D, k, m)
            if k == "zero":
                z0 = z
            if k in ["zero", "photo"]:
                for f in ["M", "theta", "al", "mu", "dl", "muhel", "pahel", "plx"]:
                    z.pop(f)
            out.append(dict(mode=mode, rescale=adj, kind=k, mass=m, **z))
            print(
                mode,
                adj,
                k,
                m,
                round(z["chi"], 3),
                round(z.get("M", 0), 3),
                round(z["fs"], 3),
                flush=True,
            )
pd.DataFrame(out).to_csv("weights.csv", index=False)
