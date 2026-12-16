import requests, time, pathlib

base = "https://gea.esac.esa.int/tap-server/tap/async"
query = """select c.source_id, a.ra,a.dec,a.pmra,a.pmdec,a.pmra_error,a.pmdec_error,a.pmra_pmdec_corr,a.raw_g_mean_mag,p.phot_g_mean_mag,p.unreliable_g
from gaiadr4.gaia_crf4 as c join gaiadr4.all_source_astrometry as a on c.source_id=a.source_id left outer join gaiadr4.all_source_photometry as p on c.source_id=p.source_id where c.in_crf4='true'"""
