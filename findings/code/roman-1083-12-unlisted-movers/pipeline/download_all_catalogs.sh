#!/bin/bash
# Phase 2: all pass-01 detector catalogs (2,160 files, ~7.8 GB) into /var/tmp
A=/var/tmp/roman-s3-big/venv/bin/aws
$A s3 cp --no-sign-request --recursive s3://stpubdata/roman/public/1083/L4/ /var/tmp/roman-s3-big/data/L4/ --exclude '*' --include 'r010830100[123]001001001_*_cat.parquet' --only-show-errors
echo DONE
