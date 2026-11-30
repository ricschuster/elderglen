#!/bin/sh
# Compose the spring ground pieces from swatch, mask sheet and stamp list, then the dual
# grid preview (note 116 step 4). Run from art-source/ after editing a mask or a list.
set -e
T=terrain
px() { python3 tools/px.py "$@"; }
px compose $T/grass-spring-swatch.png $T/grass-spring-mask.png $T/grass-spring.png \
  --stamps $T/grass-spring-stamps.list --shade-out $T/grass-shade-spring.png
px compose $T/path-spring-swatch.png $T/path-spring-mask.png $T/path-spring.png \
  --stamps $T/path-spring-stamps.list
px compose $T/tilled-spring-swatch.png $T/tilled-spring-mask.png $T/tilled-spring.png \
  --stamps $T/tilled-spring-stamps.list
px compose $T/earth-spring-swatch.png $T/earth-spring-mask.png $T/earth-spring.png
# Water: the bank, ink, foam and shelf are painted in the mask (literal ramps, note 116).
px compose $T/water-spring-swatch.png $T/water-spring-mask.png $T/water-spring.png \
  --stamps $T/water-spring-stamps.list --literal water,stone,dirt,earth
px dualgrid $T/preview-map.txt $T/preview-4x.png --sheet earth=$T/earth-spring.png \
  --sheet path=$T/path-spring.png --sheet tilled=$T/tilled-spring.png \
  --sheet wet=$T/tilled-spring.png --sheet water=$T/water-spring.png \
  --sheet grass=$T/grass-spring.png \
  --shade grass=$T/grass-shade-spring.png
