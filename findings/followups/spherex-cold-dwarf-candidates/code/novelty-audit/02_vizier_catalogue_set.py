"""Build the list of VizieR catalogues to cone-search, from keyword searches on the mirror.

Input : raw/kw_<keyword>.tsv, the saved answers of
        http://vizier.idia.ac.za/viz-bin/asu-tsv?-meta&-meta.max=2000&-words=<keyword>
        for: brown dwarfs, ultracool, Backyard Worlds, T dwarfs, Y dwarfs.
Output: vizier_catalogues.tsv (catalogue id, title, keywords that returned it).
Rule  : every catalogue returned for 'brown dwarfs', 'ultracool' or 'Backyard Worlds'; those returned only for
        'T dwarfs' / 'Y dwarfs' are kept when the title matches the regular expression below (brown/L/T/Y/M dwarfs, WISE, proper motions, solar neighbourhood)
        (the two-word queries also match unrelated titles). A fixed list of surveys and lists is added.
"""
import glob, os, re, collections, sys
from common import HERE
raw = sys.argv[1]
cats, src = {}, collections.defaultdict(set)
for f in sorted(glob.glob(os.path.join(raw, "kw_*.tsv"))):
    kw = os.path.basename(f)[3:-4]
    L = open(f).read().split("\n")
    for i, l in enumerate(L):
        if l.startswith("#Name:"):
            n = l.split(":", 1)[1].strip()
            t = L[i + 1].split(":", 1)[1].strip() if i + 1 < len(L) and L[i + 1].startswith("#Title") else ""
            if n and n.count("/") <= (3 if n.startswith("J/") else 1):
                cats[n] = t; src[n].add(kw)
keep = {}
for n, t in cats.items():
    if src[n] & {"brown_dwarfs", "ultracool", "Backyard_Worlds"} or re.search(
            r"brown|[LTY] dwarf|[LTY]-dwarf|ultra-?cool|cool dwarf|late-M|M dwarf|low-mass|WISE|substellar|proper motion|nearby|solar neigh|census|parallax", t, re.I):
        keep[n] = t
EXTRA = {  # surveys and lists named in the task, added whatever the keyword search returned
 "II/365": "CatWISE2020 (Marocco+, 2021)", "II/328": "AllWISE (Cutri+ 2013)", "II/363": "unWISE (Schlafly+, 2019)",
 "II/349": "Pan-STARRS1 DR1 (Chambers+, 2016)", "I/355": "Gaia DR3", "II/246": "2MASS PSC", "V/154": "SDSS DR16",
 "II/367": "VHS DR5", "II/319": "UKIDSS LAS DR9", "II/343": "VIKING DR2", "II/371": "DES DR2", "B/vsx": "AAVSO VSX",
 "J/ApJS/253/7": "", "J/ApJS/271/55": "", "J/ApJ/889/74": "", "J/ApJ/899/123": "", "J/AJ/168/211": "",
 "J/A+A/695/A195": "", "J/AJ/144/148": "", "J/MNRAS/489/5301": "", "J/MNRAS/522/1951": "", "J/AJ/166/103": "",
 "J/AJ/167/253": "", "J/AJ/164/3": "", "J/AJ/163/116": "", "J/ApJS/234/1": "", "J/A+A/669/A139": "",
 "J/A+A/619/L8": "", "J/MNRAS/485/4423": "", "J/ApJS/240/19": "", "J/A+A/589/A49": "", "J/ApJ/817/112": "",
 "J/ApJS/224/36": "", "J/ApJ/783/122": "", "J/ApJS/197/19": "", "J/ApJS/205/6": "", "J/MNRAS/433/457": "",
}
for n, t in EXTRA.items():
    if n not in keep:
        keep[n] = t or cats.get(n, "(fixed list; title not returned by keyword search)")
        src[n].add("fixed_list")
with open(os.path.join(HERE, "vizier_catalogues.tsv"), "w") as o:
    o.write("catalogue\ttitle\tfound_by\n")
    for n in sorted(keep):
        o.write("%s\t%s\t%s\n" % (n, keep[n], ",".join(sorted(src[n]))))
print(len(keep), "catalogues")
