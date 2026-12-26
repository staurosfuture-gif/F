#!/bin/sh
cd "$(dirname "$0")"; rm -f scenes/*.mp4 scenes/done
printf '%s\n' s9 s5 s3 s6 s2 s10 s1 s12 s8 s11 s7 s13 s4 | xargs -P 2 -I{} node render.js {} && touch scenes/done
