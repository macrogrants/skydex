"""shape_fit.py: can the overall light from 0.44 to 4.9 um tell a gas disc from a star plus a cooler body? (It cannot.)
Gaia mean spectrum scaled to the binned SPHEREx spectrum where they overlap; 5 percent error floor; dust reddening of Cardelli, Clayton & Mathis 1989 with R_V 3.1.
Run: uv run --with numpy,pandas python shape_fit.py"""
import numpy as np, pandas as pd
def k(l):
    x = 1/np.asarray(l, float); o = np.where(x < 1.1, .574*x**1.61-.527*x**1.61/3.1, 0.); y = x-1.82
    a = 1+.17699*y-.50447*y**2-.02427*y**3+.72085*y**4+.01979*y**5-.7753*y**6+.32999*y**7; b = 1.41338*y+2.28305*y**2+1.07233*y**3-5.38434*y**4-.62251*y**5+5.3026*y**6-2.09002*y**7
    return np.where(x < 1.1, o, a+b/3.1)
B = lambda l, T: 1/l**3/np.expm1(14387.8/(l*np.maximum(T, 30)))           # blackbody, flux per frequency
g = pd.read_csv('gaia_spectra.csv'); w = g.nm.values/1e3; f = g.star.values*w**2
b = pd.read_csv('spherex_binned.csv'); b = b[(b.um > .76) & (b.um < 4.95)]; q = (w > .76) & (w < 1.0); sc = np.median(np.interp(w[q], b.um, b.uJy/1e3)/f[q])
x = np.arange(.44, 1.0, .02); X = np.array([f[abs(w-v) < .01].mean() for v in x])*sc; r1 = b.um > 1.0
W = np.r_[x, b.um[r1]]; F = np.r_[X, b.uJy[r1]/1e3]; E = np.r_[.05*X, np.hypot(b.e[r1]/1e3, .05*b.uJy[r1]/1e3)]
r = np.geomspace(1, 400, 400)
def disc(l, T):                                                            # steady gas disc, hottest ring T
    t = r**-.75*np.maximum(1-r**-.5, 0)**.25; j = t.argmax(); t = np.where(r < r[j], t[j], t)/t[j]*T; return (B(l[:, None], t[None])*2*np.pi*r*np.gradient(r)).sum(1)
def one(m): s = (m*F/E**2).sum()/(m*m/E**2).sum(); return (((F-s*m)/E)**2).sum()
print(len(W), 'points')
for nm, mod in (('gas disc (3 numbers)', disc), ('one star (3 numbers)', B)):
    Z = sorted((one(mod(W, T)*10**(-.4*A*k(W))), T, A) for T in np.arange(3000., 14001, 250) for A in np.arange(0, 12.1, .25)); c, T, A = Z[0]; print(f'{nm}: chi2 {c:.0f}, T {T:.0f} K, A_V {A}')
    if mod is disc: D = [Z[0], min((z for z in Z if z[0] < c*(1+4/(len(W)-3))), key=lambda z: z[1])]
R = []
for T in (4000., 5000., 6000., 8000., 10000.):
    for A in np.arange(0, 9, .25):
        a = B(W, T)*10**(-.4*A*k(W))
        for Td in np.arange(600., 3001, 100):
            M = np.array([a, B(W, Td)*10**(-.4*A*k(W))])/E; c = np.linalg.lstsq(M.T, F/E, rcond=None)[0]
            if (c > 0).all(): R.append((((F/E-c@M)**2).sum(), T, A, Td))
for T in (4000., 5000., 6000., 8000., 10000.): c, _, A, Td = min(z for z in R if z[1] == T); print(f'star of {T:.0f} K plus cooler body (5 numbers): chi2 {c:.0f}, A_V {A}, body {Td:.0f} K')
c, T, A, Td = min(z for z in R if z[3] <= 1500); print(f'star plus body no hotter than 1500 K (ordinary dust): chi2 {c:.0f}, star {T:.0f} K, A_V {A}, body {Td:.0f} K')
# brightness in Suns if the light comes from a disc: best fit and coolest disc allowed; dust removed, disc seen at the average tilt (cos i = 0.5)
for c, T, A in D:
    m = disc(W, T)*10**(-.4*A*k(W)); s = (m*F/E**2).sum()/(m*m/E**2).sum(); nu = np.geomspace(2e13, 3e15, 3000); I = np.trapezoid(s*disc(2.998e14/nu, T), nu)*1e-29
    print(f'disc of {T:.0f} K:', ', '.join(f'{4*np.pi*(d*3.086e19)**2*I/3.828e26:.0f} Suns at {d} kpc' for d in (6, 7, 9)))
