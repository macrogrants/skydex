"""Fetch the SkyMapper DR4 photometry of PHL 1494 and its field from the public SkyMapper TAP service (no login). Writes raw/sm_*.csv.
Usage: uv run --with pandas --with requests python skymapper_fetch.py   (needs network; mkdir raw first)
skymapper_epochs.csv in the folder above is the g-band part of raw/sm_target.csv + raw/sm_field.csv + raw/sm_images.csv: stars within 1.5 mag of the
target's median g that were measured on all but at most one of the target's images, flags < 4 and nimaflags == 0, with the target flagged."""
import io
import pandas as pd
import requests

SM = "https://api.skymapper.nci.org.au/public/tap/sync"
H = {"User-Agent": "generic-astro-client/1.0"}
RA, DEC = 48.950407, -16.755791


def tap(url, q, timeout=290):
    r = requests.post(url, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, headers=H, timeout=timeout)
    if r.status_code != 200 or r.text.lstrip().startswith("<"):
        raise RuntimeError(f"HTTP {r.status_code}: {r.text[:300]}")
    return pd.read_csv(io.StringIO(r.text))


m = tap(SM, f"SELECT object_id,raj2000,dej2000,g_psf,r_psf,i_psf,z_psf,u_psf,v_psf,class_star,flags,g_ngood,r_ngood,i_ngood,z_ngood,u_ngood,v_ngood FROM dr4.master WHERE 1=CONTAINS(POINT('ICRS',raj2000,dej2000),CIRCLE('ICRS',{RA},{DEC},0.0015))")
m.to_csv("raw/sm_master.csv", index=False)
oid = int(m.object_id.iloc[0])
t = tap(SM, f"SELECT object_id,image_id,filter,mag_psf,e_mag_psf,flags,nimaflags,class_star,ra_img,decl_img FROM dr4.photometry WHERE object_id={oid}")
t.to_csv("raw/sm_target.csv", index=False)
ids = sorted(set(t.image_id))
q = ("SELECT p.object_id,p.image_id,p.filter,p.mag_psf,p.e_mag_psf,p.flags,p.nimaflags,p.class_star FROM dr4.photometry p WHERE p.image_id IN (%s) AND 1=CONTAINS(POINT('ICRS',p.ra_img,p.decl_img),CIRCLE('ICRS',%f,%f,0.15)) AND p.mag_psf<19.5 AND p.flags<4" % (",".join(map(str, ids)), RA, DEC))
tap(SM, q).to_csv("raw/sm_field.csv", index=False)
tap(SM, "SELECT image_id,date,filter,exp_time,airmass,img_qual,fwhm_mean,elong_mean,background,zpapprox,zp_rms,zp_fitstars FROM dr4.images WHERE image_id IN (%s)" % ",".join(map(str, ids))).to_csv("raw/sm_images.csv", index=False)
