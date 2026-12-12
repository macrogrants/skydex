"""Generate visual_veto.csv from blind sheet inspection (author inspected all 20 sheets, codes only).
Overrides are the only non-default classes; default is disk_nobar (no separable bar seen at sheet scale).
Runs on kurn; writes work/muse_barfrac/visual_veto.csv"""
import csv
over = {
    "BF-1049-01": ("bar_weak", "elongated core with west knot; possible bar or blend, not clear"),
    "BF-1049-06": ("bar_weak", "central elongation roughly horizontal inside rounder outer disk; weak visual bar only"),
    "BF-1049-15": ("artefact_blend", "bright clumpy disturbed morphology; no separable bar"),
    "BF-1049-21": ("bar_weak", "inclined spiral, central elongation offset from arms; weak visual bar only"),
    "BF-1049-22": ("artefact_blend", "disturbed spiral morphology; no separable bar"),
    "BF-1049-33": ("artefact_blend", "two galaxies in stamp, centre galaxy plus bright companion below; blend"),
    "BF-1062-01": ("artefact_blend", "saturated/overbright core blob; no separable bar"),
    "BF-1062-02": ("artefact_blend", "clumpy irregular fragments, catalogue centre between clumps"),
    "BF-1062-05": ("artefact_blend", "bright-star spikes at centre and stamp half uncovered"),
    "BF-1062-11": ("artefact_blend", "superposed vertical galaxy and horizontal disk crossing at centre"),
    "BF-1062-12": ("artefact_blend", "arc/fragment system, catalogue centre not on a galaxy core"),
    "BF-1062-16": ("artefact_blend", "coadd coverage edge through upper stamp, galaxy cut by edge"),
    "BF-1062-27": ("artefact_blend", "touching pair west component merged with centre galaxy"),
    "BF-1062-31": ("artefact_blend", "diagonal touching pair at centre"),
    "BF-1084-03": ("bar_weak", "inclined spiral, central elongation aligned with arms; weak visual bar only"),
    "BF-1084-04": ("artefact_blend", "disturbed comma-shaped merger-like morphology; no separable bar"),
    "BF-1084-05": ("artefact_blend", "bright-star spikes overlap centre from south-west star"),
    "BF-1084-06": ("artefact_blend", "edge-on disk crossed by bright-star spike lines through centre"),
    "BF-1084-09": ("artefact_blend", "faint speck at centre beside halo of very bright star"),
    "BF-1084-10": ("artefact_blend", "double-lobed touching pair at centre"),
    "BF-1084-19": ("artefact_blend", "vertical galaxy blended with companion to north-west"),
    "BF-1084-27": ("artefact_blend", "bright-star spikes only; no galaxy at catalogue centre"),
    "BF-1084-28": ("artefact_blend", "saturated bright star at centre with spikes"),
    "BF-1084-29": ("artefact_blend", "clumpy group, catalogue centre between components"),
    "BF-1084-35": ("artefact_blend", "inclined disk with spiky bright star at south-east tip overlapping centre; classifier bar_clear rejected visually"),
    "BF-1084-37": ("artefact_blend", "round galaxy crossed by bright-star spike lines through centre"),
}
rows = []
for prog in ["1049", "1062", "1084"]:
    for i in range(1, 41):
        code = f"BF-{prog}-{i:02d}"
        cls, note = over.get(code, ("disk_nobar", "no separable bar at sheet scale in F158 and second filter"))
        rows.append(dict(code=code, visual_class=cls, visual_note=note))
with open("work/muse_barfrac/visual_veto.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["code", "visual_class", "visual_note"])
    w.writeheader(); w.writerows(rows)
from collections import Counter
print(Counter(r["visual_class"] for r in rows))
