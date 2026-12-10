"""Inventory of the Astro Data Lab tables used (which releases are public there)."""
import pyvo
tap = pyvo.dal.TAPService("https://datalab.noirlab.edu/tap")
t = tap.search("SELECT table_name FROM tap_schema.tables WHERE schema_name IN ('desi_dr1','ls_dr10','ls_dr11','ls_dr9','sdss_dr17','sparcl')").to_table()
print(sorted(t["table_name"]))
for tb in ["desi_dr1.zpix", "ls_dr10.photo_z", "ls_dr9.photo_z", "ls_dr11.photo_z", "sdss_dr17.specobj", "sdss_dr17.photoz"]:
    c = tap.search(f"SELECT column_name FROM tap_schema.columns WHERE table_name='{tb}'").to_table()
    print(tb, list(c["column_name"]))
