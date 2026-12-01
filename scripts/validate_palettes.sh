#!/usr/bin/env bash
# Run the dataviz palette validator over every plotkit palette, light and dark.
# Needs Node >= 18 on PATH. Categorical checks exit 1 on a hard FAIL; the gray rows are
# expected to fail the chroma floor (gray is a neutral baseline role, not a series hue).
set -u
cd "$(dirname "$0")"
V=validate_palette.js
run() { echo; echo "### $1"; shift; node "$V" "$@" | sed -n '1,7p'; }

LS="#ffffff"   # light surface
DS="#12151d"   # dark surface

run "categorical, light"            "#4f46e5,#e8731c,#0f9d8a"           --mode light --surface "$LS" --pairs all
run "categorical, dark"             "#7c7ff5,#d97a26,#1fae96"           --mode dark  --surface "$DS" --pairs all
run "categorical + gray, light"     "#a1a1aa,#4f46e5,#e8731c,#0f9d8a"   --mode light --surface "$LS" --pairs all
run "categorical + gray, dark"      "#7d8193,#7c7ff5,#d97a26,#1fae96"   --mode dark  --surface "$DS" --pairs all
run "gray + blue (baseline pair), light" "#a1a1aa,#4f46e5"              --mode light --surface "$LS"
run "gray + blue (baseline pair), dark"  "#7d8193,#7c7ff5"              --mode dark  --surface "$DS"
run "sequential, light (full ramp)" "#eaedff,#c5cefd,#9eaafd,#7a84f8,#5c5ceb,#463bd1,#32299e" --ordinal --mode light --surface "$LS"
run "sequential, light (ordinal subset, steps 3-7)" "#9eaafd,#7a84f8,#5c5ceb,#463bd1,#32299e" --ordinal --mode light --surface "$LS"
run "sequential, dark (full ramp)"  "#1d2041,#2c306a,#3f439a,#5458c8,#6c74e7,#8c98f8,#b5bfff" --ordinal --mode dark --surface "$DS"
run "sequential, dark (ordinal subset, steps 3-7)" "#3f439a,#5458c8,#6c74e7,#8c98f8,#b5bfff" --ordinal --mode dark --surface "$DS"
run "diverging, light, orange arm"  "#f4c1a5,#ec915b,#d06205,#9b4806"   --ordinal --mode light --surface "$LS"
run "diverging, light, indigo arm"  "#c2cafc,#96a2fc,#6d74f5,#4d42e1"   --ordinal --mode light --surface "$LS"
run "diverging, dark, orange arm"   "#80421a,#b25d24,#e37c3a,#fca675"   --ordinal --mode dark  --surface "$DS"
run "diverging, dark, indigo arm"   "#4449a1,#6168d9,#818cf9,#adb8fe"   --ordinal --mode dark  --surface "$DS"
