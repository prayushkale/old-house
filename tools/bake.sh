#!/bin/bash
# full light bake:  tools/bake.sh [samples] [resolution]      (about 4 minutes at 256 1024 on an RTX 3060; the processor alone needs roughly 25 times as long, CPU=1 forces it)
# lm = lightmap of walls and floors, vl = light at the corners of small things, pv = light in the air of every room; sky, sun and lamps apart
set -eo pipefail; cd "$(dirname "$0")/.."; B=~/.cache/old-house/build; P=~/.cache/old-house/venv/bin/python; S=${1:-512}; R=${2:-1024}; V=$(( (S + 1) / 2 )); L=$B/bake.log
rm -f $B/lm_*.npy $B/vl_*.npy $B/pv_*.npy; M=(); for i in 0 1 2 3; do M+=(lm:sky:$i@$S lm:sun:$i@$S); done; M+=(lm:lamp:3@$S vl:sky@$V vl:sun@$V vl:lamp@$V vl:ao@64 pv:sky@$((V * 5)) pv:sun@$((V * 5)) pv:lamp@$V)
blender -b --factory-startup -P tools/build/facing.py -- $B 2>&1 | grep FACING
blender -b --factory-startup -P tools/build/bake.py -- $B $R "${M[@]}" > $L 2>&1 || { tail -20 $L; exit 1; }
grep -q '^total' $L || { echo 'the bake stopped early'; tail -20 $L; exit 1; }; [ $(ls $B/lm_s*.npy $B/lm_lamp*.npy $B/[vp][lv]_???.npy $B/[vp][lv]_lamp.npy $B/vl_ao.npy | wc -l) = 16 ] || { echo 'a pass is missing'; exit 1; }
grep -E '^(device|total)' $L; T=$SECONDS
$P tools/build/vmerge.py $B; $P tools/build/light.py $B public/assets; $P tools/build/export.py $B; node tools/build/pack.mjs $B public/assets; node tools/finish.mjs $B public/assets
echo "done, light $T s, all $SECONDS s"
