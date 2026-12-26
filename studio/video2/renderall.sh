#!/bin/sh
cd "$(dirname "$0")"; rm -f scenes/*.mp4 scenes/done
printf "%s\n" s2 s8 s4 s6 s9 s5 s1 s11 s10 s7 s3 s12 | xargs -P 2 -I{} node render.js {} && touch scenes/done
