import numpy as np
import h5py
import pylab
from scipy import ndimage
from matplotlib.ticker import MultipleLocator
from matplotlib import rc
rc('text', usetex=True)


chain = h5py.File('sie_mcmc.hdf5', 'r')
r1 = np.hypot(chain['x1'][()], chain['y1'][()]).flatten()
dt = chain['dt'][()].flatten()
r_mu = chain['r_mu'][()].flatten()

r_mu_obs = 2.64
dt_obs = 29.2

fsize = 18

xlim = (0., 1.)

fig, ax = pylab.subplots(2, 1, figsize=(8, 8))
pylab.subplots_adjust(left=0.10, right=0.98, bottom=0.08, top=1., hspace=0.)

def probcontour(xarr, yarr, ax, color='k', smooth=2, bins=100, weights=None):
    H, xbins, ybins = pylab.histogram2d(xarr, yarr, bins=bins, weights=weights)
    H = ndimage.gaussian_filter(H, smooth)
    sortH = np.sort(H.flatten())
    cumH = sortH.cumsum()

    # 1, 2-sigma, for the old school:
    lvl68 = sortH[cumH>cumH.max()*0.32].min()
    lvl95 = sortH[cumH>cumH.max()*0.05].min()
    ax.contourf(H.T,[lvl95,lvl68],colors=color,alpha=0.5,\
                       extent=(xbins[0],xbins[-1],ybins[0],ybins[-1]))
    ax.contourf(H.T,[lvl68,1e8],colors=color,alpha=0.9,\
                       extent=(xbins[0],xbins[-1],ybins[0],ybins[-1]))

probcontour(r1, dt, ax[0], color='b')
probcontour(r1, np.log10(r_mu), ax[1], color='b')

ax[0].axhline(dt_obs, linestyle='--', color='k')
ax[1].axhline(np.log10(r_mu_obs), linestyle='--', color='k')

ax[0].tick_params(which='both', axis='both', direction='in', labelsize=fsize, labelbottom=False, right=True, top=True)
ax[1].tick_params(which='both', axis='both', direction='in', labelsize=fsize, right=True, top=True)

ax[0].set_xlim(xlim[0], xlim[1])
ax[1].set_xlim(xlim[0], xlim[1])

ax[0].xaxis.set_major_locator(MultipleLocator(0.2))
ax[0].xaxis.set_minor_locator(MultipleLocator(0.05))
ax[1].xaxis.set_major_locator(MultipleLocator(0.2))
ax[1].xaxis.set_minor_locator(MultipleLocator(0.05))

#ax[0].yaxis.set_major_locator(MultipleLocator(0.5))
#ax[0].yaxis.set_minor_locator(MultipleLocator(0.1))

#ax[1].yaxis.set_major_locator(MultipleLocator(10))
#ax[1].yaxis.set_minor_locator(MultipleLocator(2))

ax[0].set_ylabel('Time delay (days)', fontsize=fsize)

ax[1].set_xlabel('Distance of Image 1 from the lens (arcsec)', fontsize=fsize)
ax[1].set_ylabel('$\log_{10}{|\mu_{1}/\mu_{2}|}$', fontsize=fsize)

pylab.savefig('sie_dt_rmu.png')
pylab.show()

