"""Tables and figure for the Neptune draft: copies the collector outputs into skydex/satellite/neptune-decam-moon-recovery/, bundling the
minor tables into one text file (one '### <name>' line before each), and checks the Skydex pull-request limits (95 files, 4 MB, 500 KB per
file, 150 KB per cut-out).  usage: python code/satellite/B9_products.py <caldat>"""
import os; os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
import sys, shutil, glob
night = sys.argv[1]; W = "work/satellite"; O = "skydex/satellite/neptune-decam-moon-recovery"; os.makedirs(O + "/code", exist_ok=True)
shutil.copy("%s/B7_%s_moons.webp" % (W, night), O + "/neptune_moons_stack.webp")
for a, b in (("B5_%s_first18_known_moons.csv" % night, "known_moons_inner18.csv"), ("B5_%s_known_moons.csv" % night, "known_moons_all61.csv"), ("B5_%s_first18_efficiency.csv" % night, "injection_efficiency_inner18.csv"), ("B5_%s_efficiency.csv" % night, "injection_efficiency_all61.csv"),
             ("RULES_B_2026-12-11.txt", "rules_moons.txt"), ("B2_rank_full.txt", "archive_ranking.txt")): shutil.copy("%s/%s" % (W, a), "%s/%s" % (O, b))
for old in ("known_moons.csv", "injection_efficiency.csv"):
    if os.path.exists(O + "/" + old): os.remove(O + "/" + old)
with open(O + "/tables_bundle.txt", "w") as f:
    for a in ("B5_%s_first18.txt" % night, "B8_%s_first18.txt" % night, "B5_%s_first18_survivors.csv" % night, "B8_%s_first18_halves.csv" % night, "B5_%s.txt" % night, "B8_%s.txt" % night, "B5_%s_survivors.csv" % night, "B8_%s_halves.csv" % night, "B5_%s_cov90.txt" % night, "B7_%s.txt" % night, "B5_%s_ccd_depth.csv" % night, "B6_slow_%s.csv" % night, "B6_match_%s.csv" % night, "B10_slow_known_%s.csv" % night, "B0_literature.txt", "A0_planet_geometry.txt"):
        p = "%s/%s" % (W, a)
        if os.path.exists(p): f.write("### %s\n" % a + open(p).read().rstrip("\n") + "\n\n")
shutil.copy("%s/B10_slow_known_%s.txt" % (W, night), O + "/slow_movers_known_object_check.txt")
# required acknowledgement text, cut verbatim out of the saved NOIRLab pages (fetched read-only on 2026-12-12 UTC)
import re, html
def page(f):
    t = open("%s/noirlab_pages/%s.html" % (W, f), encoding="utf-8", errors="replace").read(); t = re.sub(r"(?is)<(script|style|nav).*?</\1>", " ", t); return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
ack = page("ack"); about = page("about"); END = "under a cooperative agreement with the U.S. National Science Foundation."
a = ack.index("7.1.3 DECam (Dark Energy Camera) data", ack.index("7. Community Science and Data Center (CSDC) 7.1 Astro Data Archive")); b = ack.index("This research draws upon DECam data", a); c = ack.index("Based on observations at NSF Cerro Tololo Inter-American Observatory", b); c2 = ack.index(END, c) + len(END)
p1 = ack.index("Raw imaging data were processed with the DECam Community Pipeline"); p2 = ack.index("379.", p1) + 4; q1 = about.index("This research uses services or data provided by the Astro Data Archive"); q2 = about.index("National Science Foundation.", q1) + len("National Science Foundation.")
with open(O + "/acknowledgement_noirlab.txt", "w") as f:
    f.write("Acknowledgement text required by NSF NOIRLab for DECam data taken from the Astro Data Archive.\n"
            "Copied verbatim on 2026-12-12 (UTC) from https://noirlab.edu/science/about/scientific-acknowledgments (section 7.1.3, regular-length articles;\n"
            "and the DECam Community Pipeline statement of section 7.1.1) and from https://astroarchive.noirlab.edu/about/ (Acknowledgment).\n"
            "The page asks for the proposal ID and PI to be inserted in the last sentence. For the frames used here: NOIRLab Prop. ID 2025B-213846; PI: Pandey\n"
            "(the archive headers give the family name only: DTPI = PROPOSER = 'Pandey').\n\n"
            "### Section 7.1.3, DECam data on the NSF Victor M. Blanco 4-meter Telescope (verbatim)\n" + ack[b:c2].strip() + "\n\n"
            "### The last sentence with the proposal inserted\n" + ack[c:c2].strip().replace("NOIRLab Prop. ID XXXXX-XXXX; PI: First initial Last name", "NOIRLab Prop. ID 2025B-213846; PI: Pandey") + "\n\n"
            "### DECam Community Pipeline (verbatim)\n" + ack[p1:p2].strip() + "\n\n"
            "### Astro Data Archive, About page (verbatim)\n" + about[q1:q2].strip() + "\n")
for s in ("B1_inventory.py", "B2_rank.py", "B3_fetch_decam.py", "B4a_ccd_map.py", "B4_stack.py", "B4_run_gated.sh", "B5_collect.py", "B6_known.py", "B7_stamps.py", "B8_halves.py", "B9_products.py", "B10_slow_known.py"): shutil.copy("code/satellite/" + s, O + "/code/" + s)
fs = [p for p in glob.glob(O + "/**", recursive=True) if os.path.isfile(p)]; tot = sum(os.path.getsize(p) for p in fs); big = [p for p in fs if os.path.getsize(p) > 500000]; cut = [p for p in fs if p.endswith(".webp") and os.path.getsize(p) > 150000]
print("%d files, %.2f MB; over 500 KB: %s; cut-outs over 150 KB: %s" % (len(fs), tot / 1e6, big, cut))
if len(fs) > 95 or tot > 4e6 or big or cut: sys.exit("LIMIT EXCEEDED")
