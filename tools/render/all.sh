#!/bin/sh
# Full-quality renders. About half an hour on two CPU cores. Usage: all.sh <python-with-bpy> <out-dir>
set -e; cd "$(dirname "$0")"; mkdir -p "$2"
"$1" devices.py "$2" laptop server stack router phone chip
"$1" creatures.py "$2" magpie mole seal letters
"$1" scenes.py "$2" gauge gem gemoff salt icon floor magpie lattice noise signing assay migration hero
