"""Rebuild ground_yearly.csv from public archives with longarc (BSD-3, github.com/tjayasinghe/longarc, commit ac1216c).

Optional: reproduce.py uses the committed table unless it is run with --ground. Install with
  pip install "git+https://github.com/tjayasinghe/longarc@ac1216c439666c8e82f7348d940b9202bd3ea961" certifi
It downloads about 260 MB (Gaia, SDSS, Pan-STARRS1 and up to 300 ZTF exposure catalogues), ties each exposure to
Gaia with neighbouring stars, and writes positions in mas (x east, y north) from the star's Gaia catalogue position.
Usage: python ground.py [existing longarc work folder]"""
import csv, os, subprocess, sys
import numpy as np

SID, RA, DEC = 4570685268486095744, 261.04611887422476, 25.31279727125846
HERE = os.path.dirname(os.path.abspath(__file__))


def build(work=None):
    if work is None:
        import certifi
        work = os.path.join(HERE, "cache", "longarc"); os.makedirs(work, exist_ok=True)
        t = os.path.join(work, "target.csv"); open(t, "w").write(f"source_id,ra,dec\n{SID},{RA},{DEC}\n")
        exe = os.path.join(os.path.dirname(sys.executable), "longarc")
        subprocess.run([exe, "run", t, "--workdir", work, "--jobs", "2"], check=True, env={**os.environ, "SSL_CERT_FILE": certifi.where()})
    out = []
    for k in ("sdss", "ps1", "ztf"):
        star = {}
        for r in csv.DictReader(open(os.path.join(work, f"s{SID}_ground_{k}.csv"))):
            star.setdefault("target", []).append([float(r[c]) for c in ("t", "x", "y", "sig")])
        for r in csv.DictReader(open(os.path.join(work, f"s{SID}_ctrl_{k}.csv"))):
            star.setdefault(r["source_id"], []).append([float(r[c]) for c in ("t", "rx", "ry", "sig")])
        assert len(star) > 5, f"no usable {k} data"
        for s, v in star.items():
            v = np.array(v)
            for y in np.unique(np.round(v[:, 0])):
                g = v[np.round(v[:, 0]) == y].copy()
                g[:, 1:3] = np.clip(g[:, 1:3], np.median(g[:, 1:3], 0) - 60, np.median(g[:, 1:3], 0) + 60)   # tame outliers
                w = 1 / g[:, 3] ** 2; m = (g[:, :3] * w[:, None]).sum(0) / w.sum()
                # enlarge the error where the exposures of that year scatter more than their formal errors say
                q = np.sqrt((w[:, None] * (g[:, 1:3] - m[1:3]) ** 2).sum() / (2 * len(g) - 2)) if len(g) > 2 else 1.
                out.append([k, s, len(g), "%.4f" % m[0], "%.3f" % m[1], "%.3f" % m[2], "%.3f" % (max(1., q) * w.sum() ** -.5)])
    with open(os.path.join(HERE, "ground_yearly.csv"), "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["survey", "star", "exposures", "year", "x_mas", "y_mas", "err_mas"], *out])
    print("ground_yearly.csv", len(out), "rows")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else None)
