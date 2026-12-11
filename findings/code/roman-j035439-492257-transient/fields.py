"""Field definitions: which exposures form which epoch / half (for controls)."""

def _label_1062(r):
    # r01062 EE PPP ...: execution plan = epoch (01: 2026-09-29, 02: 2026-10-11), pass = visit (001/002, ~3 h apart, roll differs ~4.5-5 deg)
    return ("E" + r.exp[7:8], "a" if r.exp[8:11] == "001" else "b")

def _label_1049(r):
    # three epochs (execution plan 01/02/03); 4-point BOXGAP4 dither: exposures 1,2 = half a; 3,4 = half b
    return ("E" + r.exp[7:8], "a" if int(r.exp[-4:]) <= 2 else "b")

_PFAC_DATES = {"2026-10-01": "E0", "2026-10-14": "E1", "2026-10-29": "E2", "2026-11-06": "E3", "2026-12-01": "E4"}
_PFAC_DEC0 = {"E0": 73.050, "E1": 73.064, "E2": 73.064, "E3": 73.064, "E4": 73.089}
def _label_1084(r):
    # PFAC deep field: epochs by UT date, 294 s exposures only; 4-point BOXGAP4 dither (several exposures per position)
    if r.ma != "IM_294_16" or r.dither != "BOXGAP4_1": return (None, None)
    e = _PFAC_DATES.get(r.start[:10])
    if e is None: return (None, None)
    return (e, "a" if r.dec_ref > _PFAC_DEC0[e] else "b")     # dither positions 1,2 (north pair) = half a; 3,4 = half b

def _label_1084_lc(r):
    # light-curve field: every program-1084 exposure NOT already in field pfac1084, one "epoch" per UT date (label DMMDD)
    if r.ma == "IM_294_16" and r.dither == "BOXGAP4_1" and r.start[:10] in _PFAC_DATES and r.filt.lower() in ("f158", "f184"): return (None, None)
    return ("D" + r.start[5:7] + r.start[8:10], "a")

FIELDS = {
    "hltds1062": dict(progs=["1062"], ra0=58.90, dec0=-49.24, filters=["f062", "f087", "f106", "f129", "f158", "f184"],
                      epochs=["E1", "E2"], label=_label_1062, same_epoch_relax=True),
    "cosmos1049": dict(progs=["1049"], ra0=150.23, dec0=2.35, filters=["f062", "f158"],
                       epochs=["E1", "E2", "E3"], label=_label_1049, same_epoch_relax=False),
    # E1,E2,E3 share pointing AND roll (236.1 deg); E0 (roll 265.0) and E4 (roll 210.2) are offset by <=0.13 deg
    "pfac1084": dict(progs=["1084"], ra0=264.40, dec0=73.06, filters=["f158", "f184"],
                     epochs=["E0", "E1", "E2", "E3", "E4"], label=_label_1084, same_epoch_relax=False,
                     # (run-time limit on the shared machine: three epoch pairs and the transient channel only)
                     pairs=[("E1", "E3"), ("E0", "E4"), ("E1", "E4")], channels="T"),
    # not searched: only used to build a light curve of a candidate from all remaining program-1084 exposures (22_lc_exposures.py)
    "pfac1084lc": dict(progs=["1084"], ra0=264.40, dec0=73.06, filters=["f087", "f106", "f129", "f158", "f184"], epochs=[], label=_label_1084_lc, same_epoch_relax=False),
}
