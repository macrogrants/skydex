"""ELG-36. Run offline with numpy and matplotlib, or add --live for ESA TAP."""
import csv
import io
from pathlib import Path
import sys
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HOST, THIRD = "1107730481491145216", "1107730515848486016"
# Gaia DR4 TAP snapshot, 2026-12-14. Units as in the ADQL columns below.
orbit = (1.1079296, 14.3046055, 1821.131961715773, .19366203588288833,
         107.00802481731112, .41490791890750894, -.0572119683189591)
sky = {
    HOST: (90.62836849829046, 71.24868960734932, -.010738246995666747, 3.0843602949572824),
    THIRD: (90.62790157132706, 71.25025360259072, -.07915511561222802, 2.995202881806664),
}


def tap(query):
    data = urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=query))
    with urlopen("https://gea.esac.esa.int/tap-server/tap/sync", data.encode(), timeout=90) as f:
        return list(csv.DictReader(io.StringIO(f.read().decode("utf-8-sig"))))


if "--live" in sys.argv:
    cols = "m1,m2,period,eccentricity,inclination,parallax,tentative_parallax_bias"
    row, = tap(f"SELECT {cols},center_of_mass_velocity,rv_used FROM "
               f"gaiadr4.bh_two_body_orbit WHERE source_id={HOST}")
    print("Catalog gamma, RV count", repr(row["center_of_mass_velocity"]), row["rv_used"])
    orbit = tuple(float(row[k]) for k in cols.split(","))
    rows = tap(f"SELECT source_id,ra,dec,pmra,pmdec FROM gaiadr4.gaia_source "
               f"WHERE source_id IN ({HOST},{THIRD})")
    sky = {r["source_id"]: tuple(float(r[k]) for k in ("ra", "dec", "pmra", "pmdec"))
           for r in rows}

m1, bh, days, e, inc, plx, bias = orbit
m = m1 + bh
total = m + .66  # assumed tertiary mass in solar units
G = 887.128  # AU (km/s)^2 per solar mass
a, b = np.array(sky[HOST]), np.array(sky[THIRD])
dra, ddec = np.radians((a-b)[:2])
hav = np.sin(ddec/2)**2 + np.prod(np.cos(np.radians([a[1], b[1]]))) * np.sin(dra/2)**2
sep = np.degrees(2*np.arcsin(np.sqrt(hav))) * 3600
d = 1000/(plx-bias)
s = sep*d
vt = 4.74047 * np.linalg.norm((a-b)[2:]) * d/1000
esc = np.sqrt(2*G*total/s)
limit = np.sqrt(esc**2-vt**2)
print(f"theta={sep:.5f} arcsec, d={d:.2f} pc, s={s:.2f} AU, vt={vt:.4f}, "
      f"escape={esc:.4f}, max |dRV|={limit:.4f} km/s")
print(f"At dRV=0, max sigma for central 95% interval inside nominal limits {limit/1.96:.4f}")
print(f"Max r/s at nominal vt and zero dRV {(esc/vt)**2:.4f}")
print(f"Mass needed for escape at 3 km/s radial alone {9*s/(2*G):.2f} Msun")

# Symmetric instantaneous ejection from a circular inner orbit, no remnant impulse.
period = days/365.25
ain = (period**2*m)**(1/3)
K = np.sqrt(G*m/ain/(1-e**2))*bh/m*np.sin(np.radians(inc))
dm = m*e
r0 = ain*(1-e)
vrel = np.sqrt(G*(m+dm)/r0)
w = dm/m * m1/(m+dm) * vrel
# Forward checks from post-event specific orbital energy and angular momentum.
af = 1/(2/r0-vrel**2/(G*m))
ef = np.sqrt(1-(r0*vrel)**2/(G*m*af))
assert np.allclose([af, ef], [ain, e])
print(f"K1={K:.3f} km/s, a={ain:.4f} AU, r0={r0:.4f} AU, "
      f"dm={dm:.4f} Msun, Blaauw speed={w:.4f} km/s")


def fraction(radius, speed):
    """Isotropic direction of net recoil vs circular outer velocity, fixed mass loss."""
    u = np.sqrt(G*(total+dm)/radius)
    v2 = 2*G*total/radius
    return np.clip(.5+(v2-u*u-speed**2)/(4*u*speed), 0, 1)


u = np.sqrt(G*(total+dm)/s)
cosines = np.linspace(-1, 1, 200001)
check = np.mean(u*u+w*w+2*u*w*cosines < esc**2)
assert abs(check-fraction(s, w)) < 1e-5
for r in [3000, s, 24000]:
    print(f"At {r:.1f} AU, survival at Blaauw speed {fraction(r,w):.5f}, "
          f"no survival above {np.sqrt(G/r)*(np.sqrt(total+dm)+np.sqrt(2*total)):.4f} km/s")

fig, (ax, bx) = plt.subplots(1, 2, figsize=(11, 4.5))
fig.subplots_adjust(left=.075, right=.975, bottom=.21, top=.78, wspace=.29)
fig.text(.075,.91,"ELG-36  /  Two velocity tests for Gaia-BH7", fontsize=17, weight="bold")
blue, red, gray = "#155e99", "#ae4024", "#465566"
for p in (ax, bx):
    p.spines[["right","top"]].set_visible(False)
    p.grid(axis="y", color="#e2e7ed")
    p.set_axisbelow(True)
x = np.linspace(1, 3, 600)
ax.set_title("Present binding at the assumed common distance", loc="left", fontsize=11, pad=10)
ax.plot(x,esc/np.sqrt(x),color=gray,ls="--",label="Zero transverse speed")
ax.fill_between(x,0,np.sqrt(np.where(x < (esc/vt)**2,esc**2/x-vt**2,np.nan)),color="#cee5f5")
ax.plot(x,np.sqrt(np.where(x < (esc/vt)**2,esc**2/x-vt**2,np.nan)),color=blue,label=f"Nominal {vt:.2f} km/s transverse")
ax.axhline(3, color=red, label="Proposed 3 km/s cut")
ax.set(xlim=(1,3),ylim=(0,3.2),xlabel="True separation / projected separation",ylabel="Maximum |ΔRV|  (km/s)")
ax.text(2.32,.28,"No bound solution at\nnominal transverse speed",color=blue,fontsize=9,ha="center")
ax.legend(loc="upper right",bbox_to_anchor=(1,.91),frameon=False,fontsize=9)
ax.text(1.05,.34,"Bound\nallowed",color=blue,fontsize=9)
y = np.linspace(.001,6,900)
bx.set_title("Immediate survival after symmetric mass loss",loc="left",fontsize=11,pad=10)
for r,c in zip([3000,s,24000],[gray,blue,red]):
    bx.plot(y,100*fraction(r,y),color=c,lw=2,label=f"{r:,.0f} AU")
bx.scatter([w],[100*check],color=blue,zorder=5)
bx.annotate(f"Blaauw only\n{100*check:.1f}%",(w,100*check),(1.65,73),color=blue,
            arrowprops=dict(arrowstyle="-",color=blue),fontsize=9)
bx.set(xlim=(0,6),ylim=(0,105),xlabel="Net inner-binary recoil  (km/s)",ylabel="Bound directions  (%)")
bx.legend(title="Initial radius",frameon=False,fontsize=9,title_fontsize=9)
fig.text(.075,.035,"Nominal values only. Right panel assumes circular outer orbits, random recoil directions and 2.98 solar masses lost.",fontsize=9,color=gray)
here = Path(__file__).resolve().parent
out = here.parents[1]/"assets"/here.name if here.parent.name == "code" else here
out.mkdir(parents=True, exist_ok=True)
fig.savefig(out/"binding.png",dpi=125)
