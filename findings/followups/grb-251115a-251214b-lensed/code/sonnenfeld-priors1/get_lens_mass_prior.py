import numpy as np
from astropy import units as u, constants as const
from astropy.cosmology import FlatLambdaCDM
import pylab
from matplotlib.ticker import MultipleLocator
from matplotlib import rc
rc('text', usetex=True)


zphot = 0.702
hubble = 0.7

llum = 10.30 # log10(L_r h^2/L_r,Sun)
lre = 0.22 # log10(Reff h/kpc)

# galaxy population parameters (from Euclid Collaboration: Sonnenfeld et al. 2026)
mu_m5_0 = 11.30
sigma_m5 = 0.099
lumdep_m5 = 0.71
sizedep_m5 = -0.15
zeta_m5 = -0.33

mu_m5 = mu_m5_0 + zeta_m5 * (zphot - 0.5) + lumdep_m5 * (llum - 10.7) + sizedep_m5 * (lre - 0.5)
nsamp = 100000

m5_samp = np.random.normal(mu_m5, sigma_m5, nsamp)

sigma_sie_samp = (const.G/np.pi * 10.**m5_samp * u.Msun / hubble / (5.*u.kpc/hubble))**0.5

# compute the predicted range of Einstein radius, as a function of source redshift

nz = 101
zs_grid = np.linspace(1., 3., nz)

tein_97p5 = np.zeros(nz)
tein_84 = np.zeros(nz)
tein_16 = np.zeros(nz)
tein_2p5 = np.zeros(nz)

cosmo_h70 = FlatLambdaCDM(H0=100.*hubble, Om0=0.3)

dd = cosmo_h70.angular_diameter_distance(zphot)

for n in range(nz):
    ds = cosmo_h70.angular_diameter_distance(zs_grid[n])
    dds = cosmo_h70.angular_diameter_distance(zphot, zs_grid[n])

    tein_samp = (4.*np.pi * (sigma_sie_samp /const.c)**2 * dds/ds).to(u.arcsec, equivalencies=u.dimensionless_angles()).value

    tein_97p5[n] = np.percentile(tein_samp, 97.5)
    tein_84[n] = np.percentile(tein_samp, 84.)
    tein_16[n] = np.percentile(tein_samp, 16.)
    tein_2p5[n] = np.percentile(tein_samp, 2.5)

fsize = 18

fig, ax = pylab.subplots(1, 1)
pylab.subplots_adjust(left=0.13, right=1., bottom=0.15, top=0.98)

ax.fill_between(zs_grid, tein_2p5, tein_97p5, color='b', alpha=0.5)
ax.fill_between(zs_grid, tein_16, tein_84, color='b', alpha=0.9)

ax.xaxis.set_major_locator(MultipleLocator(0.5))
ax.xaxis.set_minor_locator(MultipleLocator(0.1))
ax.yaxis.set_major_locator(MultipleLocator(0.2))
ax.yaxis.set_minor_locator(MultipleLocator(0.05))

ax.tick_params(which='both', axis='both', direction='in', labelsize=fsize, right=True, top=True)

ax.set_xlim(zs_grid[0], zs_grid[-1])

ax.set_xlabel('Source redshift', fontsize=fsize)
ax.set_ylabel('Einstein radius (arcsec)', fontsize=fsize)

pylab.savefig('theta_ein_vs_zs.png')
pylab.show()

