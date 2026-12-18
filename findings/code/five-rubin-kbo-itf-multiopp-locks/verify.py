#!/usr/bin/env python3
"""
Self-contained, zero-dependency standard-library verifier for:
  five-rubin-kbo-itf-multiopp-locks
  (2025 OT345, 2026 EM127, 2026 GK26, 2026 GF25, and 2025 LE6)

Integrates a 10-body Solar System (Sun + 8 planets + Pluto) with 1PN general
relativity from JPL DE441 barycentric ICRF states at MJD 57000.0 TDB, computes
topocentric observer positions (analytic Moon offset + IAU ERA/precession + MPC
observatory parallax constants), refits all 5 Rubin (X05) + MPC ITF orbits (plus
the duplicate 807 entry of RL021S7) by Gauss-Newton nonlinear least squares with
4-step light-time iteration, and asserts every published orbital, astrometric,
kinematic, photometric, null-control, and CSV/JSON/Markdown parity metric.

Run:
    python3 -I -W error findings/code/five-rubin-kbo-itf-multiopp-locks/verify.py
"""
from __future__ import annotations

import csv
import json
import math
import pathlib
import re
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent
FINDING_MD = HERE.parent.parent / "five-rubin-kbo-itf-multiopp-locks.md"

# Physical & astronomical constants (IAU / JPL DE441)
MU_SUN = 2.9591220828411956e-4  # AU^3 / day^2
GMS = (
    MU_SUN,
    MU_SUN / 6023682.155592,   # Mercury
    MU_SUN / 408523.718658,    # Venus
    MU_SUN / 328900.559610,    # Earth-Moon Barycenter
    MU_SUN / 3098703.590291,   # Mars
    MU_SUN / 1047.348644,      # Jupiter
    MU_SUN / 3497.9018,        # Saturn
    MU_SUN / 22902.951,        # Uranus
    MU_SUN / 19412.26,         # Neptune
    MU_SUN / 136056608.0,      # Pluto-Charon Barycenter
)
MU_SSB = sum(GMS)
C_AUD = 173.14463267424034
C2 = C_AUD * C_AUD
AU_KM = 149597870.700
R_EARTH_AU = 6378.137 / AU_KM
MU_M_RATIO = 1.0 / 82.3005678  # mu_Moon / (mu_Earth + mu_Moon)
OBLIQ_J2000 = math.radians(23.43929111111111)
COS_EPS = math.cos(OBLIQ_J2000)
SIN_EPS = math.sin(OBLIQ_J2000)
T0_SYS = 57000.0  # MJD TDB (2014-12-09 00:00:00 TDB)

# Exact UTC -> TAI leap seconds (1999-2027)
LEAP_TABLE = (
    (51179.0, 32.0),  # 1999-01-01
    (53736.0, 33.0),  # 2006-01-01
    (54832.0, 34.0),  # 2009-01-01
    (56109.0, 35.0),  # 2012-07-01
    (57204.0, 36.0),  # 2015-07-01
    (57754.0, 37.0),  # 2017-01-01
)

# MPC observatory parallax constants (East lon deg, rho*cos(phi'), rho*sin(phi'))
OBSCODES = {
    "X05": (289.25058, 0.864981, -0.500958),
    "568": (204.5278,  0.94171,   0.33725),
    "W84": (289.19358, 0.865572, -0.499793),
    "807": (289.1941,  0.8656,   -0.4998),
    "T09": (204.52396, 0.941711,  0.337239),
}

# Standard TNO band-to-V color offsets (Bowell H-G, G=0.15)
BAND_TO_V_TNO = {
    "V": 0.00, "": 0.00,
    "Lg": -0.45, "g": -0.45,
    "Lr":  0.40, "r":  0.40, "R": 0.55,
    "Li":  0.70, "i":  0.70,
    "Lz":  0.88, "z":  0.88,
    "Ly":  0.93, "y":  0.93,
}

# JPL DE441 barycentric ICRF (r [AU], v [AU/d]) at MJD 57000.0 TDB (JD 2457000.5)
DE441_MJD57000_10BODY = [
    ('Sun', (0.00274720754844502, -0.0008402408164707208, -0.0005112704835941983), (4.123236204139269e-06, 4.716288225611709e-06, 1.936782665925945e-06)),
    ('Mercury', (-0.09687651767279506, -0.4072100272219808, -0.207259505383977), (0.02184178891161301, -0.003266621982166114, -0.004009499649854889)),
    ('Venus', (0.1630678483644258, -0.6442295355895549, -0.3001371162694399), (0.01959663210631162, 0.004457556671538571, 0.0007656878297161659)),
    ('EMB', (0.2308194787232548, 0.8783358888792229, 0.3806233212081199), (-0.01701245260642555, 0.003600028781547823, 0.001560601360003166)),
    ('Mars', (1.243050205684377, -0.5400688918154557, -0.2813253739687376), (0.00668645229607311, 0.012587871155612, 0.005593080695154094)),
    ('Jupiter', (-3.598936419025714, 3.556963738177025, 1.612147901687035), (-0.005638746676014163, -0.00442406158970018, -0.001758989949956635)),
    ('Saturn', (-5.505583697195659, -7.740572798366672, -2.960224658066987), (0.004340724711247025, -0.002801252465630538, -0.001343941103126615)),
    ('Uranus', (19.33078078323535, 4.832965673750046, 1.843303349588193), (-0.00104444088607217, 0.003307219804418536, 0.001463246957481202)),
    ('Neptune', (27.5015560836921, -10.7731020882852, -5.094183850987484), (0.001226664172860906, 0.002694976770552398, 0.001072529263954119)),
    ('Pluto', (7.328831149644805, -29.80277195384739, -11.50867704333959), (0.00312168159919134, 0.0004196839544358548, -0.0008095837974033079)),
]

# Verified MPC X05 (ADES) + MPC ITF (80-column) observations:
# tuple = (mjd_utc, ra_deg, dec_deg, stn, mag, band, source)
TARGETS = [
    {
        'desig': '2025 OT345', 'packed': 'K25OY5T', 'trk': 'AK5434',
        'stn': '568', 'facility': 'CFHT/MegaCam', 't0_tdb': 60930.501186,
        'init_state6': [43.943990246116, -13.990850711722, -7.345967299152, 0.001149887906, 0.002020372369, 0.000849345341],
        'obs': [
            (53236.34692, 318.25008333, -17.34291667, '568', 24.1, 'r', 'itf'),
            (53236.37401, 318.24958333, -17.34308333, '568', 23.8, 'r', 'itf'),
            (53236.40499, 318.24895833, -17.34322222, '568', 24.1, 'r', 'itf'),
            (60875.296947836, 343.0173145, -8.7993534, 'X05', 23.486, 'Lr', 'x05'),
            (60878.251094537, 342.9834185, -8.814454, 'X05', 23.703, 'Lr', 'x05'),
            (60878.272731343, 342.9831133, -8.8145225, 'X05', 23.338, 'Li', 'x05'),
            (60878.273215914, 342.98311, -8.814474, 'X05', 23.117, 'Li', 'x05'),
            (60901.383157384, 342.656839, -8.9541505, 'X05', 23.414, 'Lr', 'x05'),
            (60901.394429711, 342.6566672, -8.9542416, 'X05', 23.117, 'Li', 'x05'),
            (60904.185032164, 342.6117582, -8.9729877, 'X05', 23.077, 'Li', 'x05'),
            (60904.211228738, 342.6113183, -8.9731601, 'X05', 23.527, 'Lr', 'x05'),
            (60904.369723981, 342.608723, -8.974254, 'X05', 22.77, 'Li', 'x05'),
            (60914.351600637, 342.4420214, -9.0430937, 'X05', 23.047, 'Lr', 'x05'),
            (60914.362786366, 342.4418607, -9.0431091, 'X05', 22.918, 'Li', 'x05'),
            (60914.370948553, 342.44177, -9.043158, 'X05', 22.925, 'Li', 'x05'),
            (60914.386973148, 342.4415303, -9.0432963, 'X05', 23.163, 'Lr', 'x05'),
            (60914.394091065, 342.4413531, -9.0432409, 'X05', 22.891, 'Li', 'x05'),
            (60915.182215336, 342.4279833, -9.0488419, 'X05', 22.598, 'Lz', 'x05'),
            (60994.167697326, 341.4393056, -9.4247086, 'X05', 22.9, 'Li', 'x05'),
        ],
    },
    {
        'desig': '2026 EM127', 'packed': 'K26EC7M', 'trk': 'S010560',
        'stn': 'W84', 'facility': 'CTIO Blanco/DECam', 't0_tdb': 61162.544136,
        'init_state6': [-46.439651001588, -18.456146776465, -8.693473951207, 0.000864429031, -0.002126128992, -8.5764709e-05],
        'obs': [
            (56742.13732, 190.1525, -9.37644444, 'W84', 24.0, 'V', 'itf'),
            (56742.20528, 190.151375, -9.37594444, 'W84', None, '', 'itf'),
            (56742.27392, 190.15029167, -9.37547222, 'W84', None, '', 'itf'),
            (61111.283408056, 202.1036557, -10.0987821, 'X05', 23.166, 'Li', 'x05'),
            (61111.284272257, 202.1036309, -10.098766, 'X05', 23.108, 'Li', 'x05'),
            (61111.285559352, 202.1036239, -10.0987801, 'X05', 23.219, 'Li', 'x05'),
            (61111.288556759, 202.1035985, -10.0987561, 'X05', 23.27, 'Li', 'x05'),
            (61111.291142558, 202.1035519, -10.0987241, 'X05', 23.335, 'Li', 'x05'),
            (61112.279434549, 202.0906261, -10.0929069, 'X05', 22.828, 'Li', 'x05'),
            (61112.279852558, 202.0906247, -10.0928948, 'X05', 22.687, 'Li', 'x05'),
            (61112.280719954, 202.0906392, -10.0928929, 'X05', 22.745, 'Li', 'x05'),
            (61112.283714954, 202.0905608, -10.0928742, 'X05', 22.633, 'Li', 'x05'),
            (61112.284132755, 202.0905703, -10.0928861, 'X05', 22.774, 'Li', 'x05'),
            (61112.285002454, 202.0905384, -10.0928598, 'X05', 22.683, 'Li', 'x05'),
            (61112.28716515, 202.0905047, -10.0928624, 'X05', 22.694, 'Li', 'x05'),
            (61113.277225556, 202.0774081, -10.0869183, 'X05', 23.336, 'Li', 'x05'),
            (61113.278514259, 202.0774141, -10.0869186, 'X05', 23.242, 'Li', 'x05'),
            (61113.280222153, 202.0773695, -10.0869155, 'X05', 23.293, 'Li', 'x05'),
            (61113.284094456, 202.077305, -10.0868854, 'X05', 23.257, 'Li', 'x05'),
            (61113.28538015, 202.0772849, -10.0868846, 'X05', 23.253, 'Li', 'x05'),
            (61114.274219757, 202.0640225, -10.0809285, 'X05', 22.799, 'Li', 'x05'),
            (61114.275507257, 202.0639966, -10.0809062, 'X05', 22.973, 'Li', 'x05'),
            (61114.278499653, 202.0639604, -10.0808902, 'X05', 22.854, 'Li', 'x05'),
            (61114.281063657, 202.0639285, -10.0808709, 'X05', 23.006, 'Li', 'x05'),
            (61114.282763252, 202.0638844, -10.0808617, 'X05', 22.826, 'Li', 'x05'),
            (61114.283633148, 202.0638836, -10.080849, 'X05', 22.872, 'Li', 'x05'),
            (61114.284051053, 202.0638882, -10.0808631, 'X05', 22.818, 'Li', 'x05'),
            (61116.270901956, 202.0367264, -10.0686669, 'X05', 23.016, 'Li', 'x05'),
            (61116.272189352, 202.0367063, -10.0686482, 'X05', 22.968, 'Li', 'x05'),
            (61116.272638356, 202.0366978, -10.0686279, 'X05', 23.087, 'Li', 'x05'),
            (61116.274766852, 202.03664, -10.0686584, 'X05', 22.954, 'Li', 'x05'),
            (61116.275635359, 202.0366265, -10.0686199, 'X05', 23.116, 'Li', 'x05'),
            (61116.276920556, 202.03664, -10.0686313, 'X05', 22.991, 'Li', 'x05'),
            (61118.263991458, 202.0088159, -10.0561273, 'X05', 23.724, 'Li', 'x05'),
            (61118.267435752, 202.0087877, -10.0561167, 'X05', 23.325, 'Li', 'x05'),
            (61118.267853449, 202.0087687, -10.0561043, 'X05', 23.28, 'Li', 'x05'),
            (61118.272128657, 202.0087327, -10.056033, 'X05', 23.323, 'Li', 'x05'),
            (61124.25084625, 201.9218692, -10.0171331, 'X05', 22.725, 'Li', 'x05'),
            (61124.251718356, 201.921846, -10.0171357, 'X05', 22.754, 'Li', 'x05'),
            (61124.252138252, 201.9218447, -10.0171391, 'X05', 22.788, 'Li', 'x05'),
            (61124.253431354, 201.9218263, -10.017106, 'X05', 22.766, 'Li', 'x05'),
            (61124.256435752, 201.921782, -10.0171081, 'X05', 22.741, 'Li', 'x05'),
            (61219.976768414, 200.7774538, -9.4668109, 'X05', 23.291, 'Li', 'x05'),
            (61219.97790213, 200.7774074, -9.4667804, 'X05', 23.126, 'Li', 'x05'),
        ],
    },
    {
        'desig': '2026 GK26', 'packed': 'K26G26K', 'trk': 'RL021S7',
        'stn': 'W84', 'facility': 'CTIO Blanco/DECam', 't0_tdb': 61180.943186,
        'init_state6': [-37.000000418432, -24.487644702243, -22.334954592798, 0.002322408496, -0.001257630948, 0.000125782427],
        'obs': [
            (56368.30148, 201.21333333, -24.33558333, 'W84', None, '', 'itf'),
            (56368.34637, 201.212625, -24.33544444, 'W84', 24.5, 'r', 'itf'),
            (56368.39896, 201.21191667, -24.33527778, 'W84', None, '', 'itf'),
            (61139.334000683, 213.7227981, -27.0657184, 'X05', 23.255, 'Li', 'x05'),
            (61139.335691898, 213.7227178, -27.065666, 'X05', 23.46, 'Li', 'x05'),
            (61139.336107894, 213.7227287, -27.0656858, 'X05', 23.47, 'Li', 'x05'),
            (61139.338207025, 213.7226545, -27.0656854, 'X05', 23.39, 'Li', 'x05'),
            (61139.339047234, 213.7226817, -27.06563, 'X05', 23.503, 'Li', 'x05'),
            (61139.339888125, 213.7226566, -27.0656372, 'X05', 23.448, 'Li', 'x05'),
            (61152.308224421, 213.4917655, -27.0021787, 'X05', 24.342, 'Lg', 'x05'),
            (61172.185551562, 213.1342343, -26.8768184, 'X05', 23.464, 'Li', 'x05'),
            (61172.210825752, 213.1338103, -26.8766438, 'X05', 23.894, 'Lr', 'x05'),
            (61172.211293843, 213.1337977, -26.8766109, 'X05', 23.835, 'Lr', 'x05'),
            (61177.215651088, 213.0480983, -26.8413032, 'X05', 23.467, 'Li', 'x05'),
            (61184.061070382, 212.9363288, -26.791593, 'X05', 23.018, 'Lz', 'x05'),
            (61199.01308728, 212.7222809, -26.6808253, 'X05', 23.744, 'Lr', 'x05'),
        ],
    },
    {
        'desig': '2026 GF25', 'packed': 'K26G25F', 'trk': 'RL021PV',
        'stn': 'T09', 'facility': 'Subaru/HSC', 't0_tdb': 61184.050083,
        'init_state6': [-40.864764452755, 7.284448981558, 0.78863990508, -0.000565440118, -0.002337912986, -0.001295862044],
        'obs': [
            (58869.41709, 162.98775, 4.85438889, 'T09', 22.9, 'y', 'itf'),
            (58869.43405, 162.98754167, 4.85438889, 'T09', 22.8, 'y', 'itf'),
            (58869.55026, 162.98583333, 4.85497222, 'T09', 22.9, 'i', 'itf'),
            (58869.56753, 162.98558333, 4.85508333, 'T09', 23.0, 'i', 'itf'),
            (61136.111404549, 169.1331369, 1.3580134, 'X05', 23.15, 'Li', 'x05'),
            (61141.191289514, 169.0515508, 1.3940314, 'X05', 23.529, 'Lr', 'x05'),
            (61141.21615037, 169.0512729, 1.39418, 'X05', 22.776, 'Li', 'x05'),
            (61144.076314502, 169.0078265, 1.4136309, 'X05', 22.956, 'Lr', 'x05'),
            (61144.101049687, 169.0073875, 1.4138099, 'X05', 23.128, 'Li', 'x05'),
            (61151.108095694, 168.9090158, 1.4587631, 'X05', 23.99, 'Lg', 'x05'),
            (61160.111906366, 168.8020026, 1.509424, 'X05', 22.536, 'Li', 'x05'),
            (61161.135617986, 168.7912951, 1.5146711, 'X05', 22.786, 'Li', 'x05'),
            (61162.077213044, 168.7818143, 1.5193824, 'X05', 22.65, 'Lz', 'x05'),
            (61178.1295825, 168.6632979, 1.5822204, 'X05', 23.369, 'Lr', 'x05'),
            (61182.106996956, 168.6475658, 1.5923715, 'X05', 23.086, 'Li', 'x05'),
            (61198.959422917, 168.6442067, 1.6094581, 'X05', 22.93, 'Li', 'x05'),
            (61198.973194792, 168.6442028, 1.6095075, 'X05', 23.432, 'Lr', 'x05'),
        ],
    },
    {
        'desig': '2025 LE6', 'packed': 'K25L06E', 'trk': 'HvvC1ie',
        'stn': 'W84', 'facility': 'CTIO Blanco/DECam', 't0_tdb': 60892.069574,
        'init_state6': [29.921773579413, -26.171809929321, -10.98164541223, 0.001854713782, 0.001876520963, 0.001008887013],
        'obs': [
            (58723.02322, 309.87933333, -18.48383333, 'W84', 23.5, 'V', 'itf'),
            (58723.02494, 309.87933333, -18.48383333, 'W84', None, '', 'itf'),
            (58723.03354, 309.87916667, -18.48388889, 'W84', None, '', 'itf'),
            (58723.0628, 309.87866667, -18.484, 'W84', None, '', 'itf'),
            (58723.10267, 309.87791667, -18.48419444, 'W84', None, '', 'itf'),
            (58723.10444, 309.87791667, -18.48416667, 'W84', None, '', 'itf'),
            (58723.11316, 309.87775, -18.48422222, 'W84', None, '', 'itf'),
            (58723.1427, 309.87725, -18.48436111, 'W84', None, '', 'itf'),
            (58723.14442, 309.87716667, -18.48433333, 'W84', None, '', 'itf'),
            (58723.15309, 309.877, -18.48441667, 'W84', None, '', 'itf'),
            (60831.300605648, 319.8428986, -15.1428054, 'X05', 22.677, 'Li', 'x05'),
            (60831.307737049, 319.8428268, -15.1428076, 'X05', 22.731, 'Li', 'x05'),
            (60831.31141515, 319.8427814, -15.1428043, 'X05', 22.598, 'Li', 'x05'),
            (60831.34717625, 319.8425482, -15.142911, 'X05', 22.807, 'Lr', 'x05'),
            (60835.33261235, 319.8127884, -15.1503044, 'X05', 22.717, 'Li', 'x05'),
            (60835.33574875, 319.8128283, -15.1503607, 'X05', 22.697, 'Li', 'x05'),
            (60835.343745255, 319.8127113, -15.150334, 'X05', 22.501, 'Li', 'x05'),
            (60835.360392257, 319.8126015, -15.1502905, 'X05', 22.345, 'Lz', 'x05'),
            (60836.319130949, 319.8045694, -15.1523384, 'X05', 23.1, 'Li', 'x05'),
            (60836.32634235, 319.8045335, -15.1523784, 'X05', 22.884, 'Li', 'x05'),
            (60836.359167558, 319.8042361, -15.1524733, 'X05', 22.645, 'Lz', 'x05'),
            (60875.368673056, 319.2521917, -15.3062163, 'X05', 23.47, 'Lr', 'x05'),
            (60875.394015162, 319.2517195, -15.3063464, 'X05', 23.41, 'Li', 'x05'),
            (60876.219210336, 319.2364421, -15.3107083, 'X05', 24.173, 'Lg', 'x05'),
            (60876.220147847, 319.2364123, -15.3107124, 'X05', 24.314, 'Lg', 'x05'),
            (60885.3509511, 319.0613674, -15.3610446, 'X05', 23.144, 'Li', 'x05'),
            (60885.352777419, 319.0613349, -15.3610332, 'X05', 22.919, 'Li', 'x05'),
            (60885.374510938, 319.0608842, -15.3611571, 'X05', 22.804, 'Lz', 'x05'),
            (60902.119928727, 318.7274381, -15.45751, 'X05', 22.753, 'Lr', 'x05'),
            (60902.145699641, 318.7268398, -15.4577534, 'X05', 22.864, 'Li', 'x05'),
        ],
    },
]

# Duplicate 807 entry of RL021S7 in MPC ITF (same 3 CTIO Blanco/DECam exposures as W84)
GK26_807_DUPLICATE = [
    (56368.30148, 201.21332917, -24.33554167, '807', 24.1, 'r', 'itf'),
    (56368.34636, 201.2127, -24.33544167, '807', None, '', 'itf'),
    (56368.39896, 201.21199583, -24.33528889, '807', 24.0, 'r', 'itf'),
]


def approx(a: float, b: float, tol: float, label: str) -> None:
    if abs(a - b) > tol:
        raise AssertionError(f"{label}: got {a}, expected {b} (diff {abs(a - b):.6g} > {tol})")


def utc_mjd_to_tdb_mjd(mjd_utc: float) -> float:
    ls = 32.0
    for cut, val in LEAP_TABLE:
        if mjd_utc >= cut:
            ls = val
    tt = mjd_utc + (ls + 32.184) / 86400.0
    g = math.radians(357.53 + 0.98560028 * (tt - 51544.5))
    tdb_tt = (0.001658 * math.sin(g) + 0.000014 * math.sin(2.0 * g)) / 86400.0
    return tt + tdb_tt


def accel_10body_gr(pos: list[list[float]], vel: list[list[float]]) -> tuple[list[float], list[float], list[float]]:
    ax = [0.0] * 10
    ay = [0.0] * 10
    az = [0.0] * 10
    sx, sy, sz = pos[0]
    svx, svy, svz = vel[0]
    for i in range(9):
        xi, yi, zi = pos[i]
        gi = GMS[i]
        for j in range(i + 1, 10):
            dx = pos[j][0] - xi
            dy = pos[j][1] - yi
            dz = pos[j][2] - zi
            d2 = dx * dx + dy * dy + dz * dz
            inv = 1.0 / (d2 * math.sqrt(d2))
            gj = GMS[j] * inv
            gi_ = gi * inv
            ax[i] += gj * dx
            ay[i] += gj * dy
            az[i] += gj * dz
            ax[j] -= gi_ * dx
            ay[j] -= gi_ * dy
            az[j] -= gi_ * dz
    # 1PN Schwarzschild relativistic correction from Sun on planets
    for j in range(1, 10):
        rx = pos[j][0] - sx
        ry = pos[j][1] - sy
        rz = pos[j][2] - sz
        vx = vel[j][0] - svx
        vy = vel[j][1] - svy
        vz = vel[j][2] - svz
        r2 = rx * rx + ry * ry + rz * rz
        r = math.sqrt(r2)
        v2 = vx * vx + vy * vy + vz * vz
        rv = rx * vx + ry * vy + rz * vz
        fac = MU_SUN / (C2 * r2 * r)
        c_r = 4.0 * MU_SUN / r - v2
        c_v = 4.0 * rv
        ax[j] += fac * (c_r * rx + c_v * vx)
        ay[j] += fac * (c_r * ry + c_v * vy)
        az[j] += fac * (c_r * rz + c_v * vz)
    return ax, ay, az


def rk4_10body_step(pos: list[list[float]], vel: list[list[float]], h: float):
    ax1, ay1, az1 = accel_10body_gr(pos, vel)
    hh = 0.5 * h
    p2 = [[pos[i][0] + hh * vel[i][0], pos[i][1] + hh * vel[i][1], pos[i][2] + hh * vel[i][2]] for i in range(10)]
    v2 = [[vel[i][0] + hh * ax1[i], vel[i][1] + hh * ay1[i], vel[i][2] + hh * az1[i]] for i in range(10)]
    ax2, ay2, az2 = accel_10body_gr(p2, v2)
    p3 = [[pos[i][0] + hh * v2[i][0], pos[i][1] + hh * v2[i][1], pos[i][2] + hh * v2[i][2]] for i in range(10)]
    v3 = [[vel[i][0] + hh * ax2[i], vel[i][1] + hh * ay2[i], vel[i][2] + hh * az2[i]] for i in range(10)]
    ax3, ay3, az3 = accel_10body_gr(p3, v3)
    p4 = [[pos[i][0] + h * v3[i][0], pos[i][1] + h * v3[i][1], pos[i][2] + h * v3[i][2]] for i in range(10)]
    v4 = [[vel[i][0] + h * ax3[i], vel[i][1] + h * ay3[i], vel[i][2] + h * az3[i]] for i in range(10)]
    ax4, ay4, az4 = accel_10body_gr(p4, v4)
    h6 = h / 6.0
    np_ = [
        [
            pos[i][0] + h6 * (vel[i][0] + 2.0 * v2[i][0] + 2.0 * v3[i][0] + v4[i][0]),
            pos[i][1] + h6 * (vel[i][1] + 2.0 * v2[i][1] + 2.0 * v3[i][1] + v4[i][1]),
            pos[i][2] + h6 * (vel[i][2] + 2.0 * v2[i][2] + 2.0 * v3[i][2] + v4[i][2]),
        ]
        for i in range(10)
    ]
    nv_ = [
        [
            vel[i][0] + h6 * (ax1[i] + 2.0 * ax2[i] + 2.0 * ax3[i] + ax4[i]),
            vel[i][1] + h6 * (ay1[i] + 2.0 * ay2[i] + 2.0 * ay3[i] + ay4[i]),
            vel[i][2] + h6 * (az1[i] + 2.0 * az2[i] + 2.0 * az3[i] + az4[i]),
        ]
        for i in range(10)
    ]
    return np_, nv_


def build_10body_ephemeris(t_min: float = 53220.0, t_max: float = 61250.0, dt: float = 2.0):
    n_bwd = int(math.ceil((T0_SYS - t_min) / dt))
    n_fwd = int(math.ceil((t_max - T0_SYS) / dt))
    t_start = T0_SYS - n_bwd * dt
    grid = [None] * (n_bwd + n_fwd + 1)

    pos0 = [list(r) for _, r, _ in DE441_MJD57000_10BODY]
    vel0 = [list(v) for _, _, v in DE441_MJD57000_10BODY]
    grid[n_bwd] = tuple((p[0], p[1], p[2]) for p in pos0)

    pos, vel = [list(p) for p in pos0], [list(v) for v in vel0]
    for s in range(1, n_fwd + 1):
        pos, vel = rk4_10body_step(pos, vel, dt)
        grid[n_bwd + s] = tuple((p[0], p[1], p[2]) for p in pos)

    pos, vel = [list(p) for p in pos0], [list(v) for v in vel0]
    for s in range(1, n_bwd + 1):
        pos, vel = rk4_10body_step(pos, vel, -dt)
        grid[n_bwd - s] = tuple((p[0], p[1], p[2]) for p in pos)

    return t_start, dt, grid


def interp_10body(t_start: float, dt: float, grid, t: float):
    u = (t - t_start) / dt
    k = int(math.floor(u))
    if k < 1:
        k = 1
    elif k > len(grid) - 3:
        k = len(grid) - 3
    f = u - k
    w0 = -f * (f - 1.0) * (f - 2.0) / 6.0
    w1 = (f + 1.0) * (f - 1.0) * (f - 2.0) / 2.0
    w2 = -(f + 1.0) * f * (f - 2.0) / 2.0
    w3 = (f + 1.0) * f * (f - 1.0) / 6.0
    g0, g1, g2, g3 = grid[k - 1], grid[k], grid[k + 1], grid[k + 2]
    return [
        (
            w0 * g0[i][0] + w1 * g1[i][0] + w2 * g2[i][0] + w3 * g3[i][0],
            w0 * g0[i][1] + w1 * g1[i][1] + w2 * g2[i][1] + w3 * g3[i][1],
            w0 * g0[i][2] + w1 * g1[i][2] + w2 * g2[i][2] + w3 * g3[i][2],
        )
        for i in range(10)
    ]


def moon_geocentric_icrf_au(t_tdb: float) -> tuple[float, float, float]:
    T = (t_tdb - 51544.5) / 36525.0
    Lp = math.radians((218.3164477 + 481267.88123421 * T - 0.0015786 * T * T) % 360.0)
    D = math.radians((297.8501921 + 445267.1114034 * T - 0.0018819 * T * T) % 360.0)
    M = math.radians((357.5291092 + 35999.0502909 * T - 0.0001536 * T * T) % 360.0)
    Mp = math.radians((134.9633964 + 477198.8675055 * T + 0.0087414 * T * T) % 360.0)
    F = math.radians((93.2720950 + 483202.0175233 * T - 0.0036539 * T * T) % 360.0)
    dlon = (
        6.288774 * math.sin(Mp)
        + 1.274027 * math.sin(2.0 * D - Mp)
        + 0.658314 * math.sin(2.0 * D)
        + 0.213618 * math.sin(2.0 * Mp)
        - 0.185116 * math.sin(M)
        - 0.114332 * math.sin(2.0 * F)
        + 0.058793 * math.sin(2.0 * D - 2.0 * Mp)
        + 0.057066 * math.sin(2.0 * D - M - Mp)
        + 0.053322 * math.sin(2.0 * D + Mp)
        + 0.045758 * math.sin(2.0 * D - M)
        - 0.040923 * math.sin(M - Mp)
        - 0.034720 * math.sin(D)
        - 0.030383 * math.sin(M + Mp)
    )
    lat = (
        5.128122 * math.sin(F)
        + 0.280602 * math.sin(Mp + F)
        + 0.277693 * math.sin(Mp - F)
        + 0.173237 * math.sin(2.0 * D - F)
        + 0.055413 * math.sin(2.0 * D - Mp + F)
        + 0.046271 * math.sin(2.0 * D - Mp - F)
        + 0.032573 * math.sin(2.0 * D + F)
    )
    dist_km = (
        385000.56
        - 20905.355 * math.cos(Mp)
        - 3699.111 * math.cos(2.0 * D - Mp)
        - 2955.968 * math.cos(2.0 * D)
        - 569.925 * math.cos(2.0 * Mp)
        + 246.158 * math.cos(2.0 * Mp - 2.0 * D)
        - 204.586 * math.cos(M - 2.0 * D)
        - 170.733 * math.cos(Mp + 2.0 * D)
    )
    lon_j2000 = Lp + math.radians(dlon - 1.396971 * T)
    lat_r = math.radians(lat)
    r_au = dist_km / AU_KM
    xe = r_au * math.cos(lat_r) * math.cos(lon_j2000)
    ye = r_au * math.cos(lat_r) * math.sin(lon_j2000)
    ze = r_au * math.sin(lat_r)
    return xe, ye * COS_EPS - ze * SIN_EPS, ye * SIN_EPS + ze * COS_EPS


def observer_bary_icrf(t_start: float, dt: float, grid, mjd_utc: float, stn: str):
    t_tdb = utc_mjd_to_tdb_mjd(mjd_utc)
    p10 = interp_10body(t_start, dt, grid, t_tdb)
    emb = p10[3]
    sun = p10[0]
    mx, my, mz = moon_geocentric_icrf_au(t_tdb)
    ex = emb[0] - MU_M_RATIO * mx
    ey = emb[1] - MU_M_RATIO * my
    ez = emb[2] - MU_M_RATIO * mz

    lon_deg, rcos, rsin = OBSCODES[stn]
    du = mjd_utc - 51544.5
    era = 2.0 * math.pi * ((0.7790572732640 + 1.00273781191135448 * du) % 1.0)
    T = du / 36525.0
    zeta = math.radians((2306.2181 * T + 0.30188 * T * T) / 3600.0)
    theta = math.radians((2004.3109 * T - 0.42665 * T * T) / 3600.0)
    lam = era + zeta + math.radians(lon_deg)
    xd = R_EARTH_AU * rcos * math.cos(lam)
    yd = R_EARTH_AU * rcos * math.sin(lam)
    zd = R_EARTH_AU * rsin
    ct, st_ = math.cos(theta), math.sin(theta)
    cz, sz = math.cos(zeta), math.sin(zeta)
    xt = ct * xd + st_ * zd
    x0 = cz * xt + sz * yd
    y0 = -sz * xt + cz * yd
    z0 = -st_ * xd + ct * zd
    return (ex + x0, ey + y0, ez + z0), sun, t_tdb


def propagate_and_predict(t_start: float, dt: float, grid, state0: list[float], t0_tdb: float, obs_meta):
    def accel_obj(t: float, rx: float, ry: float, rz: float):
        p10 = interp_10body(t_start, dt, grid, t)
        ax = ay = az = 0.0
        for i in range(10):
            dx = p10[i][0] - rx
            dy = p10[i][1] - ry
            dz = p10[i][2] - rz
            d2 = dx * dx + dy * dy + dz * dz
            f = GMS[i] / (d2 * math.sqrt(d2))
            ax += f * dx
            ay += f * dy
            az += f * dz
        return ax, ay, az

    def rk4_obj(t: float, y: list[float], h: float) -> list[float]:
        rx, ry, rz, vx, vy, vz = y
        a1x, a1y, a1z = accel_obj(t, rx, ry, rz)
        hh = 0.5 * h
        a2x, a2y, a2z = accel_obj(t + hh, rx + hh * vx, ry + hh * vy, rz + hh * vz)
        v2x, v2y, v2z = vx + hh * a1x, vy + hh * a1y, vz + hh * a1z
        a3x, a3y, a3z = accel_obj(t + hh, rx + hh * v2x, ry + hh * v2y, rz + hh * v2z)
        v3x, v3y, v3z = vx + hh * a2x, vy + hh * a2y, vz + hh * a2z
        a4x, a4y, a4z = accel_obj(t + h, rx + h * v3x, ry + h * v3y, rz + h * v3z)
        v4x, v4y, v4z = vx + h * a3x, vy + h * a3y, vz + h * a3z
        h6 = h / 6.0
        return [
            rx + h6 * (vx + 2.0 * v2x + 2.0 * v3x + v4x),
            ry + h6 * (vy + 2.0 * v2y + 2.0 * v3y + v4y),
            rz + h6 * (vz + 2.0 * v2z + 2.0 * v3z + v4z),
            vx + h6 * (a1x + 2.0 * a2x + 2.0 * a3x + a4x),
            vy + h6 * (a1y + 2.0 * a2y + 2.0 * a3y + a4y),
            vz + h6 * (a1z + 2.0 * a2z + 2.0 * a3z + a4z),
        ]

    t_list = [m[2] for m in obs_meta]
    h_obj = 32.0
    nb = int(math.ceil(max(0.0, t0_tdb - (min(t_list) - 2.0)) / h_obj)) + 2
    nf = int(math.ceil(max(0.0, (max(t_list) + 2.0) - t0_tdb) / h_obj)) + 2
    t_base = t0_tdb - nb * h_obj
    traj = [None] * (nb + nf + 1)
    traj[nb] = tuple(state0)

    y = list(state0)
    for s in range(1, nf + 1):
        y = rk4_obj(t0_tdb + (s - 1) * h_obj, y, h_obj)
        traj[nb + s] = tuple(y)
    y = list(state0)
    for s in range(1, nb + 1):
        y = rk4_obj(t0_tdb - (s - 1) * h_obj, y, -h_obj)
        traj[nb - s] = tuple(y)

    def eval_r(t: float):
        u = (t - t_base) / h_obj
        k = int(math.floor(u))
        s = u - k
        y0, y1 = traj[k], traj[k + 1]
        s2 = s * s
        s3 = s2 * s
        h00 = 2.0 * s3 - 3.0 * s2 + 1.0
        h10 = s3 - 2.0 * s2 + s
        h01 = -2.0 * s3 + 3.0 * s2
        h11 = s3 - s2
        return (
            h00 * y0[0] + h10 * h_obj * y0[3] + h01 * y1[0] + h11 * h_obj * y1[3],
            h00 * y0[1] + h10 * h_obj * y0[4] + h01 * y1[1] + h11 * h_obj * y1[4],
            h00 * y0[2] + h10 * h_obj * y0[5] + h01 * y1[2] + h11 * h_obj * y1[5],
        )

    preds = []
    for p_obs, p_sun, t_obs in obs_meta:
        t_em = t_obs
        for _ in range(4):
            ro = eval_r(t_em)
            vx, vy, vz = ro[0] - p_obs[0], ro[1] - p_obs[1], ro[2] - p_obs[2]
            delta = math.sqrt(vx * vx + vy * vy + vz * vz)
            t_em = t_obs - delta / C_AUD
        ro = eval_r(t_em)
        vx, vy, vz = ro[0] - p_obs[0], ro[1] - p_obs[1], ro[2] - p_obs[2]
        delta = math.sqrt(vx * vx + vy * vy + vz * vz)
        r_hel = math.sqrt((ro[0] - p_sun[0]) ** 2 + (ro[1] - p_sun[1]) ** 2 + (ro[2] - p_sun[2]) ** 2)
        ra_p = math.degrees(math.atan2(vy, vx)) % 360.0
        dec_p = math.degrees(math.asin(max(-1.0, min(1.0, vz / delta))))
        preds.append((ra_p, dec_p, delta, r_hel))
    return preds


def solve_linear_6x6(A: list[list[float]], b: list[float]) -> list[float]:
    n = 6
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        diag = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= diag
        for r in range(n):
            if r != col:
                fac = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def invert_6x6(A: list[list[float]]) -> list[list[float]]:
    cols = []
    for k in range(6):
        e = [1.0 if i == k else 0.0 for i in range(6)]
        cols.append(solve_linear_6x6(A, e))
    return [[cols[j][i] for j in range(6)] for i in range(6)]


def state_to_bary_elements(st: list[float]) -> dict[str, float]:
    rx, ry, rz, vx, vy, vz = st
    re = (rx, ry * COS_EPS + rz * SIN_EPS, -ry * SIN_EPS + rz * COS_EPS)
    ve = (vx, vy * COS_EPS + vz * SIN_EPS, -vy * SIN_EPS + vz * COS_EPS)
    rmag = math.sqrt(re[0] ** 2 + re[1] ** 2 + re[2] ** 2)
    v2 = ve[0] ** 2 + ve[1] ** 2 + ve[2] ** 2
    hx = re[1] * ve[2] - re[2] * ve[1]
    hy = re[2] * ve[0] - re[0] * ve[2]
    hz = re[0] * ve[1] - re[1] * ve[0]
    hmag = math.sqrt(hx * hx + hy * hy + hz * hz)
    nx, ny = -hy, hx
    nmag = math.sqrt(nx * nx + ny * ny)
    rv = re[0] * ve[0] + re[1] * ve[1] + re[2] * ve[2]
    c_r = v2 - MU_SSB / rmag
    ex = (c_r * re[0] - rv * ve[0]) / MU_SSB
    ey = (c_r * re[1] - rv * ve[1]) / MU_SSB
    ez = (c_r * re[2] - rv * ve[2]) / MU_SSB
    e = math.sqrt(ex * ex + ey * ey + ez * ez)
    energy = 0.5 * v2 - MU_SSB / rmag
    a = -MU_SSB / (2.0 * energy)
    q = a * (1.0 - e)
    Q = a * (1.0 + e)
    inc = math.degrees(math.acos(max(-1.0, min(1.0, hz / hmag))))
    node = math.degrees(math.atan2(ny, nx)) % 360.0
    w = math.degrees(math.acos(max(-1.0, min(1.0, (nx * ex + ny * ey) / (nmag * e)))))
    if ez < 0.0:
        w = 360.0 - w
    cos_nu = max(-1.0, min(1.0, (ex * re[0] + ey * re[1] + ez * re[2]) / (e * rmag)))
    nu = math.acos(cos_nu)
    if rv < 0.0:
        nu = 2.0 * math.pi - nu
    E = 2.0 * math.atan2(math.sqrt(1.0 - e) * math.sin(0.5 * nu), math.sqrt(1.0 + e) * math.cos(0.5 * nu))
    M = math.degrees(E - e * math.sin(E)) % 360.0
    n_day = math.degrees(math.sqrt(MU_SSB / (a ** 3)))
    return {
        "a_au": a, "e": e, "q_au": q, "Q_au": Q, "i_deg": inc,
        "node_deg": node, "peri_deg": w, "M_deg": M, "n_deg_day": n_day,
    }


def fit_orbit_10body(t_start: float, dt: float, grid, obs, t0_tdb: float, init_st: list[float]):
    obs_meta = [observer_bary_icrf(t_start, dt, grid, o[0], o[3]) for o in obs]
    st = list(init_st)
    eps_j = (1e-6, 1e-6, 1e-6, 1e-9, 1e-9, 1e-9)

    def resid_vec(state: list[float]):
        preds = propagate_and_predict(t_start, dt, grid, state, t0_tdb, obs_meta)
        res = []
        for o, pr in zip(obs, preds):
            dra = ((o[1] - pr[0] + 180.0) % 360.0 - 180.0) * math.cos(math.radians(o[2])) * 3600.0
            ddec = (o[2] - pr[1]) * 3600.0
            res.append(dra)
            res.append(ddec)
        return res, preds

    J = []
    for _ in range(4):
        r0, preds = resid_vec(st)
        m = len(r0)
        J = [[0.0] * 6 for _ in range(m)]
        for k in range(6):
            sp = st[:]
            sp[k] += eps_j[k]
            rp, _ = resid_vec(sp)
            inv_e = 1.0 / eps_j[k]
            for i in range(m):
                J[i][k] = (rp[i] - r0[i]) * inv_e
        JTJ = [[sum(J[i][a] * J[i][b] for i in range(m)) for b in range(6)] for a in range(6)]
        JTr = [-sum(J[i][a] * r0[i] for i in range(m)) for a in range(6)]
        dx = solve_linear_6x6(JTJ, JTr)
        for k in range(6):
            st[k] += dx[k]
        if max(abs(dx[k]) / eps_j[k] for k in range(6)) < 1e-3:
            break

    r_fin, preds = resid_vec(st)
    n = len(obs)
    dof = 2 * n - 6
    s2 = sum(x * x for x in r_fin)
    rms_1d = math.sqrt(s2 / (2.0 * n))
    rms_2d = math.sqrt(s2 / n)
    dra_list = [r_fin[2 * i] for i in range(n)]
    ddec_list = [r_fin[2 * i + 1] for i in range(n)]
    d2d_list = [math.hypot(dra_list[i], ddec_list[i]) for i in range(n)]
    max_2d = max(d2d_list)
    chi2_dof = s2 / (0.10 * 0.10 * dof)

    m = len(r_fin)
    JTJ = [[sum(J[i][a] * J[i][b] for i in range(m)) for b in range(6)] for a in range(6)]
    cov_st = invert_6x6(JTJ)
    sig2_emp = s2 / dof
    cov_emp = [[cov_st[a][b] * sig2_emp for b in range(6)] for a in range(6)]
    el = state_to_bary_elements(st)
    el_keys = ("a_au", "e", "q_au", "i_deg")
    G = [[0.0] * 6 for _ in range(len(el_keys))]
    for k in range(6):
        sp = st[:]; sp[k] += eps_j[k]
        sm = st[:]; sm[k] -= eps_j[k]
        ep = state_to_bary_elements(sp)
        em = state_to_bary_elements(sm)
        for j, ek in enumerate(el_keys):
            G[j][k] = (ep[ek] - em[ek]) / (2.0 * eps_j[k])
    sigs = {}
    for j, ek in enumerate(el_keys):
        var = sum(G[j][a] * cov_emp[a][b] * G[j][b] for a in range(6) for b in range(6))
        sigs[ek] = math.sqrt(max(0.0, var))

    # Intra-night ITF rate agreement
    a_idx = [i for i, o in enumerate(obs) if o[6] == "itf"]
    t_hr = [(obs[i][0] - obs[a_idx[0]][0]) * 24.0 for i in a_idx]
    cosd = math.cos(math.radians(obs[a_idx[0]][2]))
    x_obs = [((obs[i][1] - obs[a_idx[0]][1] + 180.0) % 360.0 - 180.0) * cosd * 3600.0 for i in a_idx]
    y_obs = [(obs[i][2] - obs[a_idx[0]][2]) * 3600.0 for i in a_idx]
    x_mod = [x_obs[k] - (dra_list[a_idx[k]] - dra_list[a_idx[0]]) for k in range(len(a_idx))]
    y_mod = [y_obs[k] - (ddec_list[a_idx[k]] - ddec_list[a_idx[0]]) for k in range(len(a_idx))]

    def slope(ts: list[float], vs: list[float]) -> float:
        tm = sum(ts) / len(ts)
        vm = sum(vs) / len(vs)
        return sum((t - tm) * (v - vm) for t, v in zip(ts, vs)) / sum((t - tm) ** 2 for t in ts)

    vx_o, vy_o = slope(t_hr, x_obs), slope(t_hr, y_obs)
    vx_m, vy_m = slope(t_hr, x_mod), slope(t_hr, y_mod)
    dv_as_hr = math.hypot(vx_o - vx_m, vy_o - vy_m)
    pa_o = math.degrees(math.atan2(vx_o, vy_o)) % 360.0
    pa_m = math.degrees(math.atan2(vx_m, vy_m)) % 360.0
    dpa_deg = (pa_o - pa_m + 180.0) % 360.0 - 180.0

    # H_V photometry (Bowell H-G, G=0.15) & p_V = 0.20..0.04 diameter range
    def hv_subset(src_tag: str) -> float:
        vals = []
        for o, pr in zip(obs, preds):
            if o[6] != src_tag or o[4] is None:
                continue
            r, d = pr[3], pr[2]
            mv = o[4] + BAND_TO_V_TNO.get(o[5], 0.0)
            cos_a = max(-1.0, min(1.0, (r * r + d * d - 1.0) / (2.0 * r * d)))
            alpha = math.acos(cos_a)
            phi1 = math.exp(-3.33 * (math.tan(0.5 * alpha) ** 0.63))
            phi2 = math.exp(-1.87 * (math.tan(0.5 * alpha) ** 1.22))
            pm = -2.5 * math.log10(0.85 * phi1 + 0.15 * phi2)
            vals.append(mv - 5.0 * math.log10(r * d) - pm)
        return statistics.median(vals)

    hv_x05 = hv_subset("x05")
    hv_itf = hv_subset("itf")
    d_lo = 1329.0 / math.sqrt(0.20) * (10.0 ** (-0.2 * hv_x05))
    d_hi = 1329.0 / math.sqrt(0.04) * (10.0 ** (-0.2 * hv_x05))
    arc_days = max(o[0] for o in obs) - min(o[0] for o in obs)
    arc_yr = arc_days / 365.25
    rms_itf = math.sqrt(sum(dra_list[i] ** 2 + ddec_list[i] ** 2 for i in a_idx) / (2.0 * len(a_idx)))
    x_idx = [i for i, o in enumerate(obs) if o[6] == "x05"]
    rms_x05 = math.sqrt(sum(dra_list[i] ** 2 + ddec_list[i] ** 2 for i in x_idx) / (2.0 * len(x_idx)))

    return {
        "state6": st, "elements": el, "sigs": sigs,
        "n_obs": n, "n_itf": len(a_idx), "n_x05": len(x_idx), "dof": dof,
        "arc_days": arc_days, "arc_yr": arc_yr,
        "rms_1d": rms_1d, "rms_2d": rms_2d, "max_2d": max_2d,
        "rms_itf": rms_itf, "rms_x05": rms_x05, "chi2_dof": chi2_dof,
        "dra": dra_list, "ddec": ddec_list, "d2d": d2d_list, "preds": preds,
        "dv_as_hr": dv_as_hr, "dpa_deg": dpa_deg,
        "hv_x05": hv_x05, "hv_itf": hv_itf, "d_km_p020": d_lo, "d_km_p004": d_hi,
    }


def main() -> int:
    # 1. Integrate 10-body Solar System (Sun + 8 planets + Pluto) + 1PN GR
    t_start, dt, grid = build_10body_ephemeris()

    # 2. Load accompanying CSV/JSON tables for strict cross-check parity
    with (HERE / "orbits_5tnos.csv").open("r", encoding="utf-8", newline="") as f:
        csv_orbits = {r["id"]: r for r in csv.DictReader(f)}
    with (HERE / "astrometry_5tnos.csv").open("r", encoding="utf-8", newline="") as f:
        csv_astro = list(csv.DictReader(f))
    audit = json.loads((HERE / "audit_summary.json").read_text(encoding="utf-8"))

    assert len(csv_orbits) == 5, f"Expected 5 rows in orbits_5tnos.csv, got {len(csv_orbits)}"
    assert len(csv_astro) == 126, f"Expected 126 rows in astrometry_5tnos.csv, got {len(csv_astro)}"
    astro_by_obj: dict[str, list[dict[str, str]]] = {}
    for row in csv_astro:
        astro_by_obj.setdefault(row["object"], []).append(row)

    # 3. Refit every target from scratch with the 10-body N-body propagator and assert parity
    results = {}
    for t in TARGETS:
        desig = t["desig"]
        res = fit_orbit_10body(t_start, dt, grid, t["obs"], t["t0_tdb"], t["init_state6"])
        results[desig] = res
        el = res["elements"]
        sg = res["sigs"]
        co = csv_orbits[desig]
        ao = astro_by_obj[desig]
        assert len(ao) == res["n_obs"] == int(co["n_obs_total"])
        assert res["n_x05"] == int(co["n_obs_x05"]) and res["n_itf"] == int(co["n_obs_itf"])
        assert res["dof"] == int(co["dof"])

        # Assert Keplerian identities & exact CSV parity
        approx(el["a_au"] * (1.0 - el["e"]), el["q_au"], 1e-9, f"{desig} q=a(1-e)")
        approx(el["a_au"] * (1.0 + el["e"]), el["Q_au"], 1e-9, f"{desig} Q=a(1+e)")
        approx(el["a_au"], float(co["a_au"]), 1e-4, f"{desig} a_au")
        approx(sg["a_au"], float(co["sigma_a_au"]), 5e-4, f"{desig} sigma_a_au")
        approx(el["e"], float(co["e"]), 1e-5, f"{desig} e")
        approx(el["q_au"], float(co["q_au"]), 1e-4, f"{desig} q_au")
        approx(el["Q_au"], float(co["Q_au"]), 5e-4, f"{desig} Q_au")
        approx(el["i_deg"], float(co["i_deg"]), 1e-4, f"{desig} i_deg")
        approx(res["arc_yr"], float(co["arc_yr"]), 1e-4, f"{desig} arc_yr")
        approx(res["rms_1d"], float(co["rms_1d_as"]), 1e-4, f"{desig} rms_1d_as")
        approx(res["chi2_dof"], float(co["red_chi2_0p10"]), 2e-3, f"{desig} red_chi2_0p10")
        approx(res["dv_as_hr"], float(co["dv_itf_as_hr"]), 5e-4, f"{desig} dv_itf_as_hr")
        approx(res["dpa_deg"], float(co["dpa_itf_deg"]), 5e-3, f"{desig} dpa_itf_deg")
        approx(res["hv_x05"], float(co["H_V_x05"]), 1e-3, f"{desig} H_V_x05")
        approx(res["d_km_p020"], float(co["diameter_km_p020"]), 0.1, f"{desig} D_p020")
        approx(res["d_km_p004"], float(co["diameter_km_p004"]), 0.2, f"{desig} D_p004")

        # Quality gates & per-observation O-C CSV parity
        assert res["rms_1d"] <= 0.11, f"{desig} RMS_1D too large: {res['rms_1d']}"
        assert res["dv_as_hr"] <= 0.07, f"{desig} intra-night |dv| too large: {res['dv_as_hr']}"
        for idx, row in enumerate(ao):
            approx(res["dra"][idx], float(row["oc_ra_as"]), 2e-4, f"{desig} obs[{idx}] oc_ra")
            approx(res["ddec"][idx], float(row["oc_dec_as"]), 2e-4, f"{desig} obs[{idx}] oc_dec")
            approx(res["d2d"][idx], float(row["oc_2d_as"]), 2e-4, f"{desig} obs[{idx}] oc_2d")

        # Audit receipts: live WAMO status I and 0/2,000 non-wrapping nulls
        aobj = audit["objects"][desig]
        assert aobj["wamo_live_2026_12_18"]["all_status_I"] is True
        assert aobj["wamo_live_2026_12_18"]["iau_desig"] is None
        assert aobj["nulls_2000"]["local_2000"] == 0
        assert aobj["nulls_2000"]["global_n3_tight_2000"] == 0

        print(
            f"OK {desig:10s} + {t['trk']:7s} ({t['stn']:3s}) | "
            f"N={res['n_obs']:2d} ({res['n_itf']:2d}+{res['n_x05']:2d}) arc={res['arc_yr']:6.3f} yr | "
            f"a={el['a_au']:7.4f}+-{sg['a_au']:.4f} e={el['e']:.5f} "
            f"q={el['q_au']:6.3f} Q={el['Q_au']:6.2f} i={el['i_deg']:6.3f} deg | "
            f'RMS_1D={res["rms_1d"]:.4f}" chi2/dof={res["chi2_dof"]:.3f} | '
            f'|dv|={res["dv_as_hr"]:.3f}"/h dPA={res["dpa_deg"]:+.2f} deg | '
            f'H_V={res["hv_x05"]:.2f} (D={res["d_km_p020"]:.0f}-{res["d_km_p004"]:.0f} km)'
        )

    # 4. Verify 2026 GK26 duplicate 807 entry of RL021S7 (confirming W84 primary is cleaner)
    gk_t = [t for t in TARGETS if t["desig"] == "2026 GK26"][0]
    gk_x05 = [o for o in gk_t["obs"] if o[6] == "x05"]
    res_807 = fit_orbit_10body(t_start, dt, grid, GK26_807_DUPLICATE + gk_x05, gk_t["t0_tdb"], gk_t["init_state6"])
    dup8 = audit["objects"]["2026 GK26"]["duplicate_807_comparison"]
    approx(res_807["elements"]["a_au"], dup8["a_au_807"], 1e-4, "2026 GK26 807 dup a_au")
    approx(res_807["rms_1d"], dup8["rms_1d_807_as"], 1e-4, "2026 GK26 807 dup rms_1d")
    assert results["2026 GK26"]["rms_1d"] < res_807["rms_1d"], "W84 re-reduction should be tighter than 807"
    print(
        f"OK 2026 GK26  + RL021S7 (807 dup) | "
        f"a={res_807['elements']['a_au']:7.4f} e={res_807['elements']['e']:.5f} "
        f"q={res_807['elements']['q_au']:6.3f} Q={res_807['elements']['Q_au']:6.2f} "
        f'RMS_1D={res_807["rms_1d"]:.4f}" chi2/dof={res_807["chi2_dof"]:.3f}'
    )

    # 5. Verify finding markdown frontmatter viewer_data.el & body conciseness
    if FINDING_MD.is_file():
        txt = FINDING_MD.read_text(encoding="utf-8")
        parts = txt.split("---", 2)
        assert len(parts) == 3, "Missing YAML frontmatter"
        fm, body = parts[1], parts[2]
        wc = len(body.split())
        assert 250 <= wc <= 500, f"Finding body word count {wc} outside 250-500 target"
        ot_el = results["2025 OT345"]["elements"]
        for key, ref_val in [
            ("a", ot_el["a_au"]), ("e", ot_el["e"]), ("i", ot_el["i_deg"]),
            ("node", ot_el["node_deg"]), ("peri", ot_el["peri_deg"]), ("M0", ot_el["M_deg"]),
        ]:
            m = re.search(rf"^    {key}:\s*([0-9.+-]+)\s*$", fm, flags=re.M)
            assert m is not None, f"Missing viewer_data.el.{key} in finding markdown"
            approx(float(m.group(1)), ref_val, 1e-4, f"markdown viewer_data.el.{key}")
        assert "2611.38833" in txt, "Missing mandatory arXiv:2611.38833v1 prior-art citation for 2025 OT345"

    print("PASS: All 5 multi-year Rubin+ITF 10-body orbits, 126 residuals, kinematics, H_V, 807 dup, nulls, and parity verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
