from pathlib import Path
import numpy as np

p = dict(np.loadtxt("counts.txt", skiprows=1, delimiter=",", dtype=int))
if __name__ == "__main__":
    print("target", sum(p.values()))
    for i in range(24):
        f = Path(f"d24_{i}.csv")
        n = f.read_bytes().count(b"\n") - 1
        if n != p[2 * i] + p[2 * i + 1]:
            print("check", i, n, p[2 * i], p[2 * i + 1])
