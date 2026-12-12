# Rows refer to the final run (work/pm/kepler1087). The images attached were made with these commands on the second pass (PM_FIELD=kepler_p1, rows 731856, 9787596, 3308881); the eight objects have identical positions and motions in the final run (checked 2026-12-12).
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nice -n 19 .venv/bin/python code/pm/51_kepler_cutouts.py wd160 "pos:281.7594435,48.1912323,281.7595102,48.1905921,2012.4112,-11.06,159.76,r" work/pm/kepler1087/cut r 14
nice -n 19 .venv/bin/python code/pm/51_kepler_cutouts.py wd133 "pos:299.0495080,40.7919174,299.0490655,40.7914717,2011.7025,79.83,105.93,r" work/pm/kepler1087/cut r 14
nice -n 19 .venv/bin/python code/pm/51_kepler_cutouts.py wd95 "pos:293.1850921,49.4031490,293.1847896,49.4028274,2012.5497,49.64,81.00,r" work/pm/kepler1087/cut r 12
nice -n 19 .venv/bin/python code/pm/51_kepler_cutouts.py wdpair "1620631" work/pm/kepler1087/cut r 14
nice -n 19 .venv/bin/python code/pm/51_kepler_cutouts.py wd67 "13608557" work/pm/kepler1087/cut r 12
nice -n 19 .venv/bin/python code/pm/51_kepler_cutouts.py wd64 "5003509" work/pm/kepler1087/cut r 12
nice -n 19 .venv/bin/python code/pm/51_kepler_cutouts.py ucd278 "pos:291.8098964,38.6304015,291.8096504,38.6315548,2011.7162,45.66,-274.48,y" work/pm/kepler1087/cut y 20
nice -n 19 .venv/bin/python code/pm/51_kepler_cutouts.py ucd160 "pos:291.1475352,39.6601054,291.1474927,39.6607284,2012.1822,8.00,-152.91,y" work/pm/kepler1087/cut y 16
