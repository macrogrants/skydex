import glafic
import numpy as np
import emcee
import h5py
from scipy.stats import truncnorm


lens_pa = 47. # lens position angle, East of North (fixed)

# observed image positions
image_1 = (0.1148, 0.5893)
image_2 = (0.3669, -0.3635)

# assumed uncertainty on the image positions
err_1 = 0.3 
err_2 = 0.05

zd = 0.7 # lens photo-z
zs = 2. # source redshift (arbitrary)

# glafic primary parameters
omegaM = 0.3
omegaL = 0.7
weos = -1.
hubble = 0.7
prefix = 'sie'
xmin = -1.
ymin = -1.
xmax = 1.
ymax = 1.
pix_ext = 0.2
pix_poi = 0.1
maxlev = 5

glafic.init(omegaM, omegaL, weos, hubble, prefix, xmin, ymin, xmax, ymax, pix_ext, pix_poi, maxlev, verb = 0)
glafic.set_secondary('chi2_splane 0') # image-plane chi^2
#glafic.set_secondary('chi2_checknimg 1') # two and only two images allowed
glafic.set_secondary('chi2_checknimg 0') 

glafic.startup_setnum(1, 0, 1)
#glafic.set_lens(1, 'sie', zd, 200., 0.0, 0.0, 0.2, lens_pa, 0., 0.)
glafic.set_point(1, zs, 0.1, -0.1)
glafic.model_init(verb=0)

# defines parameter starting values and allowed range
pars = []
pars.append({'name': 'sigma_sie', 'guess': 200., 'lower': 50., 'upper': 500., 'spread': 1.})
pars.append({'name': 'q', 'guess': 0.8, 'lower': 0.2, 'upper': 1., 'spread': 0.01})
pars.append({'name': 'sx', 'guess': 0.1, 'lower': -1., 'upper': 1., 'spread': 0.01})
pars.append({'name': 'sy', 'guess': -0.1, 'lower': -1., 'upper': 1., 'spread': 0.01})

npars = len(pars)
nwalkers = 50
nstep = 1000
burnin = 500

start = np.zeros((nwalkers, npars))

for k in range(npars):
    a, b = (pars[k]['lower'] - pars[k]['guess'])/pars[k]['spread'], (pars[k]['upper'] - pars[k]['guess'])/pars[k]['spread']
    start[:, k] = truncnorm.rvs(a, b, size=nwalkers)*pars[k]['spread'] + pars[k]['guess']

def logprior(p):
    for i in range(npars):
        if p[i] < pars[i]['lower'] or p[i] > pars[i]['upper']:
            return -1e300
    return 0.

def logpfunc(p):

    lprior = logprior(p)
    if lprior < 0.:
        return -1e300, np.zeros(6)

    sigma_sie, q, sx, sy = p

    glafic.set_lens(1, 'sie', zd, sigma_sie, 0., 0., 1-q, lens_pa, 0., 0.)
    glafic.set_point(1, zs, sx, sy)

    glafic.model_init(verb=0)

    images = glafic.findimg_i(1, verb=0)
    nimg = len(images)

    if nimg != 2:
        return -1e300, np.zeros(6)

    else:
        x_img = np.zeros(nimg)
        y_img = np.zeros(nimg)
        mu_img = np.zeros(nimg)
        dt_img = np.zeros(nimg)
        for j in range(nimg):
            x_img[j] = images[j][0]
            y_img[j] = images[j][1]
            mu_img[j] = images[j][2]
            dt_img[j] = images[j][3]

        # need to decide which is which
        chi2a = ((x_img[0] - image_1[0])**2 + (y_img[0] - image_1[1])**2)/err_1**2 + ((x_img[1] - image_2[0])**2 + (y_img[1] - image_2[1])**2)/err_2**2
        chi2b = ((x_img[1] - image_1[0])**2 + (y_img[1] - image_1[1])**2)/err_1**2 + ((x_img[0] - image_2[0])**2 + (y_img[0] - image_2[1])**2)/err_2**2
        if chi2a < chi2b:
            dt = dt_img[1] - dt_img[0] # I want Image_2 - Image_1 as the delay
            r_mu = abs(mu_img[0] / mu_img[1]) # mu_1/mu_2 as the flux ratio
            x1, y1, x2, y2 = x_img[0], y_img[0], x_img[1], y_img[1]
            chi2 = chi2a
        else:
            dt = dt_img[0] - dt_img[1] # I want Image_2 - Image_1 as the delay
            r_mu = abs(mu_img[1] / mu_img[0]) # mu_1/mu_2 as the flux ratio
            x1, y1, x2, y2 = x_img[1], y_img[1], x_img[0], y_img[0]
            chi2 = chi2b

    stuff = np.array([dt, r_mu, x1, y1, x2, y2])

    return -0.5*chi2, stuff

sampler = emcee.EnsembleSampler(nwalkers, npars, logpfunc)
sampler.run_mcmc(start, nstep, progress=True)

ml = sampler.lnprobability.argmax()

output_file = h5py.File('sie_mcmc.hdf5', 'w')
output_file.create_dataset('logp', data = sampler.lnprobability[:, burnin:])
for n in range(npars):
    output_file.create_dataset(pars[n]['name'], data = sampler.chain[:, burnin:, n])
output_file.create_dataset('dt', data=sampler.blobs[burnin:, :, 0].T)
output_file.create_dataset('r_mu', data=sampler.blobs[burnin:, :, 1].T)
output_file.create_dataset('x1', data=sampler.blobs[burnin:, :, 2].T)
output_file.create_dataset('y1', data=sampler.blobs[burnin:, :, 3].T)
output_file.create_dataset('x2', data=sampler.blobs[burnin:, :, 4].T)
output_file.create_dataset('y2', data=sampler.blobs[burnin:, :, 5].T)
output_file.close()


