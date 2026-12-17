#!/bin/sh
# OGLE-IV LMC RR Lyrae (Soszynski+2016, VizieR J/AcA/66/131) via the CfA VizieR mirror (CDS Strasbourg was offline Dec 2026)
B='https://vizier.cfa.harvard.edu/viz-bin/asu-tsv'
curl -s "$B?-source=J/AcA/66/131/lmcident&-c=80.17-69.55&-c.bd=0.8x1.0&-out.max=50000&-out=Star,Type,RAJ2000,DEJ2000" -o ident.tsv
curl -s "$B?-source=J/AcA/66/131/lmcrrabc&-out.max=50000&-out=Star,<Imag>,<Vmag>,Per,Iamp" -o rrabc.tsv
curl -s "$B?-source=J/AcA/66/131/lmcrrda&-out.max=50000&-out=Star,<Imag>,Per1O,PerF,Iamp1O" -o rrda.tsv
# Gaia DR3 vari_rrlyrae via ESA archive TAP
Q="SELECT r.source_id, s.ra, s.dec, s.phot_g_mean_mag, r.pf, r.pf_error, r.p1_o, r.p1_o_error, r.best_classification, r.peak_to_peak_g, r.int_average_g FROM gaiadr3.vari_rrlyrae AS r JOIN gaiadr3.gaia_source AS s ON r.source_id=s.source_id WHERE s.ra BETWEEN 79.3 AND 81.05 AND s.dec BETWEEN -70.1 AND -69.0"
curl -s https://gea.esac.esa.int/tap-server/tap/sync --data-urlencode REQUEST=doQuery --data-urlencode LANG=ADQL --data-urlencode FORMAT=csv --data-urlencode "QUERY=$Q" -o gaia.csv
