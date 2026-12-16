import requests

for i, (a, b) in enumerate([(3096, 3156), (3828, 3884), (4099, 4207)]):
    p = dict(
        COMMAND="-95",
        CENTER="@0",
        EPHEM_TYPE="VECTORS",
        START_TIME="JD" + str(2457000 + a),
        STOP_TIME="JD" + str(2457000 + b),
        STEP_SIZE="2h",
        REF_PLANE="FRAME",
        CSV_FORMAT="YES",
        VEC_TABLE="1",
        OUT_UNITS="KM-S",
        OBJ_DATA="NO",
    )
    r = requests.get(
        "https://ssd.jpl.nasa.gov/api/horizons.api",
        params={"format": "text", **{k: "'" + v + "'" for k, v in p.items()}},
        timeout=60,
    )
    r.raise_for_status()
    print(r.status_code, r.text[:280])
    open(f"eph{i}.txt", "w").write(r.text)
