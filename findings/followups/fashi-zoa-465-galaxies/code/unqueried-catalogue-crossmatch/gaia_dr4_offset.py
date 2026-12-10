"""Chance-rate control for the Gaia DR4 candidate-table cones: same query, positions shifted 180 arcsec north."""
import sys,os
sys.path.insert(0,os.path.dirname(__file__)); import vz,ned_dl,gaia_dr4
for x in ned_dl.cat: x['Dec_gal']=str(float(x['Dec_gal'])+180/3600.)
c=gaia_dr4.q("SELECT TOP 1 s.ra,s.dec FROM gaiadr4.galaxy_candidates AS g JOIN gaiadr4.gaia_source AS s ON s.source_id=g.source_id WHERE g.classprob_dsc_combmod_galaxy>0.99")
ned_dl.run('GaiaDR4_galaxy_qso_candidates_off180',gaia_dr4.cone,30,(float(c[0]['ra']),float(c[0]['dec'])))
