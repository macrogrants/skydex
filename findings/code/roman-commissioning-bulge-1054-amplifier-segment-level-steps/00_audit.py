"""00_audit.py -- schema/metadata audit for muse_bulgegain (bulge 1054 per-amplifier
segment-step census).

Audit ONLY: reads ASDF header YAML text (metadata) by HTTP range request; no
pixel values are read, no statistic computed. Purpose:
  1. inventory arrays (amp33, border_ref_pix_*) to source segment geometry,
  2. dump every meta key of one L2 _cal.asdf and one _wcs.asdf of program
     1054 and search for amplifier/readout/channel keywords,
  3. record what IS and IS NOT documented on-disk.
Outputs: work/muse_bulgegain/audit_l2meta.txt
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l3io

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "work", "muse_bulgegain", "audit_l2meta.txt")
KEYS = [
    "roman/public/1054/L2/r0105401002001001001_0001_wfi01_f146_cal.asdf",
    "roman/public/1054/L2/r0105401002001001001_0001_wfi01_f146_wcs.asdf",
]

def main():
    lines = []
    def p(s=""):
        lines.append(s)

    for key in KEYS:
        ytxt, offs, fb, size = l3io.header(key)
        p("=" * 70)
        p("KEY " + key)
        p("size %d bytes, nblocks %s" % (size, len(offs) if offs else None))
        # all top-level arrays with shapes
        names = re.findall(r"\n  ([A-Za-z0-9_]+): !core/ndarray", ytxt)
        p("top-level arrays: %s" % names)
        for nm in ("data", "dq", "dq2", "err", "amp33",
                   "border_ref_pix_left", "border_ref_pix_right",
                   "border_ref_pix_top", "border_ref_pix_bottom",
                   "dq_border_ref_pix_left", "dq_border_ref_pix_top"):
            s = l3io.find_source(ytxt, nm)
            p("  %-24s %s" % (nm, s))
        # amp-related mentions anywhere in header text
        hits = [ln.strip() for ln in ytxt.splitlines()
                if re.search(r"amp|readout|read_pattern|channel|segment|gain|readnoise|ma_table|nresultants|read_noise", ln, re.I)]
        p("--- keyword lines in header YAML (%d) ---" % len(hits))
        for h in hits[:80]:
            p("  " + h[:220])
        # meta section: dump every key path (no values except scalars/short)
        p("--- meta key paths ---")
        mstart = ytxt.find("\nmeta:")
        metatxt = ytxt[mstart:] if mstart >= 0 else ""
        indent_key = re.compile(r"^(\s*)([A-Za-z0-9_]+):")
        depth = 0
        for ln in metatxt.splitlines():
            m = indent_key.match(ln)
            if not m:
                continue
            ind = len(m.group(1))
            if ind > 8:   # keep to depth <= 4 (2-space indent per level)
                continue
            val = ln.split(":", 1)[1].strip()
            show = val[:80] if val and not val.startswith("!") else ""
            p("  " + ln[:200])
        p("")
    with open(OUT, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("AUDIT_DONE ->", os.path.abspath(OUT))

if __name__ == "__main__":
    main()
