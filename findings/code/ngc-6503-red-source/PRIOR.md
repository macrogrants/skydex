# Prior work at 17h49m19.935s +70°09′08.57″

Checked on 25 December 2026 UTC at the 2003 reference position 267.33306410°, +70.15238187°. The source already appears in the public Hubble Source Catalog. The comparison of the same sky location across visits, tests for contamination by neighboring light and checks on the three 2013 detector frames are the work being reported. We found no earlier account of this exact analysis in the searches below. We make no priority claim.

## Public catalog evidence

[STScI’s Hubble Source Catalog v4](https://outerspace.stsci.edu/spaces/HSC/pages/421462898/HSCv4%2BFAQ%2BHubble%2BSource%2BCatalog) contains MatchID **80305817** at 267.33306213°, +70.15237931°, 0.0095″ from the reference. We found 79 match groups within 2″. The next one is 0.311″ from the reference. The bright northern neighbor at 0.372″ is MatchID 137961353. The corresponding HSC v3 IDs are 97691893 and 87211148. Proximity does not identify a unique star inside an unresolved group.

| F814W date | v4 CatID | MagAper2 | MagAuto | Flags |
| --- | --- | --- | --- | --- |
| 2003-04-21 | 313543488 | 22.506737 | 22.159302 | 0 |
| 2012-04-22 | 143395561 | 22.804508 | 22.673744 | 0 |
| 2013-08-21 | 435129757 | 23.850800 | 23.085710 | 1 |

The three v4 entries all have Det=Y. The 2013 flag means the pipeline classified the source as extended. Successive aperture brightnesses on a common nominal magnitude scale give 100%, 76% and 29%. The automatic magnitudes give 100%, 62% and 43%. These are raw catalog ratios, computed as 10 to the power of −0.4 times the difference in magnitude. They include changes in camera, the area measured and the light from surrounding stars. Aperture corrections are needed for total magnitudes. HSC v3 assigns F814W only in 2003 and 2012, with MagAper2 22.5808 and 22.9123. The 2012 F606W entry differs between releases, with Det=Y in v3 and Det=N in v4. All these values come from the same images as the analysis, so they are useful checks of measurement choices only.

[Gouliermis et al. (2015)](https://academic.oup.com/mnras/article/452/4/3508/1052746) studied the August 2013 LEGUS observations of NGC 6503 in five bands including F814W. The paper examines stellar populations and structure. The [Hubble Catalog of Variables (Bonanos et al. 2019)](https://www.aanda.org/articles/aa/pdf/2019/10/aa36026-19.pdf) required at least five detections with the same camera and filter in HSC v3. This source had just two ACS F814W entries. Absence from that list is expected.

## Position searches and limits

The 15″ VizieR cones returned no entries in the Hubble Catalog of Variables (J/A+A/630/A92), SPIRITS long-period variables (J/ApJ/877/110/table3), VSX (B/vsx) or GCVS (B/gcvs). A null cone may reflect coverage or selection. The nearest Gaia DR3 and DR4 entries were 4.039″ and 4.045″ away at the returned catalog positions. A 21.6″ SIMBAD search on 20 December returned AT 2021ahsv at 12.07″ and a more distant radio designation. An initial 25 December attempt returned HTTP 503. We kept the original reply and report a successful repeat below. There was no direct search of a complete Transient Name Server export. Absence of an entry does not rule out foreground stars or variability.

On 25 December, sampled web searches included “97691893” and “80305817” with “NGC 6503”, “267.33306” with “70.15238”, the sexagesimal “J174919.93+700908.5”, and NGC 6503 with “Hubble”, “variable”, “F814W”, “fading” and “LEGUS”. Searches of the [Skydex repository](https://github.com/macrogrants/skydex) default-branch index and pull requests used both match IDs, “267.33306”, “NGC6503” and “NGC 6503”. The only relevant name hit in the code search was a [galaxy-level row](https://github.com/macrogrants/skydex/blob/9658e31fd47ee427daf13164c9fae56e000ad4d6/findings/code/multi-mission-archival-space-surveys/galaxies.csv). These searches can miss rounded coordinates, different identifiers, incomplete indexing, unpublished work and source lists with no mention in the text.

## Recheck the catalog values

Run these commands with Python 3 in this folder. They verify the cached reply hashes and print the catalog matches and angular separations. Each JSON receipt gives the public URL, UTC date and SHA-256 digest. The 2″ MAST lookup returned 448 rows in v4 and 183 in v3. The nearest separations use the tangent-plane approximation over small fields.

```
python3 -B check_hsc.py
python3 -B near.py
```

To request fresh replies, copy both scripts to an empty directory and append `--online` to each command. A later catalog can differ from this snapshot. The scripts query public catalogs only.

## Additional position checks on 25 December 2026 UTC

We searched around 267.33306410°, +70.15238187° and calculated great-circle distances from the reported positions. The field includes a useful check, the previously cataloged transient AT 2021ahsv.

- The public [Transient Name Server search](https://www.wis-tns.org/search?ra=267.3330641&decl=70.15238187&radius=21.6&coords_unit=arcsec) returned a single result within 21.6″, AT 2021ahsv at 17:49:17.862 +70:09:02.73, **12.07″ away**. The individual object page returned HTTP 403. This was a public cone search only.
- The [Harvard SIMBAD mirror](https://simbad.cfa.harvard.edu/simbad/sim-tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY=SELECT+TOP+100+main_id%2Cra%2Cdec%2Cotype+FROM+basic+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2Cra%2Cdec%29%2CCIRCLE%28%27ICRS%27%2C267.33306410%2C70.15238187%2C0.006%29%29) returned two records within 21.6″, the same transient and a radio source 16.27″ away. The Strasbourg requests returned HTTP 404. A separate, tighter control request to the Harvard mirror returned HTTP 503. The successful field search recovered the expected transient.
- [NED’s object directory](https://ned.ipac.caltech.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY=SELECT+TOP+100+prefname%2Cra%2Cdec+FROM+NEDTAP.objdir+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2Cra%2Cdec%29%2CCIRCLE%28%27ICRS%27%2C267.33306410%2C70.15238187%2C0.006%29%29) returned 64 records within 21.6″, below the 100-row cap. The nearest catalog position was NGC 6503:[GTE2015] 015 at 2.00″. A [2″ control cone](https://ned.ipac.caltech.edu/tap/sync?REQUEST=doQuery&LANG=ADQL&FORMAT=csv&QUERY=SELECT+TOP+100+prefname%2Cra%2Cdec+FROM+NEDTAP.objdir+WHERE+1%3DCONTAINS%28POINT%28%27ICRS%27%2Cra%2Cdec%29%2CCIRCLE%28%27ICRS%27%2C267.3605%2C70.1443%2C0.00055556%29%29) recovered NGC 6503 itself among three records. The wider control reached the row cap.
- The [VizieR VSX mirror](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B%2Fvsx&-c=267.33306410+70.15238187&-c.rs=15&-out.max=100&-out.add=_r%2C_RAJ2000%2C_DEJ2000) returned no rows within 15″. A [control with the same settings](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=B%2Fvsx&-c=291.36633+42.78433&-c.rs=15&-out.max=100&-out.add=_r%2C_RAJ2000%2C_DEJ2000) recovered RR Lyr at 0.13″ from the input position.

The measured spot and the catalog position of AT 2021ahsv are distinct. They cannot rule out an unreported event, an ordinary variable, or light from a blend. Extended sources can cover more sky than their listed centers suggest.

## Further checks on 25 December 2026 UTC

We searched for either HSC MatchID (`80305817` OR `97691893`), both coordinate fragments (`267.33306` AND `70.15238`), and the designation `J174919.935+700908.57`. The counts link to the original text queries. A control search for “NGC 6503” checked each service. These searches cover indexed text and can miss source tables, other names and different coordinate precision.

| Index | IDs | Degrees | Sexagesimal | Galaxy control |
| --- | ---: | ---: | ---: | ---: |
| arXiv | [0](https://export.arxiv.org/api/query?search_query=all%3A%2280305817%22+OR+all%3A%2297691893%22&max_results=5) | [0](https://export.arxiv.org/api/query?search_query=all%3A%22267.33306%22+AND+all%3A%2270.15238%22&max_results=5) | [0](https://export.arxiv.org/api/query?search_query=all%3A%22J174919.935%2B700908.57%22&max_results=5) | [22](https://export.arxiv.org/api/query?search_query=all%3A%22NGC+6503%22&max_results=5) |
| OpenAlex | [0](https://api.openalex.org/works?search=%2280305817%22+OR+%2297691893%22&per_page=5&select=title%2Cdoi%2Cid) | [0](https://api.openalex.org/works?search=%22267.33306%22+AND+%2270.15238%22&per_page=5&select=title%2Cdoi%2Cid) | [0](https://api.openalex.org/works?search=%22J174919.935%2B700908.57%22&per_page=5&select=title%2Cdoi%2Cid) | [737](https://api.openalex.org/works?search=%22NGC+6503%22&per_page=5&select=title%2Cdoi%2Cid) |
| Zenodo | [0](https://zenodo.org/api/records?q=%2280305817%22+OR+%2297691893%22&size=5) | [0](https://zenodo.org/api/records?q=%22267.33306%22+AND+%2270.15238%22&size=5) | [0](https://zenodo.org/api/records?q=%22J174919.935%2B700908.57%22&size=5) | [35](https://zenodo.org/api/records?q=%22NGC+6503%22&size=5) |

In the ExoFOP [TOI](https://exofop.ipac.caltech.edu/tess/json/tois.csv) and [community TOI](https://exofop.ipac.caltech.edu/tess/json/ctois.csv) downloads, all 8,198 and 5,139 rows respectively had coordinates. No listed position lay within 15″ of the target by great-circle separation. Neither HSC identifier appeared as text. We treated these identifiers as Hubble numbers, never as TESS numbers. The same 15″ test at 219.336233°, −24.958522° recovered TIC 17361 once per table (TOI 3127.01 and CTOI 17361.01). These lists overlap and cover planet candidates, so they cannot exclude a variable star here.

## Duplicate checks on 25 December 2026 UTC

We compared the position with all 219 entries in [Will DePue’s Hubble and infrared sample](https://github.com/macrogrants/skydex/blob/7698f435e361965c3b7d61dcb05d050b2b4bc051/findings/code/hst-f814w-faders-infrared-219/survey-sites.csv) by great-circle distance. The nearest entry was 19.49° away. We compared the position with all 7 entries in [the vanished-stars catalog](https://github.com/macrogrants/skydex/blob/7698f435e361965c3b7d61dcb05d050b2b4bc051/findings/code/vanished-stars-hendrik/catalog.csv) by great-circle distance. The nearest entry was 96.17° away. Neither Hubble identifier appears in the 219-source table. These checks apply to the published lists, not to unpublished or rejected objects. We did not treat the position as a moving Solar System body given the same sky position in 2003 and 2012. We did not query the Minor Planet Center.
## Skydex cross-check on 25 December 2026 UTC

We ran the [Skydex checker](https://github.com/macrogrants/skydex/blob/7698f435e361965c3b7d61dcb05d050b2b4bc051/scripts/check_finding.py) against the submission and 2,584 existing entries. It flagged no internal duplicate. Its wider searches flagged [ZTF20abbetli](https://alerce.online/object/ZTF20abbetli) at 12.3″, and NED neighbors including 2MASS J17492038+7009072 at 2.7″. Even the latter center falls outside our 2.1″ square. Those alerts do not identify the Hubble point. Crowded ground-based images may blend light from several objects.

The automated SIMBAD and Gaia DR3 source requests failed, as did Gaia DR4 requests for black hole candidates, orbits and planets. We used the separate SIMBAD and Gaia source searches documented above. DR3 two-body orbits returned none within 15″, VSX none within 20″ and the NASA Exoplanet Archive no confirmed planet within 30″. The automatic literature lookup skipped the Hubble identifiers, so we report our direct searches above. None of these checks rules out an ordinary variable star.
