#!/bin/sh
cd "$(dirname "$0")"; rm -f scenes/*.mp4 scenes/done
printf '%s\n' s1 s10 s9 s7 s3 s5 s8 s2 s6 s4 s11 s8b | xargs -P 2 -I{} node render.js {} && touch scenes/done
