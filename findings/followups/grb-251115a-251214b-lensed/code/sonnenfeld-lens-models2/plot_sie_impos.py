import numpy as np
import h5py
import pylab
from scipy import ndimage
from matplotlib.ticker import MultipleLocator
from matplotlib import rc
rc('text', usetex=True)


chain = h5py.File('sie_mcmc.hdf5', 'r')

xmin = -0.8
xmax = 0.8

ymin = -0.6
ymax = 1.

col1 = 'r'
col2 = 'b'

def probcontour(xarr, yarr, color='k', smooth=2, bins=100, weights=None, linewidths=1, linestyles='solid'):
    H, xbins, ybins = pylab.histogram2d(xarr, yarr, bins=bins, weights=weights)
    H = ndimage.gaussian_filter(H, smooth)
    sortH = np.sort(H.flatten())
    cumH = sortH.cumsum()

    # 1, 2-sigma, for the old school:
    lvl68 = sortH[cumH>cumH.max()*0.32].min()
    lvl95 = sortH[cumH>cumH.max()*0.05].min()
    pylab.contour(H.T,[lvl95,lvl68],colors=color,\
                      extent=(xbins[0],xbins[-1],ybins[0],ybins[-1]), linewidths=linewidths, linestyles=linestyles)

fsize = 18

fig, ax = pylab.subplots(figsize=(6., 6.))

fig.subplots_adjust(left=0.16, right=0.98, bottom=0.16, top=0.98)

probcontour(chain['x1'][()].flatten(), chain['y1'][()].flatten(), color=col1)
probcontour(chain['x2'][()].flatten(), chain['y2'][()].flatten(), color=col2)

ax.scatter(0., 0., marker='x', color='k', label='Lens')

ax.axvline(xmin-1., color=col1, label='Image 1')
ax.axvline(xmin-1., color=col2, label='Image 2')

ax.set_xlim(xmin, xmax)
ax.set_ylim(ymin, ymax)

ax.xaxis.set_major_locator(MultipleLocator(0.2))
ax.xaxis.set_minor_locator(MultipleLocator(0.05))

ax.yaxis.set_major_locator(MultipleLocator(0.2))
ax.yaxis.set_minor_locator(MultipleLocator(0.05))

ax.legend(loc='lower left', fontsize=fsize)

ax.set_xlabel('$\Delta x$ (arcsec)', fontsize=fsize)
ax.set_ylabel('$\Delta y$ (arcsec)', fontsize=fsize)

ax.tick_params(which='both', axis='both', direction='in', labelsize=fsize, right=True, top=True)

fig.savefig('sie_impos.png')
pylab.show()

