"""Cross-match screen QS episodes with the literature lists. usage: flag_new.py SBDB_JSON EPISODES_JSON"""
import json, re, sys
eps = json.load(open(sys.argv[2]))
d = json.load(open(sys.argv[1])); F = d['fields']; rows = {r[2]: dict(zip(F, r)) for r in d['data']}
known_qs = {'164207', '277810', '2013 LX28', '2014 OL339', '469219', '2022 YG', '2023 FW13', '2025 PN7', '3753', '2002 AA29', '2003 YN107', '2015 SO2', '2020 PP1'}
# Alessi & Jedicke 2026 (arXiv:2604.13296) tables A.1 and A.2: every object they list (any co-orbital regime)
aj = """1986 TO,1998 UP1,2000 PH5,2001 GO2,2002 AA29,2003 YN107,2004 GU9,2005 UH6,2005 QQ87,2006 FV35,2009 HE60,2009 SH2,2010 NY65,2010 SO16,2010 TK7,2011 UD21,2013 BS45,2013 LX28,2014 OL339,2015 SO2,2015 YA,2015 YQ1,2015 XX169,2016 CO246,2016 CA138,2016 HO3,2016 JA,2017 DR109,2017 FZ2,2017 SL16,2017 XQ60,2018 AN2,2018 PN22,2018 KS,2018 XW2,2019 GF1,2019 GM1,2019 SB6,2019 VL5,2019 XS,2019 YB4,2020 CX1,2020 PP1,2020 PN1,2020 XL5,2021 BA,2021 LF6,2021 XV,2022 UX1,2022 UU8,2022 VR1,2022 YG,2022 YF4,2023 FW13,2023 GC2,2023 QR1,2023 SP2,2023 TG14,2024 AV2,2024 JR16,2025 CJ,2025 BL,2025 FP4,2025 KR4,2025 PN7,2025 RB7,2025 SC,2002 VX91,2008 NP3,2010 VQ98,2013 RZ53,2014 UR,2015 XF261,2018 UC,2019 DJ1,2019 HM,2019 XH2,2020 FN3,2020 HO5,2021 EY1,2021 JE1,2022 RW3,2023 HM4,2023 OU,2023 RA10,2023 RX1,2023 SO11,2024 HB,2024 PT5,2025 DU7,2025 EM,2025 FP,2025 GL,2025 QM9,2025 UF5,2025 UK9""".split(',')
# Fenucci et al. 2026 (arXiv:2605.27683) table 1
fen = "2015 SO2,2016 CO246,2017 SL16,2017 YQ5,2020 CX1,2020 PN1,2021 VU12,2021 XS4,2022 UO10,2022 UP20,2022 UY,2022 YG,2022 VR1,2023 FW13,2024 JM2,2025 BL,2025 EK4,2025 KR4,2025 PN7,2025 VG5,2010 SO16,2016 HO3,2004 GU9".split(',')
lit = set(aj) | set(fen) | known_qs
def names(r):
    s = {r['pdes']}; m = re.search(r'\((\d{4} [A-Z]{2}\d*)\)', r['full_name'])
    if m: s.add(m.group(1))
    return s
out = []
for des, r in eps.items():
    row = rows[des]
    for e in r['eps']:
        out.append(dict(des=des, name=row['full_name'].strip(), lit=bool(names(row) & lit), **e,
                        U=row['condition_code'], arc=row['data_arc'], nobs=row['n_obs_used'], H=row['H'], first=row['first_obs'], last=row['last_obs']))
json.dump(out, open(sys.argv[2].replace('.json', '_flagged.json'), 'w'), indent=0)
for o in sorted(out, key=lambda o: (o['lit'], o['y0'])):
    print(f"{'LIT' if o['lit'] else 'NEW'} {o['name'][:26]:26s} {o['y0']:7.1f}-{o['y1']:7.1f} nx={o['n_cross']:3d} amp={o['amp_deg']:5.1f} d={o['dmin']:.3f}-{o['dmax']:.3f} U={o['U']} arc={o['arc']} nobs={o['nobs']} H={o['H']} obs={o['first']}..{o['last']}")
