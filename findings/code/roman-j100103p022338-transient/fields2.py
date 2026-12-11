"""Field definitions of the second search: programs whose per-exposure L4 catalogues are combined, and an optional sky box
(ra_min, ra_max, dec_min, dec_max) selecting exposures by footprint centre.  Epochs are NOT hand-labelled: they are the groups of
exposures separated by >= 0.5 d (t2lib.load_exposures).  'min_pixsets' is the number of distinct pointings (pixel sets) a source
must be detected on within one epoch; fields whose visits are a single undithered pointing use 1 and say so."""
FIELDS = {
    # re-runs of the first search's fields
    "hltds1062": dict(progs=["1062"]),
    "cosmos1049": dict(progs=["1049"]),
    "pfac1084": dict(progs=["1084", "1088", "1033"], box=(258.0, 271.0, 72.0, 74.3)),
    # program 1028 (F129/F146 visits near PFAC, NEP and at RA 229 Dec +72) was not fetched: its catalogues are not in the fields below
    # new fields
    "nep1042": dict(progs=["1042", "1096", "1012", "1015", "1033", "1034"], box=(262.0, 272.5, 63.5, 66.8)),
    "c1020": dict(progs=["1020"]),
    "gap1089": dict(progs=["1089"], box=(45.0, 65.0, -55.0, -40.0)),
    "std1009": dict(progs=["1009", "1093"], box=(250.0, 260.0, 31.0, 38.0)),
    "grism1013": dict(progs=["1013", "1016"]),
    "p1028hi": dict(progs=["1028"], box=(215.0, 245.0, 68.0, 76.0)),
    "kepler1087": dict(progs=["1087", "1026"]),
    # tuning only (known-transient recovery and controls before the cuts were frozen): program 1084 alone
    "pfac1084only": dict(progs=["1084"]),
    "k1043": dict(progs=["1043", "1007", "1087"], box=(292.0, 297.5, 44.8, 48.0)),
}
