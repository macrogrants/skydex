#!/usr/bin/env python3
"""Recompute the published quantities from the supplied trace and aperture data."""
import argparse
import json
import math
from pathlib import Path
from statistics import fmean


def geometry(p):
    points = p["trace_west_north_arcsec"]
    lens = p["deflector_west_north_arcsec"]
    # Geometric least squares. Eliminate radius by centering the distances.
    x = y = 0.0
    for _ in range(60):
        radii = [math.dist((x, y), t) for t in points]
        radius = fmean(radii)
        u = [(x-a)/r for (a, b), r in zip(points, radii)]
        v = [(y-b)/r for (a, b), r in zip(points, radii)]
        mu, mv = fmean(u), fmean(v)
        uu = uv = vv = ur = vr = 0.0
        for i, j, r in zip(u, v, radii):
            i, j = i-mu, j-mv
            uu += i*i
            uv += i*j
            vv += j*j
            ur += i*(r-radius)
            vr += j*(r-radius)
        det = uu*vv-uv*uv
        dx, dy = (vv*ur-uv*vr)/det, (uu*vr-uv*ur)/det
        if math.hypot(dx, dy) < 1e-12:
            break
        x, y = x-dx, y-dy
    else:
        raise ValueError("Circle fit did not converge")
    length = sum(map(math.dist, points, points[1:]))
    fields = dict(length=length, radius=radius, center_west=x, center_north=y,
                  south_of_deflector=lens[1]-y,
                  rms=math.sqrt(fmean((r-radius)**2 for r in radii)),
                  mean_separation=fmean(math.dist(t, lens) for t in points))
    return {k+"_arcsec": round(v, 5) for k, v in fields.items()}


def isolated(model, zl, zs):
    # Flat matter + Lambda. Integrate comoving distance in kpc by Simpson's rule.
    c, G = 299792.458, 4.30091727003628e-6  # km/s, kpc (km/s)^2 per solar mass
    def distance(z):
        n = 4096
        h = z/n
        def inv_e(i):
            return (1+model["Omega_m"]*((1+i*h)**3-1))**-0.5
        total = inv_e(0)+inv_e(n)+sum((4 if i%2 else 2)*inv_e(i) for i in range(1,n))
        return total*h/3 * c*1000/model["H0_km_s_Mpc"]

    lens, source = distance(zl), distance(zs)
    ratio = source/(source-lens)
    theta = math.radians(model["theta_E_arcsec"]/3600)
    radius = theta*lens/(1+zl)
    mass = c*c*radius*theta*ratio/(4*G)
    sigma = c*math.sqrt(theta*ratio/(4*math.pi))
    return dict(zl=zl, zs=zs, radius_kpc=round(radius, 5),
                mass_Msun=round(mass, -5), sigma_km_s=round(sigma, 4))


def derive(p):
    out = geometry(p)
    for obj in ("ridge", "deflector"):
        flux = dict(zip(p["bands"], p[obj+"_MJy_sr"]))
        out[obj+"_colors_mag"] = [
            round(-2.5*math.log10(flux[a]/flux[b]), 3)
            for a, b in (pair.split("-") for pair in p["color_pairs"])]
    err = dict(zip(p["bands"], p["ridge_noise_MJy_sr"]))
    ridge = dict(zip(p["bands"], p["ridge_MJy_sr"]))
    out["ridge_color_error_mag"] = round(1.086*math.hypot(
        err["f062"]/ridge["f062"], err["f158"]/ridge["f158"]), 3)
    out["isolated_SIS"] = [isolated(p["model"], zl, zs)
                           for zl in (p["deflector_z"], p["cluster_z"])
                           for zs in p["model"]["source_grid"]]
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--canonical", type=Path)
    args = parser.parse_args()
    data = json.loads(Path(__file__).with_name("results.json").read_text())
    computed = derive(data["inputs"])
    if computed != data["derived"]:
        raise SystemExit("Drift in " + str([k for k in computed.keys() | data["derived"].keys()
                                           if computed.get(k) != data["derived"].get(k)]))
    if args.canonical and data != json.loads(args.canonical.read_text()):
        raise SystemExit("Canonical mismatch")
    print(json.dumps(computed, indent=2))
    print("Zero drift at published precision" + (" including canonical comparison" if args.canonical else ""))
