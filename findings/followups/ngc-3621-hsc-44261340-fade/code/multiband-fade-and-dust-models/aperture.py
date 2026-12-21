from irac import *

for band, cf in [(1, 1.215), (2, 1.233)]:
    archive = np.load(f"irac{band}.npz")
    r = 2.4
    ctrl = grid(8, 4.2).reshape(-1, 2)
    ctrl = ctrl[(radius(ctrl) > 6.0) & (radius(ctrl) < 34)]
    cent = np.vstack([[0.0, 0.0], ctrl]) / s + 95
    sky = CircularAnnulus(cent, r_in=2.4 / s, r_out=7.2 / s)
    x = CircularAperture(cent, r=r / s)
    a = archive["diff"][:2].mean(axis=0)
    bkg = np.array(
        [np.nanmedian(m.get_values(a)) for m in sky.to_mask(method="center")]
    )
    sig = (x.do_photometry(a)[0] - bkg * x.area) * cf
    print(
        band,
        "2.4 arcsec, 2.4-7.2 sky, approximate corrected net uJy, MAD, std, higher controls",
        np.round([sig[0], mad(sig[1:]), np.std(sig[1:]), sum(sig[1:] > sig[0])], 2),
    )
