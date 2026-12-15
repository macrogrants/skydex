"""Optional live catalog checks. No credentials, no external packages."""
import csv
import io
from collections import Counter
from urllib.parse import urlencode
from urllib.request import urlopen


def tap(sql):
    p = urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=sql)).encode()
    with urlopen("https://gea.esac.esa.int/tap-server/tap/sync", p, timeout=240) as response:
        return list(csv.DictReader(io.StringIO(response.read().decode("utf-8-sig"))))


where = " WHERE source_id IN (4932280626718920704,4932280557999444224)"
for cat,cols in [
    ("gaiadr3.gaia_source","parallax,parallax_error,ruwe"),
    ("gaiadr4.gaia_source","ra,dec,parallax,parallax_error,tentative_parallax_bias,pmra,"
     "pmdec,radial_velocity,radial_velocity_error"),
    ("gaiadr4.nss_multiple_orbits","solution_type,period,period2,inclination,inclination2,"
     "pos_ascending_node,pos_ascending_node2,arg_periastron,arg_periastron2,center_of_mass_velocity"),
    ("gaiadr4.nss_masses","m1,m2,fluxratio,flag")]:
    print(cat,tap(f"SELECT source_id,{cols} FROM {cat}"+where))
dual = tap("SELECT v.source_id,v.strict_sample,v.solution_origin,s.period,s.period2 FROM "
           "gaiadr4.nss_orbital_alternative_validation_criteria_k2_a0 AS v JOIN "
           "gaiadr4.nss_multiple_orbits AS s ON v.source_id=s.source_id WHERE "
           "s.solution_type='SB1SB1' AND v.solution_type='OrbitalAlternativeMultiple'")
print("Unique IDs by origin and strict_sample",Counter((x,y) for _,x,y in {
    (r['source_id'],r['solution_origin'],r['strict_sample']) for r in dual}))
print("WDS primary", [r for r in dual if r['source_id']=='4932280626718920704'])
print(tap("SELECT count(*) AS n,min(pos_ascending_node) AS lo1,max(pos_ascending_node) AS hi1,"
          "min(pos_ascending_node2) AS lo2,max(pos_ascending_node2) AS hi2 FROM "
          "gaiadr4.nss_multiple_orbits WHERE solution_type='OrbitalAlternativeMultiple'"))
