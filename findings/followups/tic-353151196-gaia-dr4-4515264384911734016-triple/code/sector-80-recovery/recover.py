"""Re-extract TESS timing for an omitted sector and an adjacent control. Run without -O."""

from pathlib import Path
import io, zipfile, csv, json, argparse, tempfile, hashlib
from urllib.request import urlopen
from statistics import median

HERE = Path(__file__).resolve().parent
SPEC = json.loads((HERE / "inputs.json").read_text())


def hlsp(d, k):
    return fits.getdata(d / f"mast{k}_1.fits", 1)


def read(d, sect, ra, dec):
    l = hlsp(d, sect)
    with zipfile.ZipFile(d / f"sec{sect}.zip") as z:
        raw = z.read(next(p for p in z.namelist() if p.endswith(".fits")))
    with fits.open(io.BytesIO(raw)) as h:
        a = h[1].data
        x, y = WCS(h[2].header, naxis=2).all_world2pix(ra, dec, 0)
        t = a["TIME"] - a["TIMECORR"]
        flux = a["FLUX"].astype(float)
        q = a["QUALITY"]

    assert len(t) == len(l)
    assert np.max(abs(86400 * np.diff(t) - 200 * np.diff(l["CADENCENO"]))) < 0.05
    jpl = (d / "jpl.txt").read_text()
    arr = np.loadtxt(
        io.StringIO(jpl.split("$$SOE")[1].split("$$EOE")[0]),
        delimiter=",",
        usecols=[0, 2, 3, 4],
    )
    jd = arr[:, 0] - 2457000
    assert jd[0] < t.min() and jd[-1] > t.max()
    u, v = np.deg2rad([ra, dec])
    bc = (
        arr[:, 1:]
        @ np.array([np.cos(u) * np.cos(v), np.sin(u) * np.cos(v), np.sin(v)])
        / 299792.458
    )
    dt = CubicSpline(jd, bc)(t)
    b = t + dt / 86400
    diff = (l["TIME"] - b) * 86400
    # Counterfactual diagnostic only. Project a J2000 ecliptic position against equatorial angles.
    eps = np.radians(23.43929111)
    R = np.array(
        [[1, 0, 0], [0, np.cos(eps), -np.sin(eps)], [0, np.sin(eps), np.cos(eps)]]
    )
    ec = (
        arr[:, 1:]
        @ R
        @ np.array([np.cos(u) * np.cos(v), np.sin(u) * np.cos(v), np.sin(v)])
        / 299792.458
    )
    de = diff + dt - CubicSpline(jd, ec)(t)
    assert int(fits.getheader(d / f"mast{sect}_1.fits")["TICID"]) == int(SPEC["tic"])
    assert np.all(np.diff(t) > 0)
    flag = (q == 0) & np.isfinite(flux).all(axis=(1, 2))
    yy, xx = np.indices(flux.shape[1:])
    r = np.hypot(xx - x, yy - y)
    bg = np.median(flux[:, r > 2.7], axis=1)
    fs = []
    for radius in [1.5, 2.2]:
        m = r <= radius
        f = flux[:, m].sum(axis=1) - bg * m.sum()
        fs.append(f / np.median(f[flag]))
    return b, diff, flag, fs, l, de


def model(d):
    tb, s, oc, er, ob, sector = np.loadtxt(
        d / "code" / ("timings_" + SPEC["tic"] + ".csv"), delimiter=","
    ).T
    z = next(
        x
        for x in csv.DictReader(open(d / "gaia.csv"))
        if x["solution_type"] == "Orbital"
    )
    for i, kind in enumerate("PS"):
        assert abs(np.median(oc[(sector == SPEC["control"]) & (s == i)]) -
                   SPEC["control_medians_s"][kind]) < 1e-6
    assert z["source_id"] == SPEC["gaia"] and SPEC["test"] not in sector
    p, t0, w, e, ra, dec = [
        float(z[k])
        for k in (
            "period",
            "t_periastron",
            "arg_periastron",
            "eccentricity",
            "ra",
            "dec",
        )
    ]

    def orb(t):
        m = 2 * np.pi * (t - 936.875 - t0) / p
        E = m.copy()
        for _ in range(15):
            E -= (E - e * np.sin(E) - m) / (1 - e * np.cos(E))
        return np.sin(np.deg2rad(w)) * (np.cos(E) - e) + np.cos(np.deg2rad(w)) * np.sin(
            E
        ) * np.sqrt(1 - e**2)

    assert np.allclose(ob, orb(tb), rtol=0, atol=1e-12)

    def matrix(t, s):
        return np.column_stack([1 - s, t * (1 - s), s, t * s, orb(t)])

    X = matrix(tb, s)
    W = 1 / np.maximum(3, er)

    def coeff(n):
        return np.linalg.lstsq(X[:, :n] * W[:, None], oc * W, rcond=None)[0]

    times = np.sort(tb[s == 0])
    pin = np.min(np.diff(times))
    epoch = times[0]
    assert (
        max(abs((tb - epoch) / pin - s * 0.5 - np.rint((tb - epoch) / pin - s * 0.5)))
        < 1.0e-7
    )
    print("Original joint coefficient (s)", round(coeff(5)[4], 3))

    def predict(t, s):
        A = matrix(t, s)
        return A @ coeff(5), A[:, :4] @ coeff(4)

    return pin, epoch, predict, ra, dec


def symmetry(t, f, tc):
    # Require a nearly complete eclipse and compare mirrored wings. Loss has linear tails beyond 0.005.
    x = (t - tc) * 86400
    use = np.abs(x) < 0.12 * 86400
    x = x[use]
    y = f[use]
    if len(x) < 80 or x[0] > -9320 or x[-1] < 9320 or np.diff(x).max() > 605:
        return None
    wing = np.linspace(0.013, 0.099, 78) * 86400

    def loss(delta):
        dy = np.interp(delta + wing, x, y) - np.interp(delta - wing, x, y)
        return np.mean(np.hypot(0.005, dy))

    r = minimize_scalar(
        loss, method="bounded", bounds=(-750, 750), options={"xatol": 0.001}
    )
    return r.x


def generate(d):
    global np, fits, WCS, CubicSpline, minimize_scalar
    import numpy as np
    from astropy.io import fits
    from astropy.wcs import WCS
    from scipy.interpolate import CubicSpline
    from scipy.optimize import minimize_scalar

    pin, t0, pred, ra, dec = model(d)
    events = []
    clocks = []
    for sec in [SPEC["control"], SPEC["test"]]:
        t, diff, q, f, l, de = read(d, sec, ra, dec)
        # The S85 clock jump follows a downlink gap. Test it in two contiguous runs.
        blocks = np.split(np.arange(len(t)), np.where(np.abs(np.diff(diff)) > 1)[0] + 1)
        for j in blocks:
            row = [sec, len(j), int(l["CADENCENO"][j[0]]), int(l["CADENCENO"][j[-1]])]
            for y in [diff[j], de[j]]:
                row.extend(f"{v:.5f}" for v in [min(y), np.median(y), max(y)])
            clocks.append(row)
        for s in [0, 1]:
            tr = t0 + (s * 0.5 + np.arange(500, 900)) * pin
            tr = tr[(tr > min(t)) & (tr < max(t))]
            y, lin = pred(tr, np.full(len(tr), s))
            for tc, a, b in zip(tr, y, lin):
                row = [sec, "S" if s else "P", f"{tc:.9f}", f"{a:.3f}", f"{b:.3f}"]
                for i, ff in enumerate(f + [l["SAP_FLUX"], l["SAP_FLUX"]]):
                    ok = q if i < 2 else (l["QUALITY"] == 0) & np.isfinite(ff)
                    stamp = t if i != 3 else l["TIME"]
                    obs = symmetry(stamp[ok], ff[ok], tc)
                    row.append("" if obs is None else f"{obs:.3f}")
                events.append(row)

    def csvbytes(names, items):
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(names.split())
        w.writerows(items)
        return buf.getvalue().encode()

    return {
        "predicted.csv": csvbytes(
            "sector kind calc_BTJD orbit_s linear_s pixels15_s pixels22_s SAP_retimed_s SAP_original_s",
            events,
        ),
        "clocks.csv": csvbytes(
            "sector n firstCadence lastCadence ICRF_min ICRF_median ICRF_max ecl_min ecl_median ecl_max",
            clocks,
        ),
    }


def report(data):
    for line in data["clocks.csv"].decode().splitlines():
        print(line)
    rows = list(csv.DictReader(io.StringIO(data["predicted.csv"].decode())))
    for sec in [SPEC["control"], SPEC["test"]]:
        print(
            "sector",
            sec,
            "kind aperture N median observed-minus-orbit, median absolute orbit and linear residuals (s)",
        )
        for kind in ["P", "S"]:
            for key in ["pixels15_s", "pixels22_s", "SAP_retimed_s", "SAP_original_s"]:
                use = [
                    r
                    for r in rows
                    if r["sector"] == str(sec) and r["kind"] == kind and r[key]
                ]
                if not use:
                    continue
                a = [float(r[key]) - float(r["orbit_s"]) for r in use]
                b = [float(r[key]) - float(r["linear_s"]) for r in use]
                print(
                    kind,
                    key,
                    len(a),
                    *[
                        round(v, 1)
                        for v in [median(a), median(map(abs, a)), median(map(abs, b))]
                    ],
                )

    subset = [r for r in rows if r["sector"] == str(SPEC["test"]) and r["pixels15_s"]]
    for tag, pred in [("control sector medians", lambda r: SPEC["control_medians_s"][r["kind"]]),
                      ("orbit", lambda r: float(r["orbit_s"])),
                      ("linear", lambda r: float(r["linear_s"]))]:
        print("Test-sector pooled median absolute error (s)", tag,
              round(median(abs(float(r["pixels15_s"]) - pred(r)) for r in subset), 2))
    within(rows)


import math
from statistics import mean


def within(rows):
    """Compare variation within a sector after fitting two offsets. Exploratory."""
    for sec in [SPEC["control"], SPEC["test"]]:
        for channel in ["pixels15_s", "pixels22_s", "SAP_retimed_s", "SAP_original_s"]:
            groups = [
                [
                    r
                    for r in rows
                    if r["sector"] == str(sec) and r[channel] and r["kind"] == kind
                ]
                for kind in "PS"
            ]
            if any(len(g) < 2 for g in groups):
                continue

            def center(column):
                vals = []
                for g in groups:
                    v = [float(r[column]) for r in g]
                    m = mean(v)
                    vals.extend(a - m for a in v)
                return vals

            t, oc, orb, lin = map(center, ["calc_BTJD", channel, "orbit_s", "linear_s"])

            def slope(v):
                return sum(x * y for x, y in zip(t, v)) / sum(x * x for x in t)

            def rms(v):
                return math.sqrt(mean((a - b) ** 2 for a, b in zip(oc, v)))

            print(
                "Sector",
                sec,
                channel,
                "N",
                len(t),
                "slopes s/day measured orbit linear",
                *[round(slope(v), 2) for v in [oc, orb, lin]],
                "RMS s after two offsets orbit linear",
                round(rms(orb), 2),
                round(rms(lin), 2),
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    g = parser.add_mutually_exclusive_group()
    g.add_argument("--raw", type=Path)
    g.add_argument("--download", action="store_true")
    parser.add_argument(
        "--export", type=Path, help="Export recalculated tables into a new directory"
    )
    args = parser.parse_args()
    if not (args.raw or args.download):
        if args.export:
            parser.error("Export requires original files or --download")
        report({k: (HERE / k).read_bytes() for k in ["predicted.csv", "clocks.csv"]})
        return
    with tempfile.TemporaryDirectory() as tmp:
        d = args.raw or Path(tmp)
        for name, meta in SPEC["files"].items():
            p = d / name
            if args.download:
                assert Path(tmp).resolve() in p.resolve().parents
                assert meta["url"].startswith(
                    (
                        "https://gea.esac.esa.int/",
                        "https://mast.stsci.edu/",
                        "https://ssd.jpl.nasa.gov/",
                        "https://raw.githubusercontent.com/macrogrants/skydex/",
                    )
                )
                p.parent.mkdir(exist_ok=True, parents=True)
                with urlopen(meta["url"], timeout=100) as response:
                    p.write_bytes(response.read())
            if hashlib.sha256(p.read_bytes()).hexdigest() != meta["sha256"]:
                print(
                    "Changed transport bytes or input (e.g. generated ZIP timestamps). Check results:",
                    name,
                )
        data = generate(d)
    report(data)
    if args.export:
        args.export.mkdir(parents=True, exist_ok=False)
        for name, val in data.items():
            (args.export / name).write_bytes(val)
    else:
        for name, val in data.items():
            if val != (HERE / name).read_bytes():
                raise ValueError(
                    f"{name} differs. Export to inspect rounding, input revisions or changed results."
                )
        print("Reproduced both tables.")


if __name__ == "__main__":
    main()
