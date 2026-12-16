"""Box search with either one dip or two similar, separated dips."""

import h5py
import numpy as np
import pandas as pd

from binning import centers, hours, mad, out, root, step


def read():
    with h5py.File(out / "roman_f146_30min.h5") as h:
        arrays = []
        for k in ["flux", "error"]:
            arr = np.empty((len(h["label"]), 83), "f4")
            arr[:, ::2] = h["clean/" + k][:]
            arr[:, 1::2] = h["offset/" + k][:]
            arrays.append(arr)
        return arrays


def scan(y, e):
    n = len(y)
    b = np.nanmedian(y, axis=1)
    noise = np.fmax(np.nanmedian(e, 1), 0.65 * mad(y))
    valid = (np.isfinite(y[:, ::2]).sum(1) >= 32) & (b > 0) & (noise > 0)
    # Conservative floor for very small formal errors. No double-counting of overlapping windows.
    weight = np.where(
        np.isfinite(y) & valid[:, None],
        (noise[:, None] / np.maximum(e, noise[:, None])) ** 2,
        0,
    )
    deficit = np.nan_to_num((b[:, None] - y) / noise[:, None]) * weight
    sw = np.zeros_like(weight)
    sd = np.zeros_like(deficit)
    count = np.zeros_like(weight)
    best = np.zeros((4, n, 5), float)
    rows = np.arange(n)
    for w in range(1, 11):
        end = 83 - 2 * (w - 1)
        sw[:, :end] += weight[:, 2 * (w - 1) :]
        sd[:, :end] += deficit[:, 2 * (w - 1) :]
        count[:, :end] += weight[:, 2 * (w - 1) :] > 0
        good = count[:, :end] >= np.ceil(0.85 * w)
        # Require room for out-of-transit data on either side.
        good[:, :3] = False
        good[:, -3:] = False
        W = sw[:, :end]
        D = sd[:, :end]
        scores = np.where(good, D / np.sqrt(np.maximum(W, 0.001) * (1 + W / 35)), 0)
        for k, sign in enumerate([1, -1]):
            idx = (scores * sign).argmax(1)
            score = scores[rows, idx] * sign
            win = score > best[k * 2, :, 0]
            r = rows[win]
            i = idx[win]
            best[k * 2, r] = np.column_stack(
                [
                    score[r],
                    centers[i] + (w - 1) * step / 2,
                    np.zeros(len(i)),
                    np.full(len(i), w * step),
                    sign * D[r, i] / W[r, i] * noise[r],
                ]
            )
            if w > 6:
                continue
            # For two events search all pairs with both components above 3 and no third center in view.
            r, i = np.where(scores * sign >= 3.0)
            if not len(i):
                continue
            j = np.arange(end)
            t = centers[:end] + (w - 1) * step / 2
            sep = t[None, :] - t[i, None]
            poss = (
                (sep >= max(5.0, w * step * 3))
                & (t[i, None] - sep < 0)
                & (t[None, :] + sep > hours[-1])
                & (scores[r] * sign >= 3)
            )
            q, j = np.where(poss)
            if not len(j):
                continue
            r, i = r[q], i[q]
            u, v = W[r, i], W[r, j]
            a, c = sign * D[r, i] / u, sign * D[r, j] / v
            z = (a * u + c * v) / np.sqrt((u + v) * (1 + (u + v) / 35))
            z[
                np.abs(a - c)
                > np.maximum(3 * np.sqrt(1 / u + 1 / v), 0.45 * np.maximum(a, c))
            ] = 0
            win = z > best[2 * k + 1, r, 0]
            r, i, j, z, u, v, a, c = (x[win] for x in (r, i, j, z, u, v, a, c))
            if not len(r):
                continue
            order = np.argsort(-z)
            _, p = np.unique(r[order], return_index=True)
            l = order[p]
            best[2 * k + 1, r[l]] = np.column_stack(
                [
                    z,
                    t[i],
                    t[j],
                    np.full(len(r), w * step),
                    (a * u + c * v) / (u + v) * noise[r],
                ]
            )[l]
    return valid, b, noise, best


def search(y, e):
    chunks = [scan(y[j : j + 4096], e[j : j + 4096]) for j in range(0, len(y), 4096)]
    valid, b, noise = [np.concatenate([x[i] for x in chunks]) for i in range(3)]
    best = np.concatenate([x[3] for x in chunks], axis=1)
    return valid, b, noise, best


if __name__ == "__main__":
    y, e = read()
    s = pd.read_csv(root / "sources.csv")
    valid, b, noise, best = search(y, e)
    print("searched", valid.sum())
    table = dict(label=s.label, eligible=valid, baseline=b, noise=noise)
    for k, name in enumerate(["single", "pair", "bright", "brightpair"]):
        for key, v in zip(
            ["score", "t1_h", "t2_h", "width_h", "depth_dn_s"], best[k].T
        ):
            table[name + "_" + key] = v
        print(
            name,
            [
                (lim, int((best[k, :, 0] >= lim).sum()))
                for lim in [5, 6, 7, 8, 10, 15, 20, 30]
            ],
        )
    pd.DataFrame(table).to_csv(out / "box_search.csv", index=False, float_format="%.8g")
