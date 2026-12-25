#!/bin/bash
# The ingest commands for the six tracks from incompetech.com (Kevin MacLeod, CC-BY 4.0), saved as
# "<title>.mp3" in $1. `--len` is the loop length: measured so that the bars line up at the seam.
set -e
D=${1:?"usage: ingest-incompetech.sh <folder with the saved mp3 files>"}
I() {
  node "$(dirname "$0")/ingest.mjs" "$D/$1.mp3" "$2" --len "$3" \
    --author "Kevin MacLeod (incompetech.com)" --title "$1" --licence "CC-BY 4.0" \
    --url "https://incompetech.com/music/royalty-free/mp3-royaltyfree/${1// /%20}.mp3"
}
I "Night Cave" mines 100.19
I "Thatched Villagers" festival 102.12
I "Enchanted Valley" night-market 86.15
I "Midnight Tale" heart-event 104.37
I "Canon in D for Two Renaissance Harps" wedding 143.29
I "Morning" fishing 125.78
