#!/bin/sh
# ./upload.sh            -> aufs Badge (USB-Datenkabel)
# ./upload.sh --preview  -> nur Vorschau als Text, schreibt nichts
# NICK="dein name" ./upload.sh  -> Nickname im ersten Slot
cd "$(dirname "$0")" || exit 1
# -w 48: dieses Badge (CH583) liest Animationen in 48er Bildern; mit 44 wandern sie nach links.
# Slots:   1 Hallo  2 Rakete 3 Life 4 Matrix 5 Monster 6 Excellent 7 Creatures 8 Hex
exec .venv/bin/python vendor/badge/led-badge-11x44.py "$@" \
  -m 6,5,5,5,5,0,0,8 \
  -s 4,5,4,6,3,6,6,4 \
  -w 48 \
  -b 0,0,0,0,0,0,0,0 \
  -a 0,0,0,0,0,1,0,0 \
  "HELLO 40C3${NICK:+ $NICK}" \
  gfx/rocket.gif gfx/life.gif gfx/matrix.gif gfx/monster.gif \
  "BE EXCELLENT TO EACH OTHER" \
  "ALL CREATURES WELCOME :HEART:" \
  gfx/hex.png
