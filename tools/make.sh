#!/bin/sh
# geometry -> packed assets:  tools/make.sh [module ...]
set -e; cd "$(dirname "$0")/.."; P=~/.cache/old-house/venv/bin/python; B=~/.cache/old-house/build
$P tools/build/build.py $B "$@"; $P tools/build/export.py $B; node tools/build/pack.mjs $B public/assets; node tools/finish.mjs $B public/assets
