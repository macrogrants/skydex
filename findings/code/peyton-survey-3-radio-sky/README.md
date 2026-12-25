# The Peyton Survey III: files

- `catalog.csv`: the 37 finds, Peyton-R1 to Peyton-R37. It is `peyton_catalog_3.csv` of Data Release 3.
- `lobe_profile.csv`: the numbers of the graph. Radio light of Peyton-R30 in strips 4 arcminutes long and 22 arcminutes wide, across an axis through UGC 3911 at position angle 28 degrees (north through east). Compact sources are left out. The errors are the scatter of strips of the same size in empty parts of the same fields.
- `lobe_profile.py`: the program behind it. Run it in the folder `data_release_3/code` of the survey's repository. It fetches the maps itself, but it needs the LoTSS DR3 source list as `.cache/known/dr3_src.parquet`, which a cell of the notebook in that folder makes.

Columns of `catalog.csv`:

| Column | Meaning |
|---|---|
| `number`, `kind`, `object`, `constellation` | Name of the find, what kind of light it is, and the object it belongs to |
| `ra_deg`, `dec_deg` | Position in degrees, J2000. For Peyton-R30 to R37 it is that of the likely home galaxy, and for Peyton-R35, which has none, that of the middle of the glow |
| `magnitude`, `magnitude_band` | Not used in this round |
| `when`, `what`, `seen_by` | The data, what was seen, and the surveys that show it |
| `listed_before`, `first_report`, `first_report_link` | What others had reported, who was first, and where |
| `evidence` | How sure we are that the light and its shape are real, not what the thing is: strong, fair or thin |
| `note` | What it may be, and what speaks against it |
| `size`, `redshift`, `size_kpc` | Longest extent on the sky, redshift of the likely home galaxy, and the length in kiloparsecs that follows |
| `radio_144_MHz`, `radio_1400_MHz`, `spectral_index` | Radio light, and how it changes from one frequency to the other |

The text, tables and graph here are under CC BY 4.0. LOFAR's pictures of the finds are under CC BY-SA 4.0, so they are in the survey's repository and not here.
