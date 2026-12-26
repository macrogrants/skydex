#!/bin/bash
# chain_stack.sh <tag or -> <i of 2>: singles, median, cosmic-ray masks, final stack; worker 0 also does the joint steps
cd "$(dirname "$0")/.."; P=env/bin/python; t=$1; [ "$t" = - ] && t=""; i=$2; A=work/align_final.json; f=work/flag$t
while [ ! -e work/align_final.ok ]; do sleep 3; done
[ "$t" = inj ] && { $P -I scripts/prep.py $PWD/scripts inj $($P -c "import json;print(*list(json.load(open('$A')))[$i::2])") || exit 1; }
$P scripts/stack.py single "$t" $A $i 2 || exit 1; touch $f.s$i
if [ $i = 0 ]; then while [ ! -e $f.s1 ]; do sleep 3; done; $P scripts/stack.py median "$t" $A || exit 1; touch $f.m; else while [ ! -e $f.m ]; do sleep 3; done; fi
$P scripts/stack.py crmask "$t" $A $i 2 || exit 1; touch $f.c$i
if [ $i = 0 ]; then while [ ! -e $f.c1 ]; do sleep 3; done; $P scripts/stack.py final "$t" $A && $P scripts/new.py $t; fi
