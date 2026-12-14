"""Standalone streamer for frozen Roman Extra60 (Program 1006) L2 cutouts.

Generated from base.py by prepare.py. Streams ONLY the literal frozen frame.csv
L2 exposures (groups A, B) strictly from https://stpubdata.s3.amazonaws.com/
in RAM without redirects or raw ASDF disk writes, extracts 21x21 pixel cutouts
at exact input sky coordinates via WCS invert, checks exposure midpoint UTC MJD,
and writes one compressed .npz per frame plus outputdir/log.csv.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import http.client
import io
import math
import os
import re
import ssl
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

S3_HOST = "stpubdata.s3.amazonaws.com"
S3_BASE = f"https://{S3_HOST}/"
ALLOWED_FILTERS: tuple[str, ...] = (
    "f062",
    "f087",
    "f106",
    "f129",
    "f146",
    "f158",
    "f184",
    "f213",
)
EPOCH_SPECS: dict[str, dict[str, Any]] = {
    "A": {
        "star": 12491,
        "program": "1006",
        "visit_prefix": "01006",
        "detectors": ("wfi02", "wfi06", "wfi12", "wfi14", "wfi15"),
        "filters": ALLOWED_FILTERS,
        "expected_count": 144,
    },
    "B": {
        "star": 11637,
        "program": "1006",
        "visit_prefix": "01006",
        "detectors": ("wfi02", "wfi05", "wfi06", "wfi08", "wfi09", "wfi10"),
        "filters": ALLOWED_FILTERS,
        "expected_count": 144,
    },
}
EPOCH_DETECTOR: dict[str, tuple[str, ...]] = {
    ep: spec["detectors"] for ep, spec in EPOCH_SPECS.items()
}
KEY_PATTERNS: dict[str, re.Pattern[str]] = {
    ep: re.compile(
        rf"\Aroman/public/{spec['program']}/L2/"
        rf"r{spec['visit_prefix']}[0-9]{{14}}_[0-9]{{4}}_"
        rf"(?:{'|'.join(spec['detectors'])})_"
        rf"(?:{'|'.join(spec['filters'])})_cal\.asdf\Z",
        re.ASCII,
    )
    for ep, spec in EPOCH_SPECS.items()
}
TIME_MATCH_TOL_DAYS = 1e-10

FROZEN_FRAMES: tuple[tuple[str, int, str, float], ...] = (
    ('A', 0, 'roman/public/1006/L2/r0100601001001001005_0001_wfi15_f213_cal.asdf', -8.171632245372166),
    ('A', 1, 'roman/public/1006/L2/r0100601001001001010_0001_wfi15_f213_cal.asdf', -8.164800850689062),
    ('A', 2, 'roman/public/1006/L2/r0100601001001001019_0001_wfi15_f213_cal.asdf', -8.152706701388524),
    ('A', 3, 'roman/public/1006/L2/r0100601001001001024_0001_wfi15_f213_cal.asdf', -8.146019855324994),
    ('A', 4, 'roman/public/1006/L2/r0100601001001001033_0001_wfi15_f213_cal.asdf', -8.133923003471864),
    ('A', 5, 'roman/public/1006/L2/r0100601001001001040_0001_wfi15_f213_cal.asdf', -8.124604780095979),
    ('A', 6, 'roman/public/1006/L2/r0100601001001001041_0001_wfi15_f213_cal.asdf', -8.123252951387258),
    ('A', 7, 'roman/public/1006/L2/r0100601001001001042_0001_wfi15_f213_cal.asdf', -8.1219011284702),
    ('A', 8, 'roman/public/1006/L2/r0100601001001001043_0001_wfi12_f213_cal.asdf', -8.12051317129226),
    ('A', 9, 'roman/public/1006/L2/r0100601001001001044_0001_wfi12_f213_cal.asdf', -8.119161342590814),
    ('A', 10, 'roman/public/1006/L2/r0100601001001001045_0001_wfi12_f213_cal.asdf', -8.1178456597263),
    ('A', 11, 'roman/public/1006/L2/r0100601001001001046_0001_wfi12_f213_cal.asdf', -8.116493831017578),
    ('A', 12, 'roman/public/1006/L2/r0100601001001001047_0001_wfi12_f213_cal.asdf', -8.11503359953349),
    ('A', 13, 'roman/public/1006/L2/r0100601001001001048_0001_wfi12_f213_cal.asdf', -8.11364563657844),
    ('A', 14, 'roman/public/1006/L2/r0100601001001002005_0001_wfi15_f062_cal.asdf', -8.10553468750004),
    ('A', 15, 'roman/public/1006/L2/r0100601001001002010_0001_wfi15_f062_cal.asdf', -8.098811701391242),
    ('A', 16, 'roman/public/1006/L2/r0100601001001002019_0001_wfi15_f062_cal.asdf', -8.086645283561666),
    ('A', 17, 'roman/public/1006/L2/r0100601001001002024_0001_wfi15_f062_cal.asdf', -8.079886163191986),
    ('A', 18, 'roman/public/1006/L2/r0100601001001002033_0001_wfi15_f062_cal.asdf', -8.067750468748272),
    ('A', 19, 'roman/public/1006/L2/r0100601001001002040_0001_wfi15_f062_cal.asdf', -8.058321122683992),
    ('A', 20, 'roman/public/1006/L2/r0100601001001002041_0001_wfi15_f062_cal.asdf', -8.056969299766934),
    ('A', 21, 'roman/public/1006/L2/r0100601001001002042_0001_wfi15_f062_cal.asdf', -8.055653611110756),
    ('A', 22, 'roman/public/1006/L2/r0100601001001002043_0001_wfi12_f062_cal.asdf', -8.054301788193698),
    ('A', 23, 'roman/public/1006/L2/r0100601001001002044_0001_wfi12_f062_cal.asdf', -8.052949965276639),
    ('A', 24, 'roman/public/1006/L2/r0100601001001002045_0001_wfi12_f062_cal.asdf', -8.051634276620462),
    ('A', 25, 'roman/public/1006/L2/r0100601001001002046_0001_wfi12_f062_cal.asdf', -8.050318587964284),
    ('A', 26, 'roman/public/1006/L2/r0100601001001002047_0001_wfi12_f062_cal.asdf', -8.049002905092493),
    ('A', 27, 'roman/public/1006/L2/r0100601001001002048_0001_wfi12_f062_cal.asdf', -8.047651076383772),
    ('A', 28, 'roman/public/1006/L2/r0100601001001003005_0001_wfi15_f106_cal.asdf', -8.039323310185864),
    ('A', 29, 'roman/public/1006/L2/r0100601001001003010_0001_wfi15_f106_cal.asdf', -8.032564189816185),
    ('A', 30, 'roman/public/1006/L2/r0100601001001003019_0001_wfi15_f106_cal.asdf', -8.02043390624749),
    ('A', 31, 'roman/public/1006/L2/r0100601001001003024_0001_wfi15_f106_cal.asdf', -8.013602511571662),
    ('A', 32, 'roman/public/1006/L2/r0100601001001003033_0001_wfi15_f106_cal.asdf', -8.001397245374392),
    ('A', 33, 'roman/public/1006/L2/r0100601001001003040_0001_wfi15_f106_cal.asdf', -7.991967905094498),
    ('A', 34, 'roman/public/1006/L2/r0100601001001003041_0001_wfi15_f106_cal.asdf', -7.990579947916558),
    ('A', 35, 'roman/public/1006/L2/r0100601001001003042_0001_wfi15_f106_cal.asdf', -7.989228124999499),
    ('A', 36, 'roman/public/1006/L2/r0100601001001003043_0001_wfi12_f106_cal.asdf', -7.987840162037173),
    ('A', 37, 'roman/public/1006/L2/r0100601001001003044_0001_wfi12_f106_cal.asdf', -7.986524473380996),
    ('A', 38, 'roman/public/1006/L2/r0100601001001003045_0001_wfi12_f106_cal.asdf', -7.9852087847248185),
    ('A', 39, 'roman/public/1006/L2/r0100601001001003046_0001_wfi12_f106_cal.asdf', -7.983893096068641),
    ('A', 40, 'roman/public/1006/L2/r0100601001001003047_0001_wfi12_f106_cal.asdf', -7.982577407405188),
    ('A', 41, 'roman/public/1006/L2/r0100601001001003048_0001_wfi12_f106_cal.asdf', -7.981189450234524),
    ('A', 42, 'roman/public/1006/L2/r0100601001001004005_0001_wfi15_f129_cal.asdf', -7.973114641201391),
    ('A', 43, 'roman/public/1006/L2/r0100601001001004010_0001_wfi15_f129_cal.asdf', -7.966391655092593),
    ('A', 44, 'roman/public/1006/L2/r0100601001001004019_0001_wfi15_f129_cal.asdf', -7.954297511576442),
    ('A', 45, 'roman/public/1006/L2/r0100601001001004024_0001_wfi15_f129_cal.asdf', -7.9475383854151005),
    ('A', 46, 'roman/public/1006/L2/r0100601001001004033_0001_wfi15_f129_cal.asdf', -7.935516516205098),
    ('A', 47, 'roman/public/1006/L2/r0100601001001004040_0001_wfi15_f129_cal.asdf', -7.926126018515788),
    ('A', 48, 'roman/public/1006/L2/r0100601001001004041_0001_wfi15_f129_cal.asdf', -7.924774189814343),
    ('A', 49, 'roman/public/1006/L2/r0100601001001004042_0001_wfi15_f129_cal.asdf', -7.923458506942552),
    ('A', 50, 'roman/public/1006/L2/r0100601001001004043_0001_wfi12_f129_cal.asdf', -7.922070543980226),
    ('A', 51, 'roman/public/1006/L2/r0100601001001004044_0001_wfi12_f129_cal.asdf', -7.920718715278781),
    ('A', 52, 'roman/public/1006/L2/r0100601001001004045_0001_wfi12_f129_cal.asdf', -7.91940303240699),
    ('A', 53, 'roman/public/1006/L2/r0100601001001004046_0001_wfi12_f129_cal.asdf', -7.918087343750813),
    ('A', 54, 'roman/public/1006/L2/r0100601001001004047_0001_wfi12_f129_cal.asdf', -7.9166993807884865),
    ('A', 55, 'roman/public/1006/L2/r0100601001001004048_0001_wfi12_f129_cal.asdf', -7.915311423610547),
    ('A', 56, 'roman/public/1006/L2/r0100601001001005005_0001_wfi15_f158_cal.asdf', -7.907055925927125),
    ('A', 57, 'roman/public/1006/L2/r0100601001001005010_0001_wfi15_f158_cal.asdf', -7.900224531251297),
    ('A', 58, 'roman/public/1006/L2/r0100601001001005019_0001_wfi15_f158_cal.asdf', -7.8882387962949),
    ('A', 59, 'roman/public/1006/L2/r0100601001001005024_0001_wfi15_f158_cal.asdf', -7.881515810186102),
    ('A', 60, 'roman/public/1006/L2/r0100601001001005033_0001_wfi15_f158_cal.asdf', -7.869421666662674),
    ('A', 61, 'roman/public/1006/L2/r0100601001001005040_0001_wfi15_f158_cal.asdf', -7.859922754629224),
    ('A', 62, 'roman/public/1006/L2/r0100601001001005041_0001_wfi15_f158_cal.asdf', -7.8585709317121655),
    ('A', 63, 'roman/public/1006/L2/r0100601001001005042_0001_wfi15_f158_cal.asdf', -7.857255243055988),
    ('A', 64, 'roman/public/1006/L2/r0100601001001005043_0001_wfi12_f158_cal.asdf', -7.8559034201389295),
    ('A', 65, 'roman/public/1006/L2/r0100601001001005044_0001_wfi12_f158_cal.asdf', -7.854551597221871),
    ('A', 66, 'roman/public/1006/L2/r0100601001001005045_0001_wfi12_f158_cal.asdf', -7.8532359085656935),
    ('A', 67, 'roman/public/1006/L2/r0100601001001005046_0001_wfi12_f158_cal.asdf', -7.851920219909516),
    ('A', 68, 'roman/public/1006/L2/r0100601001001005047_0001_wfi12_f158_cal.asdf', -7.850568396992458),
    ('A', 69, 'roman/public/1006/L2/r0100601001001005048_0001_wfi12_f158_cal.asdf', -7.849180434030131),
    ('A', 70, 'roman/public/1006/L2/r0100601001001006005_0001_wfi15_f184_cal.asdf', -7.84114175925788),
    ('A', 71, 'roman/public/1006/L2/r0100601001001006010_0001_wfi15_f184_cal.asdf', -7.834310370366438),
    ('A', 72, 'roman/public/1006/L2/r0100601001001006019_0001_wfi15_f184_cal.asdf', -7.822180081013357),
    ('A', 73, 'roman/public/1006/L2/r0100601001001006024_0001_wfi15_f184_cal.asdf', -7.815384826390073),
    ('A', 74, 'roman/public/1006/L2/r0100601001001006033_0001_wfi15_f184_cal.asdf', -7.803251834491675),
    ('A', 75, 'roman/public/1006/L2/r0100601001001006040_0001_wfi15_f184_cal.asdf', -7.793822494211781),
    ('A', 76, 'roman/public/1006/L2/r0100601001001006041_0001_wfi15_f184_cal.asdf', -7.792434537041117),
    ('A', 77, 'roman/public/1006/L2/r0100601001001006042_0001_wfi15_f184_cal.asdf', -7.791118848377664),
    ('A', 78, 'roman/public/1006/L2/r0100601001001006043_0001_wfi12_f184_cal.asdf', -7.789730885415338),
    ('A', 79, 'roman/public/1006/L2/r0100601001001006044_0001_wfi12_f184_cal.asdf', -7.788379062498279),
    ('A', 80, 'roman/public/1006/L2/r0100601001001006045_0001_wfi12_f184_cal.asdf', -7.787063373842102),
    ('A', 81, 'roman/public/1006/L2/r0100601001001006046_0001_wfi12_f184_cal.asdf', -7.785747685185925),
    ('A', 82, 'roman/public/1006/L2/r0100601001001006047_0001_wfi12_f184_cal.asdf', -7.7843597222235985),
    ('A', 83, 'roman/public/1006/L2/r0100601001001006048_0001_wfi12_f184_cal.asdf', -7.782971765045659),
    ('A', 84, 'roman/public/1006/L2/r0100601001001007005_0001_wfi15_f146_cal.asdf', -7.775081834493903),
    ('A', 85, 'roman/public/1006/L2/r0100601001001007010_0001_wfi15_f146_cal.asdf', -7.768761012732284),
    ('A', 86, 'roman/public/1006/L2/r0100601001001007019_0001_wfi15_f146_cal.asdf', -7.757253443283844),
    ('A', 87, 'roman/public/1006/L2/r0100601001001007024_0001_wfi15_f146_cal.asdf', -7.7508242129624705),
    ('A', 88, 'roman/public/1006/L2/r0100601001001007033_0001_wfi15_f146_cal.asdf', -7.739425052088336),
    ('A', 89, 'roman/public/1006/L2/r0100601001001007040_0001_wfi15_f146_cal.asdf', -7.730438587961544),
    ('A', 90, 'roman/public/1006/L2/r0100601001001007041_0001_wfi15_f146_cal.asdf', -7.7291961053269915),
    ('A', 91, 'roman/public/1006/L2/r0100601001001007042_0001_wfi15_f146_cal.asdf', -7.727953622685163),
    ('A', 92, 'roman/public/1006/L2/r0100601001001007043_0001_wfi12_f146_cal.asdf', -7.72667500578973),
    ('A', 93, 'roman/public/1006/L2/r0100601001001007044_0001_wfi12_f146_cal.asdf', -7.7254325231479015),
    ('A', 94, 'roman/public/1006/L2/r0100601001001007045_0001_wfi12_f146_cal.asdf', -7.724190040506073),
    ('A', 95, 'roman/public/1006/L2/r0100601001001007046_0001_wfi12_f146_cal.asdf', -7.722947557871521),
    ('A', 96, 'roman/public/1006/L2/r0100601001001007047_0001_wfi12_f146_cal.asdf', -7.721632800923544),
    ('A', 97, 'roman/public/1006/L2/r0100601001001007048_0001_wfi12_f146_cal.asdf', -7.7203541840281105),
    ('A', 98, 'roman/public/1006/L2/r0100601001001008005_0001_wfi15_f087_cal.asdf', -7.712280769672361),
    ('A', 99, 'roman/public/1006/L2/r0100601001001008010_0001_wfi15_f087_cal.asdf', -7.705521649302682),
    ('A', 100, 'roman/public/1006/L2/r0100601001001008019_0001_wfi15_f087_cal.asdf', -7.693210682868084),
    ('A', 101, 'roman/public/1006/L2/r0100601001001008024_0001_wfi15_f087_cal.asdf', -7.686415422453138),
    ('A', 102, 'roman/public/1006/L2/r0100601001001008033_0001_wfi15_f087_cal.asdf', -7.674282436346402),
    ('A', 103, 'roman/public/1006/L2/r0100601001001008040_0001_wfi15_f087_cal.asdf', -7.664816956021241),
    ('A', 104, 'roman/public/1006/L2/r0100601001001008041_0001_wfi15_f087_cal.asdf', -7.663465133096906),
    ('A', 105, 'roman/public/1006/L2/r0100601001001008042_0001_wfi15_f087_cal.asdf', -7.662113310187124),
    ('A', 106, 'roman/public/1006/L2/r0100601001001008043_0001_wfi12_f087_cal.asdf', -7.660725347217522),
    ('A', 107, 'roman/public/1006/L2/r0100601001001008044_0001_wfi12_f087_cal.asdf', -7.659373524307739),
    ('A', 108, 'roman/public/1006/L2/r0100601001001008045_0001_wfi12_f087_cal.asdf', -7.658021701383404),
    ('A', 109, 'roman/public/1006/L2/r0100601001001008046_0001_wfi12_f087_cal.asdf', -7.656706012727227),
    ('A', 110, 'roman/public/1006/L2/r0100601001001008047_0001_wfi12_f087_cal.asdf', -7.65539032407105),
    ('A', 111, 'roman/public/1006/L2/r0100601001001008048_0001_wfi12_f087_cal.asdf', -7.654002361108724),
    ('A', 112, 'roman/public/1006/L2/r0100601002001001019_0001_wfi15_f213_cal.asdf', -7.626128414354753),
    ('A', 113, 'roman/public/1006/L2/r0100601002001001021_0001_wfi14_f213_cal.asdf', -7.623348883105791),
    ('A', 114, 'roman/public/1006/L2/r0100601002001001030_0001_wfi02_f213_cal.asdf', -7.610918680555187),
    ('A', 115, 'roman/public/1006/L2/r0100601002001001043_0001_wfi06_f213_cal.asdf', -7.59294204282196),
    ('A', 116, 'roman/public/1006/L2/r0100601002001002019_0001_wfi15_f062_cal.asdf', -7.564980486109562),
    ('A', 117, 'roman/public/1006/L2/r0100601002001002021_0001_wfi14_f062_cal.asdf', -7.562235283563496),
    ('A', 118, 'roman/public/1006/L2/r0100601002001002030_0001_wfi02_f062_cal.asdf', -7.549729195598047),
    ('A', 119, 'roman/public/1006/L2/r0100601002001002043_0001_wfi06_f062_cal.asdf', -7.531785995364771),
    ('A', 120, 'roman/public/1006/L2/r0100601002001003019_0001_wfi15_f106_cal.asdf', -7.503909340273822),
    ('A', 121, 'roman/public/1006/L2/r0100601002001003021_0001_wfi14_f106_cal.asdf', -7.50116865162272),
    ('A', 122, 'roman/public/1006/L2/r0100601002001003030_0001_wfi02_f106_cal.asdf', -7.4888080092569),
    ('A', 123, 'roman/public/1006/L2/r0100601002001003043_0001_wfi06_f106_cal.asdf', -7.470907256945793),
    ('A', 124, 'roman/public/1006/L2/r0100601002001004019_0001_wfi15_f129_cal.asdf', -7.441426151621272),
    ('A', 125, 'roman/public/1006/L2/r0100601002001004021_0001_wfi14_f129_cal.asdf', -7.438682760417578),
    ('A', 126, 'roman/public/1006/L2/r0100601002001004030_0001_wfi02_f129_cal.asdf', -7.426252557866974),
    ('A', 127, 'roman/public/1006/L2/r0100601002001004043_0001_wfi06_f129_cal.asdf', -7.408280428237049),
    ('A', 128, 'roman/public/1006/L2/r0100601002001005019_0001_wfi15_f158_cal.asdf', -7.380617887727567),
    ('A', 129, 'roman/public/1006/L2/r0100601002001005021_0001_wfi14_f158_cal.asdf', -7.377877199076465),
    ('A', 130, 'roman/public/1006/L2/r0100601002001005030_0001_wfi02_f158_cal.asdf', -7.365555405092891),
    ('A', 131, 'roman/public/1006/L2/r0100601002001005043_0001_wfi06_f158_cal.asdf', -7.3475462442147546),
    ('A', 132, 'roman/public/1006/L2/r0100601002001006019_0001_wfi15_f184_cal.asdf', -7.3196587615748285),
    ('A', 133, 'roman/public/1006/L2/r0100601002001006021_0001_wfi14_f184_cal.asdf', -7.3169153703711345),
    ('A', 134, 'roman/public/1006/L2/r0100601002001006030_0001_wfi02_f184_cal.asdf', -7.304449930554256),
    ('A', 135, 'roman/public/1006/L2/r0100601002001006043_0001_wfi06_f184_cal.asdf', -7.286581707172445),
    ('A', 136, 'roman/public/1006/L2/r0100601002001007019_0001_wfi15_f146_cal.asdf', -7.260055746533908),
    ('A', 137, 'roman/public/1006/L2/r0100601002001007021_0001_wfi14_f146_cal.asdf', -7.257420821755659),
    ('A', 138, 'roman/public/1006/L2/r0100601002001007030_0001_wfi02_f146_cal.asdf', -7.245606111107918),
    ('A', 139, 'roman/public/1006/L2/r0100601002001007043_0001_wfi06_f146_cal.asdf', -7.228729305556044),
    ('A', 140, 'roman/public/1006/L2/r0100601002001008019_0001_wfi15_f087_cal.asdf', -7.2008892824087525),
    ('A', 141, 'roman/public/1006/L2/r0100601002001008021_0001_wfi14_f087_cal.asdf', -7.1980754224496195),
    ('A', 142, 'roman/public/1006/L2/r0100601002001008030_0001_wfi02_f087_cal.asdf', -7.185534999996889),
    ('A', 143, 'roman/public/1006/L2/r0100601002001008043_0001_wfi06_f087_cal.asdf', -7.167593599537213),
    ('B', 0, 'roman/public/1006/L2/r0100601001001001005_0001_wfi05_f213_cal.asdf', -8.171632245372166),
    ('B', 1, 'roman/public/1006/L2/r0100601001001001010_0001_wfi05_f213_cal.asdf', -8.164800850689062),
    ('B', 2, 'roman/public/1006/L2/r0100601001001001018_0001_wfi05_f213_cal.asdf', -8.15409466435085),
    ('B', 3, 'roman/public/1006/L2/r0100601001001001019_0001_wfi05_f213_cal.asdf', -8.152706701388524),
    ('B', 4, 'roman/public/1006/L2/r0100601001001001022_0001_wfi06_f213_cal.asdf', -8.14868736689823),
    ('B', 5, 'roman/public/1006/L2/r0100601001001001023_0001_wfi06_f213_cal.asdf', -8.147371678242052),
    ('B', 6, 'roman/public/1006/L2/r0100601001001001024_0001_wfi05_f213_cal.asdf', -8.146019855324994),
    ('B', 7, 'roman/public/1006/L2/r0100601001001001025_0001_wfi05_f213_cal.asdf', -8.144668032407935),
    ('B', 8, 'roman/public/1006/L2/r0100601001001001026_0001_wfi05_f213_cal.asdf', -8.143352343751758),
    ('B', 9, 'roman/public/1006/L2/r0100601001001001027_0001_wfi05_f213_cal.asdf', -8.141964380789432),
    ('B', 10, 'roman/public/1006/L2/r0100601001001001029_0001_wfi05_f213_cal.asdf', -8.13929686920892),
    ('B', 11, 'roman/public/1006/L2/r0100601001001001042_0001_wfi08_f213_cal.asdf', -8.1219011284702),
    ('B', 12, 'roman/public/1006/L2/r0100601001001001043_0001_wfi08_f213_cal.asdf', -8.12051317129226),
    ('B', 13, 'roman/public/1006/L2/r0100601001001002005_0001_wfi05_f062_cal.asdf', -8.10553468750004),
    ('B', 14, 'roman/public/1006/L2/r0100601001001002010_0001_wfi05_f062_cal.asdf', -8.098811701391242),
    ('B', 15, 'roman/public/1006/L2/r0100601001001002018_0001_wfi05_f062_cal.asdf', -8.088069380784873),
    ('B', 16, 'roman/public/1006/L2/r0100601001001002019_0001_wfi05_f062_cal.asdf', -8.086645283561666),
    ('B', 17, 'roman/public/1006/L2/r0100601001001002022_0001_wfi06_f062_cal.asdf', -8.082589814817766),
    ('B', 18, 'roman/public/1006/L2/r0100601001001002023_0001_wfi06_f062_cal.asdf', -8.081237986109045),
    ('B', 19, 'roman/public/1006/L2/r0100601001001002024_0001_wfi05_f062_cal.asdf', -8.079886163191986),
    ('B', 20, 'roman/public/1006/L2/r0100601001001002025_0001_wfi05_f062_cal.asdf', -8.078570474535809),
    ('B', 21, 'roman/public/1006/L2/r0100601001001002026_0001_wfi05_f062_cal.asdf', -8.077254785879632),
    ('B', 22, 'roman/public/1006/L2/r0100601001001002027_0001_wfi05_f062_cal.asdf', -8.075902962962573),
    ('B', 23, 'roman/public/1006/L2/r0100601001001002029_0001_wfi05_f062_cal.asdf', -8.073163177083188),
    ('B', 24, 'roman/public/1006/L2/r0100601001001002042_0001_wfi08_f062_cal.asdf', -8.055653611110756),
    ('B', 25, 'roman/public/1006/L2/r0100601001001002043_0001_wfi08_f062_cal.asdf', -8.054301788193698),
    ('B', 26, 'roman/public/1006/L2/r0100601001001003005_0001_wfi05_f106_cal.asdf', -8.039323310185864),
    ('B', 27, 'roman/public/1006/L2/r0100601001001003010_0001_wfi05_f106_cal.asdf', -8.032564189816185),
    ('B', 28, 'roman/public/1006/L2/r0100601001001003018_0001_wfi05_f106_cal.asdf', -8.021821869209816),
    ('B', 29, 'roman/public/1006/L2/r0100601001001003019_0001_wfi05_f106_cal.asdf', -8.02043390624749),
    ('B', 30, 'roman/public/1006/L2/r0100601001001003022_0001_wfi06_f106_cal.asdf', -8.01630615740578),
    ('B', 31, 'roman/public/1006/L2/r0100601001001003023_0001_wfi06_f106_cal.asdf', -8.014990474533988),
    ('B', 32, 'roman/public/1006/L2/r0100601001001003024_0001_wfi05_f106_cal.asdf', -8.013602511571662),
    ('B', 33, 'roman/public/1006/L2/r0100601001001003025_0001_wfi05_f106_cal.asdf', -8.012250688654603),
    ('B', 34, 'roman/public/1006/L2/r0100601001001003026_0001_wfi05_f106_cal.asdf', -8.010934999998426),
    ('B', 35, 'roman/public/1006/L2/r0100601001001003027_0001_wfi05_f106_cal.asdf', -8.0095470370361),
    ('B', 36, 'roman/public/1006/L2/r0100601001001003029_0001_wfi05_f106_cal.asdf', -8.006843391201983),
    ('B', 37, 'roman/public/1006/L2/r0100601001001003042_0001_wfi08_f106_cal.asdf', -7.989228124999499),
    ('B', 38, 'roman/public/1006/L2/r0100601001001003043_0001_wfi08_f106_cal.asdf', -7.987840162037173),
    ('B', 39, 'roman/public/1006/L2/r0100601001001004005_0001_wfi05_f129_cal.asdf', -7.973114641201391),
    ('B', 40, 'roman/public/1006/L2/r0100601001001004010_0001_wfi05_f129_cal.asdf', -7.966391655092593),
    ('B', 41, 'roman/public/1006/L2/r0100601001001004018_0001_wfi05_f129_cal.asdf', -7.955685468747106),
    ('B', 42, 'roman/public/1006/L2/r0100601001001004019_0001_wfi05_f129_cal.asdf', -7.954297511576442),
    ('B', 43, 'roman/public/1006/L2/r0100601001001004022_0001_wfi06_f129_cal.asdf', -7.95024203704088),
    ('B', 44, 'roman/public/1006/L2/r0100601001001004023_0001_wfi06_f129_cal.asdf', -7.948890208332159),
    ('B', 45, 'roman/public/1006/L2/r0100601001001004024_0001_wfi05_f129_cal.asdf', -7.9475383854151005),
    ('B', 46, 'roman/public/1006/L2/r0100601001001004025_0001_wfi05_f129_cal.asdf', -7.946222696758923),
    ('B', 47, 'roman/public/1006/L2/r0100601001001004026_0001_wfi05_f129_cal.asdf', -7.944907013887132),
    ('B', 48, 'roman/public/1006/L2/r0100601001001004027_0001_wfi05_f129_cal.asdf', -7.943555185185687),
    ('B', 49, 'roman/public/1006/L2/r0100601001001004029_0001_wfi05_f129_cal.asdf', -7.940815399306302),
    ('B', 50, 'roman/public/1006/L2/r0100601001001004042_0001_wfi08_f129_cal.asdf', -7.923458506942552),
    ('B', 51, 'roman/public/1006/L2/r0100601001001004043_0001_wfi08_f129_cal.asdf', -7.922070543980226),
    ('B', 52, 'roman/public/1006/L2/r0100601001001005005_0001_wfi05_f158_cal.asdf', -7.907055925927125),
    ('B', 53, 'roman/public/1006/L2/r0100601001001005010_0001_wfi05_f158_cal.asdf', -7.900224531251297),
    ('B', 54, 'roman/public/1006/L2/r0100601001001005018_0001_wfi05_f158_cal.asdf', -7.889590619211958),
    ('B', 55, 'roman/public/1006/L2/r0100601001001005019_0001_wfi05_f158_cal.asdf', -7.8882387962949),
    ('B', 56, 'roman/public/1006/L2/r0100601001001005022_0001_wfi06_f158_cal.asdf', -7.884183321759338),
    ('B', 57, 'roman/public/1006/L2/r0100601001001005023_0001_wfi06_f158_cal.asdf', -7.8828676388875465),
    ('B', 58, 'roman/public/1006/L2/r0100601001001005024_0001_wfi05_f158_cal.asdf', -7.881515810186102),
    ('B', 59, 'roman/public/1006/L2/r0100601001001005025_0001_wfi05_f158_cal.asdf', -7.880200121522648),
    ('B', 60, 'roman/public/1006/L2/r0100601001001005026_0001_wfi05_f158_cal.asdf', -7.878884432866471),
    ('B', 61, 'roman/public/1006/L2/r0100601001001005027_0001_wfi05_f158_cal.asdf', -7.877496475695807),
    ('B', 62, 'roman/public/1006/L2/r0100601001001005029_0001_wfi05_f158_cal.asdf', -7.8747928240773035),
    ('B', 63, 'roman/public/1006/L2/r0100601001001005042_0001_wfi08_f158_cal.asdf', -7.857255243055988),
    ('B', 64, 'roman/public/1006/L2/r0100601001001005043_0001_wfi08_f158_cal.asdf', -7.8559034201389295),
    ('B', 65, 'roman/public/1006/L2/r0100601001001006005_0001_wfi05_f184_cal.asdf', -7.84114175925788),
    ('B', 66, 'roman/public/1006/L2/r0100601001001006010_0001_wfi05_f184_cal.asdf', -7.834310370366438),
    ('B', 67, 'roman/public/1006/L2/r0100601001001006018_0001_wfi05_f184_cal.asdf', -7.823568043982959),
    ('B', 68, 'roman/public/1006/L2/r0100601001001006019_0001_wfi05_f184_cal.asdf', -7.822180081013357),
    ('B', 69, 'roman/public/1006/L2/r0100601001001006022_0001_wfi06_f184_cal.asdf', -7.81808847222419),
    ('B', 70, 'roman/public/1006/L2/r0100601001001006023_0001_wfi06_f184_cal.asdf', -7.816772789352399),
    ('B', 71, 'roman/public/1006/L2/r0100601001001006024_0001_wfi05_f184_cal.asdf', -7.815384826390073),
    ('B', 72, 'roman/public/1006/L2/r0100601001001006025_0001_wfi05_f184_cal.asdf', -7.814069137733895),
    ('B', 73, 'roman/public/1006/L2/r0100601001001006026_0001_wfi05_f184_cal.asdf', -7.812717314809561),
    ('B', 74, 'roman/public/1006/L2/r0100601001001006027_0001_wfi05_f184_cal.asdf', -7.811329351854511),
    ('B', 75, 'roman/public/1006/L2/r0100601001001006029_0001_wfi05_f184_cal.asdf', -7.808625706020393),
    ('B', 76, 'roman/public/1006/L2/r0100601001001006042_0001_wfi08_f184_cal.asdf', -7.791118848377664),
    ('B', 77, 'roman/public/1006/L2/r0100601001001006043_0001_wfi08_f184_cal.asdf', -7.789730885415338),
    ('B', 78, 'roman/public/1006/L2/r0100601001001007005_0001_wfi05_f146_cal.asdf', -7.775081834493903),
    ('B', 79, 'roman/public/1006/L2/r0100601001001007010_0001_wfi05_f146_cal.asdf', -7.768761012732284),
    ('B', 80, 'roman/public/1006/L2/r0100601001001007018_0001_wfi05_f146_cal.asdf', -7.758495925925672),
    ('B', 81, 'roman/public/1006/L2/r0100601001001007019_0001_wfi05_f146_cal.asdf', -7.757253443283844),
    ('B', 82, 'roman/public/1006/L2/r0100601001001007022_0001_wfi06_f146_cal.asdf', -7.753381452552276),
    ('B', 83, 'roman/public/1006/L2/r0100601001001007023_0001_wfi06_f146_cal.asdf', -7.7521389699104475),
    ('B', 84, 'roman/public/1006/L2/r0100601001001007024_0001_wfi05_f146_cal.asdf', -7.7508242129624705),
    ('B', 85, 'roman/public/1006/L2/r0100601001001007025_0001_wfi05_f146_cal.asdf', -7.749581730327918),
    ('B', 86, 'roman/public/1006/L2/r0100601001001007026_0001_wfi05_f146_cal.asdf', -7.748303113425209),
    ('B', 87, 'roman/public/1006/L2/r0100601001001007027_0001_wfi05_f146_cal.asdf', -7.747060630790656),
    ('B', 88, 'roman/public/1006/L2/r0100601001001007029_0001_wfi05_f146_cal.asdf', -7.744539531253395),
    ('B', 89, 'roman/public/1006/L2/r0100601001001007042_0001_wfi08_f146_cal.asdf', -7.727953622685163),
    ('B', 90, 'roman/public/1006/L2/r0100601001001007043_0001_wfi08_f146_cal.asdf', -7.72667500578973),
    ('B', 91, 'roman/public/1006/L2/r0100601001001008005_0001_wfi05_f087_cal.asdf', -7.712280769672361),
    ('B', 92, 'roman/public/1006/L2/r0100601001001008010_0001_wfi05_f087_cal.asdf', -7.705521649302682),
    ('B', 93, 'roman/public/1006/L2/r0100601001001008018_0001_wfi05_f087_cal.asdf', -7.6945986458304105),
    ('B', 94, 'roman/public/1006/L2/r0100601001001008019_0001_wfi05_f087_cal.asdf', -7.693210682868084),
    ('B', 95, 'roman/public/1006/L2/r0100601001001008022_0001_wfi06_f087_cal.asdf', -7.689155208332522),
    ('B', 96, 'roman/public/1006/L2/r0100601001001008023_0001_wfi06_f087_cal.asdf', -7.687803385415464),
    ('B', 97, 'roman/public/1006/L2/r0100601001001008024_0001_wfi05_f087_cal.asdf', -7.686415422453138),
    ('B', 98, 'roman/public/1006/L2/r0100601001001008025_0001_wfi05_f087_cal.asdf', -7.685063599536079),
    ('B', 99, 'roman/public/1006/L2/r0100601001001008026_0001_wfi05_f087_cal.asdf', -7.683747910879902),
    ('B', 100, 'roman/public/1006/L2/r0100601001001008027_0001_wfi05_f087_cal.asdf', -7.682359953701962),
    ('B', 101, 'roman/public/1006/L2/r0100601001001008029_0001_wfi05_f087_cal.asdf', -7.679620162038191),
    ('B', 102, 'roman/public/1006/L2/r0100601001001008042_0001_wfi08_f087_cal.asdf', -7.662113310187124),
    ('B', 103, 'roman/public/1006/L2/r0100601001001008043_0001_wfi08_f087_cal.asdf', -7.660725347217522),
    ('B', 104, 'roman/public/1006/L2/r0100601002001001001_0001_wfi10_f213_cal.asdf', -7.650973483796406),
    ('B', 105, 'roman/public/1006/L2/r0100601002001001013_0001_wfi02_f213_cal.asdf', -7.634383906246512),
    ('B', 106, 'roman/public/1006/L2/r0100601002001001018_0001_wfi05_f213_cal.asdf', -7.627516377309803),
    ('B', 107, 'roman/public/1006/L2/r0100601002001001022_0001_wfi05_f213_cal.asdf', -7.621997060181457),
    ('B', 108, 'roman/public/1006/L2/r0100601002001001026_0001_wfi09_f213_cal.asdf', -7.616434386574838),
    ('B', 109, 'roman/public/1006/L2/r0100601002001002001_0001_wfi10_f062_cal.asdf', -7.589876122685382),
    ('B', 110, 'roman/public/1006/L2/r0100601002001002013_0001_wfi02_f062_cal.asdf', -7.573280231481476),
    ('B', 111, 'roman/public/1006/L2/r0100601002001002018_0001_wfi05_f062_cal.asdf', -7.566368443287502),
    ('B', 112, 'roman/public/1006/L2/r0100601002001002022_0001_wfi05_f062_cal.asdf', -7.560847326385556),
    ('B', 113, 'roman/public/1006/L2/r0100601002001002026_0001_wfi09_f062_cal.asdf', -7.555212378472788),
    ('B', 114, 'roman/public/1006/L2/r0100601002001003001_0001_wfi10_f106_cal.asdf', -7.528757112268067),
    ('B', 115, 'roman/public/1006/L2/r0100601002001003013_0001_wfi02_f106_cal.asdf', -7.5120979687490035),
    ('B', 116, 'roman/public/1006/L2/r0100601002001003018_0001_wfi05_f106_cal.asdf', -7.505225023145613),
    ('B', 117, 'roman/public/1006/L2/r0100601002001003022_0001_wfi05_f106_cal.asdf', -7.499780688653118),
    ('B', 118, 'roman/public/1006/L2/r0100601002001003026_0001_wfi09_f106_cal.asdf', -7.494218015046499),
    ('B', 119, 'roman/public/1006/L2/r0100601002001004001_0001_wfi10_f129_cal.asdf', -7.467838634256623),
    ('B', 120, 'roman/public/1006/L2/r0100601002001004013_0001_wfi02_f129_cal.asdf', -7.4496825462993),
    ('B', 121, 'roman/public/1006/L2/r0100601002001004018_0001_wfi05_f129_cal.asdf', -7.442741840277449),
    ('B', 122, 'roman/public/1006/L2/r0100601002001004022_0001_wfi05_f129_cal.asdf', -7.437330937500519),
    ('B', 123, 'roman/public/1006/L2/r0100601002001004026_0001_wfi09_f129_cal.asdf', -7.4317682638866245),
    ('B', 124, 'roman/public/1006/L2/r0100601002001005001_0001_wfi10_f158_cal.asdf', -7.405284079861303),
    ('B', 125, 'roman/public/1006/L2/r0100601002001005013_0001_wfi02_f158_cal.asdf', -7.388873379633878),
    ('B', 126, 'roman/public/1006/L2/r0100601002001005018_0001_wfi05_f158_cal.asdf', -7.382005850697169),
    ('B', 127, 'roman/public/1006/L2/r0100601002001005022_0001_wfi05_f158_cal.asdf', -7.3764892418985255),
    ('B', 128, 'roman/public/1006/L2/r0100601002001005026_0001_wfi09_f158_cal.asdf', -7.3709988425907795),
    ('B', 129, 'roman/public/1006/L2/r0100601002001006001_0001_wfi10_f184_cal.asdf', -7.3445137557864655),
    ('B', 130, 'roman/public/1006/L2/r0100601002001006013_0001_wfi02_f184_cal.asdf', -7.3279187673615525),
    ('B', 131, 'roman/public/1006/L2/r0100601002001006018_0001_wfi05_f184_cal.asdf', -7.321010590276273),
    ('B', 132, 'roman/public/1006/L2/r0100601002001006022_0001_wfi05_f184_cal.asdf', -7.315527407408808),
    ('B', 133, 'roman/public/1006/L2/r0100601002001006026_0001_wfi09_f184_cal.asdf', -7.3099656365739065),
    ('B', 134, 'roman/public/1006/L2/r0100601002001007001_0001_wfi10_f146_cal.asdf', -7.283548778941622),
    ('B', 135, 'roman/public/1006/L2/r0100601002001007013_0001_wfi02_f146_cal.asdf', -7.267908142355736),
    ('B', 136, 'roman/public/1006/L2/r0100601002001007018_0001_wfi05_f146_cal.asdf', -7.2613343634293415),
    ('B', 137, 'roman/public/1006/L2/r0100601002001007022_0001_wfi05_f146_cal.asdf', -7.256105162035965),
    ('B', 138, 'roman/public/1006/L2/r0100601002001007026_0001_wfi09_f146_cal.asdf', -7.250831707176985),
    ('B', 139, 'roman/public/1006/L2/r0100601002001008001_0001_wfi10_f087_cal.asdf', -7.225806626156555),
    ('B', 140, 'roman/public/1006/L2/r0100601002001008013_0001_wfi02_f087_cal.asdf', -7.209145682871167),
    ('B', 141, 'roman/public/1006/L2/r0100601002001008018_0001_wfi05_f087_cal.asdf', -7.202241111110197),
    ('B', 142, 'roman/public/1006/L2/r0100601002001008022_0001_wfi05_f087_cal.asdf', -7.196687459494569),
    ('B', 143, 'roman/public/1006/L2/r0100601002001008026_0001_wfi09_f087_cal.asdf', -7.191125694444054),
)
FROZEN_BY_EPOCH_I: dict[tuple[str, int], tuple[str, float]] = {
    (ep, frame_i): (key, t_val) for ep, frame_i, key, t_val in FROZEN_FRAMES
}
FROZEN_BY_KEY: dict[str, tuple[str, int, float]] = {
    key: (ep, frame_i, t_val) for ep, frame_i, key, t_val in FROZEN_FRAMES
}
FROZEN_KEYS_BY_EPOCH: dict[str, frozenset[str]] = {
    ep: frozenset(key for f_ep, _, key, _ in FROZEN_FRAMES if f_ep == ep)
    for ep in EPOCH_SPECS
}
FROZEN_URLS: frozenset[str] = frozenset(
    S3_BASE + key for _, _, key, _ in FROZEN_FRAMES
)

MAX_WORKERS = 4
MAX_GIB = 80.0
DEFAULT_MAX_GIB = MAX_GIB
GIB = 1024 ** 3
MAX_TOTAL_BYTES = int(MAX_GIB * GIB)
MAX_FILE_BYTES = 320 * 1024 * 1024
MAX_ATTEMPTS = 3
CHUNK_SIZE = 256 * 1024
HTTP_TIMEOUT = 120

HALF_WIDTH = 10
STAMP_SIZE = 2 * HALF_WIDTH + 1
OFF_CHIP_DQ = np.uint32(0xFFFFFFFF)

MJD_ZERO = 61361.67598699074
TIME_TOL_SEC = 5.0
EPS_DEG = 1e-5
EPS_AS = EPS_DEG * 3600.0

LOG_COLUMNS = ["epoch", "i", "key", "t", "mjd", "sha256", "bytes", "status", "error"]
RETRYABLE_HTTP_STATUS = frozenset({408, 429, 500, 502, 503, 504})


class ValidationError(ValueError):
    """Raised when an input key, URL, epoch, or schema violates strict policy."""


class RedirectNotAllowedError(OSError):
    """Raised whenever an HTTP 3xx redirect response is received."""


class FileTooLargeError(OSError):
    """Raised when a single exposure exceeds MAX_FILE_BYTES."""


class BudgetExceededError(OSError):
    """Raised when total streamed bytes (including retries) exceed --max-gib."""


class TimeCheckError(ValueError):
    """Raised when exposure UTC MJD midpoint disagrees with frame.csv t."""

    def __init__(self, message: str, mjd: float = float("nan")) -> None:
        super().__init__(message)
        self.mjd = mjd


class ByteBudget:
    """Thread-safe shared byte cap accounting for all attempts and retries."""

    def __init__(self, max_bytes: int) -> None:
        if isinstance(max_bytes, bool) or max_bytes <= 0:
            raise ValidationError(f"max_bytes must be positive, got {max_bytes}")
        if int(max_bytes) > MAX_TOTAL_BYTES:
            raise ValidationError(
                f"max_bytes {max_bytes} exceeds hard cap {MAX_TOTAL_BYTES} bytes"
            )
        self.max_bytes = int(max_bytes)
        self._used = 0
        self._lock = threading.Lock()

    @property
    def used(self) -> int:
        with self._lock:
            return self._used

    def remaining(self) -> int:
        with self._lock:
            return max(0, self.max_bytes - self._used)

    def consume(self, n: int) -> None:
        if n <= 0:
            return
        with self._lock:
            self._used += int(n)
            if self._used > self.max_bytes:
                raise BudgetExceededError(
                    f"Shared download cap exceeded: {self._used} > {self.max_bytes} bytes"
                )


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Reject all HTTP redirects instead of following them."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise RedirectNotAllowedError(f"HTTP redirect {code} blocked (Location={newurl!r})")

    def http_error_301(self, req, fp, code, msg, headers):
        raise RedirectNotAllowedError(f"HTTP redirect {code} blocked")

    http_error_302 = http_error_301
    http_error_303 = http_error_301
    http_error_307 = http_error_301
    http_error_308 = http_error_301


def build_strict_opener() -> urllib.request.OpenerDirector:
    """Build an HTTPS-only urllib opener that refuses redirects and non-HTTPS schemes."""
    opener = urllib.request.OpenerDirector()
    opener.add_handler(urllib.request.UnknownHandler())
    opener.add_handler(urllib.request.HTTPSHandler(context=ssl.create_default_context()))
    opener.add_handler(_NoRedirectHandler())
    opener.add_handler(urllib.request.HTTPDefaultErrorHandler())
    opener.add_handler(urllib.request.HTTPErrorProcessor())
    return opener


def validate_key_and_url(key: str, epoch: str) -> str:
    """Strictly validate Roman L2 key structure, frozen membership, and exact HTTPS URL."""
    if epoch not in KEY_PATTERNS:
        valid = ', '.join(sorted(KEY_PATTERNS))
        raise ValidationError(f"Invalid epoch {epoch!r}: expected one of {valid}")
    if not isinstance(key, str) or not KEY_PATTERNS[epoch].match(key):
        spec = EPOCH_SPECS[epoch]
        dets = "|".join(spec["detectors"])
        filts = "|".join(spec["filters"])
        raise ValidationError(
            f"Disallowed key {key!r} for epoch {epoch} (expected "
            f"roman/public/{spec['program']}/L2/r{spec['visit_prefix']}<14 digits>_"
            f"<4 digits>_({dets})_({filts})_cal.asdf)"
        )
    if key not in FROZEN_KEYS_BY_EPOCH[epoch]:
        raise ValidationError(
            f"Key {key!r} is not in frozen manifest for epoch {epoch!r}"
        )
    url = S3_BASE + key
    parsed = urllib.parse.urlsplit(url)
    if (
        parsed.scheme != "https"
        or parsed.netloc != S3_HOST
        or parsed.hostname != S3_HOST
        or parsed.port is not None
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query != ""
        or parsed.fragment != ""
        or parsed.path != "/" + key
        or url not in FROZEN_URLS
    ):
        raise ValidationError(f"URL failed strict host/path verification: {url!r}")
    return url


def validate_frozen_frame_row(
    epoch: str, frame_i: int, key: str, t_val: float, row_idx: int = 0
) -> str:
    """Verify a frame row matches a literal frozen (epoch, i, key, t) entry."""
    if isinstance(frame_i, bool) or not isinstance(frame_i, int) or frame_i < 0:
        raise ValidationError(f"frame.csv row {row_idx}: invalid i {frame_i!r}")
    if isinstance(t_val, bool) or not isinstance(t_val, (int, float)) or not math.isfinite(t_val):
        raise ValidationError(f"frame.csv row {row_idx}: invalid t {t_val!r}")
    url = validate_key_and_url(key, epoch)
    expected = FROZEN_BY_EPOCH_I.get((epoch, frame_i))
    if expected is None:
        raise ValidationError(
            f"frame.csv row {row_idx}: (epoch, i)=({epoch!r}, {frame_i}) not in frozen manifest"
        )
    exp_key, exp_t = expected
    if key != exp_key:
        raise ValidationError(
            f"frame.csv row {row_idx}: key {key!r} does not match frozen key "
            f"{exp_key!r} for ({epoch!r}, {frame_i})"
        )
    if abs(float(t_val) - exp_t) > TIME_MATCH_TOL_DAYS:
        raise ValidationError(
            f"frame.csv row {row_idx}: t={t_val!r} disagrees with frozen "
            f"t={exp_t!r} by {abs(float(t_val) - exp_t):.3e} d (> {TIME_MATCH_TOL_DAYS:.1e} d)"
        )
    return url


def _check_url_exact(url: str) -> None:
    if not isinstance(url, str):
        raise ValidationError(f"Refusing non-string URL: {url!r}")
    parsed = urllib.parse.urlsplit(url)
    key = parsed.path[1:] if parsed.path.startswith("/") else ""
    frozen = FROZEN_BY_KEY.get(key)
    if (
        parsed.scheme != "https"
        or parsed.netloc != S3_HOST
        or parsed.hostname != S3_HOST
        or parsed.port is not None
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query != ""
        or parsed.fragment != ""
        or parsed.path != "/" + key
        or frozen is None
        or not KEY_PATTERNS[frozen[0]].match(key)
        or url not in FROZEN_URLS
    ):
        raise ValidationError(f"Refusing non-whitelisted URL: {url!r}")


def _parse_content_length(headers: Any) -> int | None:
    raw = headers.get("Content-Length") if headers is not None else None
    if raw is None or str(raw).strip() == "":
        return None
    s = str(raw).strip()
    if not s.isdigit():
        raise ValidationError(f"Invalid Content-Length header: {raw!r}")
    return int(s)


def download_bytes(
    url: str,
    budget: ByteBudget,
    *,
    opener: Any = None,
    max_file_bytes: int = MAX_FILE_BYTES,
    max_attempts: int = MAX_ATTEMPTS,
    timeout: float = HTTP_TIMEOUT,
    backoff_base: float = 1.0,
) -> bytes:
    """Stream one object into memory with per-file cap, shared cap, and retry accounting."""
    _check_url_exact(url)
    if isinstance(max_file_bytes, bool) or not (1 <= max_file_bytes <= MAX_FILE_BYTES):
        raise ValidationError(
            f"max_file_bytes must be in 1..{MAX_FILE_BYTES}, got {max_file_bytes}"
        )
    if budget.max_bytes > MAX_TOTAL_BYTES:
        raise ValidationError(
            f"Budget max_bytes {budget.max_bytes} exceeds hard cap {MAX_TOTAL_BYTES}"
        )
    if max_attempts < 1:
        raise ValidationError("max_attempts must be >= 1")
    active_opener = opener if opener is not None else build_strict_opener()
    last_exc: Exception | None = None

    for attempt in range(max_attempts):
        if budget.remaining() <= 0:
            raise BudgetExceededError(
                f"Shared download cap exhausted ({budget.used}/{budget.max_bytes} bytes)"
            )
        try:
            req = urllib.request.Request(url, method="GET")
            with active_opener.open(req, timeout=timeout) as resp:
                status = getattr(resp, "status", None)
                if status is None and hasattr(resp, "getcode"):
                    status = resp.getcode()
                if status is not None and 300 <= int(status) < 400:
                    raise RedirectNotAllowedError(f"HTTP redirect {status} blocked")
                if status is not None and int(status) != 200:
                    raise urllib.error.HTTPError(
                        url, int(status), f"Unexpected HTTP status {status}", resp.headers, None
                    )
                final_url = resp.geturl() if hasattr(resp, "geturl") else url
                if final_url != url:
                    raise RedirectNotAllowedError(
                        f"Response URL mismatch ({final_url!r} != {url!r})"
                    )

                expected_len = _parse_content_length(getattr(resp, "headers", None))
                if expected_len is not None:
                    if expected_len > max_file_bytes:
                        raise FileTooLargeError(
                            f"Content-Length {expected_len} exceeds {max_file_bytes} bytes"
                        )
                    if expected_len > budget.remaining():
                        raise BudgetExceededError(
                            f"Content-Length {expected_len} exceeds remaining cap "
                            f"{budget.remaining()} bytes"
                        )

                buf = bytearray()
                while True:
                    rem_file = max_file_bytes - len(buf)
                    rem_budget = budget.remaining()
                    to_read = min(CHUNK_SIZE, rem_file + 1, rem_budget + 1)
                    chunk = resp.read(to_read)
                    if not chunk:
                        break
                    budget.consume(len(chunk))
                    if len(buf) + len(chunk) > max_file_bytes:
                        raise FileTooLargeError(
                            f"Downloaded size {len(buf) + len(chunk)} exceeds {max_file_bytes} bytes"
                        )
                    buf.extend(chunk)

                if expected_len is not None and len(buf) != expected_len:
                    raise OSError(
                        f"Truncated response: got {len(buf)} bytes, expected {expected_len}"
                    )
                return bytes(buf)

        except (
            ValidationError,
            RedirectNotAllowedError,
            FileTooLargeError,
            BudgetExceededError,
        ):
            raise
        except urllib.error.HTTPError as exc:
            if 300 <= exc.code < 400:
                raise RedirectNotAllowedError(f"HTTP redirect {exc.code} blocked") from exc
            last_exc = exc
            if exc.code not in RETRYABLE_HTTP_STATUS or attempt == max_attempts - 1:
                raise
        except (urllib.error.URLError, http.client.HTTPException, OSError, TimeoutError) as exc:
            last_exc = exc
            if attempt == max_attempts - 1:
                raise

        if backoff_base > 0:
            time.sleep(backoff_base * (2 ** attempt))

    assert last_exc is not None
    raise last_exc


def _to_scalar_float(val: Any) -> float:
    arr = np.asarray(getattr(val, "value", val), dtype=np.float64)
    if arr.size != 1:
        raise ValueError(f"Expected scalar float from WCS invert, got shape {arr.shape}")
    return float(arr.reshape(-1)[0])


def compute_first_star_jacobian(
    wcs: Any, ra0: float, dec0: float, x0: float, y0: float
) -> np.ndarray:
    """Compute 2x2 Jacobian d(x,y)/d(East,North) in px/arcsec at star 0."""
    cosd = math.cos(math.radians(dec0))
    if abs(cosd) < 1e-12 or not (math.isfinite(x0) and math.isfinite(y0)):
        return np.full((2, 2), np.nan, dtype=np.float64)
    x_ra, y_ra = wcs.invert(ra0 + EPS_DEG / cosd, dec0)
    x_dc, y_dc = wcs.invert(ra0, dec0 + EPS_DEG)
    return np.array(
        [
            [
                (_to_scalar_float(x_ra) - x0) / EPS_AS,
                (_to_scalar_float(x_dc) - x0) / EPS_AS,
            ],
            [
                (_to_scalar_float(y_ra) - y0) / EPS_AS,
                (_to_scalar_float(y_dc) - y0) / EPS_AS,
            ],
        ],
        dtype=np.float64,
    )


def slice_stamps(
    data: np.ndarray,
    err: np.ndarray,
    dq: np.ndarray,
    xs: np.ndarray,
    ys: np.ndarray,
    half: int = HALF_WIDTH,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Slice (2*half+1)x(2*half+1) cutouts; off-chip stars get NaN and all-ones DQ."""
    if data.ndim != 2 or err.shape != data.shape or dq.shape != data.shape:
        raise ValueError(
            f"Expected matching 2D arrays, got data={data.shape}, err={err.shape}, dq={dq.shape}"
        )
    h, w = data.shape
    sz = 2 * half + 1
    n = len(xs)
    d_out = np.full((n, sz, sz), np.nan, dtype=np.float32)
    e_out = np.full((n, sz, sz), np.nan, dtype=np.float32)
    q_out = np.full((n, sz, sz), OFF_CHIP_DQ, dtype=np.uint32)

    for k in range(n):
        xf = float(xs[k])
        yf = float(ys[k])
        if not (math.isfinite(xf) and math.isfinite(yf)):
            continue
        u = int(round(xf))
        v = int(round(yf))
        if half <= u < w - half and half <= v < h - half:
            sl = (slice(v - half, v + half + 1), slice(u - half, u + half + 1))
            d_out[k] = data[sl]
            e_out[k] = err[sl]
            q_out[k] = dq[sl]
    return d_out, e_out, q_out


def extract_exposure_from_asdf(
    buf: bytes,
    stars: dict[str, np.ndarray],
    expected_t: float,
) -> dict[str, np.ndarray]:
    """Validate ASDF checksums, check UTC MJD midpoint, and extract cutouts for one exposure."""
    import asdf

    ra = stars["ra"]
    dec = stars["dec"]
    star_ids = stars["id"]
    n_stars = len(star_ids)
    if n_stars == 0:
        raise ValidationError("At least one star is required for epoch")

    with asdf.open(io.BytesIO(buf), lazy_load=True, memmap=False, validate_checksums=True) as a:
        roman = a["roman"]
        meta = roman["meta"]
        wcs = meta["wcs"]
        obs = meta["exposure"]
        mid = obs["start_time"] + (obs["end_time"] - obs["start_time"]) / 2
        mjd = float(mid.utc.mjd)

        if not math.isfinite(mjd):
            raise TimeCheckError(f"Non-finite UTC MJD midpoint: {mjd!r}")
        dt_sec = abs((mjd - MJD_ZERO) - expected_t) * 86400.0
        if dt_sec > TIME_TOL_SEC:
            raise TimeCheckError(
                f"UTC MJD midpoint {mjd:.8f} (t_obs={mjd - MJD_ZERO:.8f}) disagrees with "
                f"frame t={expected_t:.8f} by {dt_sec:.3f} s (> {TIME_TOL_SEC:.1f} s)",
                mjd=mjd,
            )

        x_raw, y_raw = wcs.invert(ra, dec)
        x = np.atleast_1d(np.asarray(getattr(x_raw, "value", x_raw), dtype=np.float64)).reshape(-1)
        y = np.atleast_1d(np.asarray(getattr(y_raw, "value", y_raw), dtype=np.float64)).reshape(-1)
        if x.shape != (n_stars,) or y.shape != (n_stars,):
            raise ValueError(
                f"Unexpected WCS invert shapes: x={x.shape}, y={y.shape}, expected ({n_stars},)"
            )

        jac = compute_first_star_jacobian(wcs, float(ra[0]), float(dec[0]), float(x[0]), float(y[0]))

        data_arr = np.asarray(getattr(roman["data"], "value", roman["data"]), dtype=np.float32)
        err_arr = np.asarray(getattr(roman["err"], "value", roman["err"]), dtype=np.float32)
        dq_arr = np.asarray(getattr(roman["dq"], "value", roman["dq"]), dtype=np.uint32)
        d_out, e_out, q_out = slice_stamps(data_arr, err_arr, dq_arr, x, y, HALF_WIDTH)
        del data_arr, err_arr, dq_arr

    return {
        "id": star_ids.astype(np.int64, copy=True),
        "x": x,
        "y": y,
        "data": d_out,
        "err": e_out,
        "dq": q_out,
        "jac": jac,
        "mjd": np.float64(mjd),
        "ra": ra.astype(np.float64, copy=True),
        "dec": dec.astype(np.float64, copy=True),
    }


def _parse_strict_int(val: Any, col_name: str, row_idx: int) -> int:
    if pd.isna(val) or isinstance(val, bool):
        raise ValidationError(f"Row {row_idx}: invalid integer in {col_name!r}: {val!r}")
    if isinstance(val, (int, np.integer)):
        return int(val)
    if isinstance(val, (float, np.floating)):
        if math.isfinite(float(val)) and float(val).is_integer():
            return int(val)
        raise ValidationError(f"Row {row_idx}: non-integer float in {col_name!r}: {val!r}")
    s = str(val).strip()
    try:
        return int(s)
    except ValueError as exc:
        raise ValidationError(f"Row {row_idx}: invalid integer in {col_name!r}: {val!r}") from exc


def _parse_finite_float(val: Any, col_name: str, row_idx: int) -> float:
    if pd.isna(val) or isinstance(val, bool):
        raise ValidationError(f"Row {row_idx}: invalid float in {col_name!r}: {val!r}")
    try:
        f = float(val)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"Row {row_idx}: invalid float in {col_name!r}: {val!r}") from exc
    if not math.isfinite(f):
        raise ValidationError(f"Row {row_idx}: non-finite float in {col_name!r}: {val!r}")
    return f


def load_frames_csv(path: Path) -> list[dict[str, Any]]:
    """Load and strictly validate frame.csv rows against the frozen manifest."""
    df = pd.read_csv(path, dtype={"epoch": "object", "key": "object"})
    required = {"epoch", "i", "key", "t"}
    missing = required - set(df.columns)
    if missing:
        raise ValidationError(f"frame.csv missing columns: {sorted(missing)}")
    if len(df) == 0:
        raise ValidationError("frame.csv contains no rows")

    rows: list[dict[str, Any]] = []
    seen_epoch_i: set[tuple[str, int]] = set()
    seen_keys: set[str] = set()
    for idx, rec in enumerate(df.itertuples(index=False)):
        ep_raw = getattr(rec, "epoch")
        if pd.isna(ep_raw):
            raise ValidationError(f"frame.csv row {idx}: missing epoch")
        ep = str(ep_raw).strip()
        if ep not in EPOCH_DETECTOR:
            raise ValidationError(f"frame.csv row {idx}: invalid epoch {ep!r}")

        frame_i = _parse_strict_int(getattr(rec, "i"), "i", idx)
        if frame_i < 0:
            raise ValidationError(f"frame.csv row {idx}: i must be >= 0, got {frame_i}")
        if (ep, frame_i) in seen_epoch_i:
            raise ValidationError(f"frame.csv row {idx}: duplicate (epoch, i)=({ep!r}, {frame_i})")
        seen_epoch_i.add((ep, frame_i))

        key_raw = getattr(rec, "key")
        key = "" if pd.isna(key_raw) else str(key_raw)
        if key in seen_keys:
            raise ValidationError(f"frame.csv row {idx}: duplicate key {key!r}")
        seen_keys.add(key)

        t_val = _parse_finite_float(getattr(rec, "t"), "t", idx)
        validate_frozen_frame_row(ep, frame_i, key, t_val, row_idx=idx)
        rows.append({"order": idx, "epoch": ep, "i": frame_i, "key": key, "t": t_val})
    return rows


def load_stars_csv(path: Path) -> dict[str, dict[str, np.ndarray]]:
    """Load stars.csv using pandas, grouped by epoch in preserved row order."""
    df = pd.read_csv(path, dtype={"epoch": "object"})
    required = {"epoch", "id", "ra", "dec"}
    missing = required - set(df.columns)
    if missing:
        raise ValidationError(f"stars.csv missing columns: {sorted(missing)}")

    grouped: dict[str, list[tuple[int, float, float]]] = {ep: [] for ep in KEY_PATTERNS}
    for idx, rec in enumerate(df.itertuples(index=False)):
        ep_raw = getattr(rec, "epoch")
        if pd.isna(ep_raw):
            raise ValidationError(f"stars.csv row {idx}: missing epoch")
        ep = str(ep_raw).strip()
        if ep not in EPOCH_DETECTOR:
            raise ValidationError(f"stars.csv row {idx}: invalid epoch {ep!r}")
        star_id = _parse_strict_int(getattr(rec, "id"), "id", idx)
        ra = _parse_finite_float(getattr(rec, "ra"), "ra", idx)
        dec = _parse_finite_float(getattr(rec, "dec"), "dec", idx)
        if not (-90.0 <= dec <= 90.0):
            raise ValidationError(f"stars.csv row {idx}: dec out of [-90, 90]: {dec}")
        grouped[ep].append((star_id, ra, dec))

    out: dict[str, dict[str, np.ndarray]] = {}
    for ep, items in grouped.items():
        if items:
            out[ep] = {
                "id": np.array([x[0] for x in items], dtype=np.int64),
                "ra": np.array([x[1] for x in items], dtype=np.float64),
                "dec": np.array([x[2] for x in items], dtype=np.float64),
            }
    return out


def write_npz_atomic(path: Path, arrays: dict[str, np.ndarray]) -> None:
    """Write a compressed .npz atomically into path.parent."""
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", suffix=".npz", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as fh:
            np.savez_compressed(fh, **arrays)
        os.replace(tmp_name, path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def write_log_csv_atomic(path: Path, rows: list[dict[str, Any]]) -> None:
    """Write outputdir/log.csv atomically with exact column order."""
    df = pd.DataFrame(rows, columns=LOG_COLUMNS)
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", suffix=".csv", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            df.to_csv(fh, index=False)
        os.replace(tmp_name, path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def _clean_error(exc: BaseException) -> str:
    msg = f"{type(exc).__name__}: {exc}"
    return " ".join(msg.split())


def run(
    frame_csv: Path,
    stars_csv: Path,
    outputdir: Path,
    *,
    workers: int = MAX_WORKERS,
    max_gib: float = DEFAULT_MAX_GIB,
    opener: Any = None,
    max_file_bytes: int = MAX_FILE_BYTES,
    backoff_base: float = 1.0,
) -> int:
    """Stream all requested exposures concurrently and write cutouts plus log.csv."""
    if isinstance(workers, bool) or not (1 <= workers <= MAX_WORKERS):
        raise ValidationError(f"--workers must be in 1..{MAX_WORKERS}, got {workers}")
    if isinstance(max_gib, bool) or not (math.isfinite(max_gib) and 0 < max_gib <= MAX_GIB):
        raise ValidationError(
            f"--max-gib must be finite in (0, {MAX_GIB:g}], got {max_gib}"
        )
    if isinstance(max_file_bytes, bool) or not (1 <= max_file_bytes <= MAX_FILE_BYTES):
        raise ValidationError(
            f"max_file_bytes must be in 1..{MAX_FILE_BYTES}, got {max_file_bytes}"
        )

    frames = load_frames_csv(Path(frame_csv))
    stars_by_epoch = load_stars_csv(Path(stars_csv))
    for ep in sorted({f["epoch"] for f in frames}):
        if ep not in stars_by_epoch:
            raise ValidationError(f"stars.csv has no rows for requested epoch {ep!r}")

    out_path = Path(outputdir)
    out_path.mkdir(parents=True, exist_ok=True)
    budget = ByteBudget(int(max_gib * GIB))
    t0 = time.monotonic()

    def process_one(row: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        ep = row["epoch"]
        frame_i = row["i"]
        key = row["key"]
        t_val = row["t"]
        sha = ""
        nbytes = 0
        mjd_val = float("nan")
        try:
            url = validate_frozen_frame_row(ep, frame_i, key, t_val, row_idx=row["order"])
            buf = download_bytes(
                url,
                budget,
                opener=opener,
                max_file_bytes=max_file_bytes,
                max_attempts=MAX_ATTEMPTS,
                timeout=HTTP_TIMEOUT,
                backoff_base=backoff_base,
            )
            nbytes = len(buf)
            sha = hashlib.sha256(buf).hexdigest()
            arrays = extract_exposure_from_asdf(buf, stars_by_epoch[ep], t_val)
            del buf
            mjd_val = float(arrays["mjd"])
            npz_path = out_path / f"{ep}{frame_i:03d}.npz"
            write_npz_atomic(npz_path, arrays)
            del arrays
            return row["order"], {
                "epoch": ep,
                "i": frame_i,
                "key": key,
                "t": t_val,
                "mjd": mjd_val,
                "sha256": sha,
                "bytes": nbytes,
                "status": "ok",
                "error": "",
            }
        except Exception as exc:
            if isinstance(exc, TimeCheckError):
                mjd_val = exc.mjd
            return row["order"], {
                "epoch": ep,
                "i": frame_i,
                "key": key,
                "t": t_val,
                "mjd": mjd_val,
                "sha256": sha,
                "bytes": nbytes,
                "status": "error",
                "error": _clean_error(exc),
            }

    total = len(frames)
    results: list[dict[str, Any] | None] = [None] * total
    done = 0
    ok_count = 0
    err_count = 0

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(process_one, row) for row in frames]
        for fut in concurrent.futures.as_completed(futures):
            order_idx, rec = fut.result()
            results[order_idx] = rec
            done += 1
            if rec["status"] == "ok":
                ok_count += 1
            else:
                err_count += 1
            if done % 10 == 0 or done == total:
                elapsed = time.monotonic() - t0
                print(
                    f"progress {done}/{total} ok={ok_count} err={err_count} "
                    f"streamed={budget.used / GIB:.3f}GiB elapsed={elapsed:.1f}s",
                    flush=True,
                )

    ordered_rows = [r for r in results if r is not None]
    write_log_csv_atomic(out_path / "log.csv", ordered_rows)
    return 0 if err_count == 0 and ok_count == total else 1


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Stream frozen Roman Extra60 (Program 1006) L2 ASDF cutouts."
    )
    parser.add_argument("frame_csv", type=Path, help="Input frame.csv (frozen manifest or pilot subset)")
    parser.add_argument("stars_csv", type=Path, help="Input stars.csv (epoch,id,ra,dec)")
    parser.add_argument("outputdir", type=Path, help="Output directory for .npz files and log.csv")
    parser.add_argument(
        "--workers",
        type=int,
        default=MAX_WORKERS,
        help=f"Concurrent streaming workers (1..{MAX_WORKERS}, default {MAX_WORKERS})",
    )
    parser.add_argument(
        "--max-gib",
        type=float,
        default=DEFAULT_MAX_GIB,
        help=f"Shared download cap in GiB including retries (<= {MAX_GIB:g}, default {DEFAULT_MAX_GIB:g})",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        return run(
            args.frame_csv,
            args.stars_csv,
            args.outputdir,
            workers=args.workers,
            max_gib=args.max_gib,
        )
    except Exception as exc:
        print(f"ERROR: {_clean_error(exc)}", file=sys.stderr, flush=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
