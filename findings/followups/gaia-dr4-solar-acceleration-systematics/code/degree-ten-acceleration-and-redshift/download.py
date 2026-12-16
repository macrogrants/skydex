from split import *
from verify import p
import numpy as np


def ok(f, n):
    return f.exists() and f.read_bytes().count(b"\n") == 1 + n


def download(i):
    f = pathlib.Path(f"d24_{i}.csv")
    if ok(f, p[2 * i] + p[2 * i + 1]):
        return
    if not f.exists():
        piece(i, 24)
    if ok(f, p[2 * i] + p[2 * i + 1]):
        return
    parts = []
    for j in (2 * i, 2 * i + 1):
        g = pathlib.Path(f"d48_{j}.csv")
        if not ok(g, p[j]):
            for retry in range(3):
                pre = f"retry{retry}_"
                g = pathlib.Path(f"{pre}48_{j}.csv")
                piece(j, 48, pre=pre)
                if ok(g, p[j]):
                    break
        assert ok(g, p[j]), j
        parts.append(g.read_bytes())
    f.write_bytes(parts[0] + parts[1].split(b"\n", 1)[1])


if __name__ == "__main__":
    assert len(p) == 48 and sum(p.values()) == 2827696
    with cf.ThreadPoolExecutor(3) as pool:
        list(pool.map(download, range(24)))
