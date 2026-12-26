#!/bin/sh
cd "$(dirname "$0")"; rm -f scenes/*.mp4 scenes/done
printf "%s\n" s5 s7 s6 s2 s3 s1 s10 s9 s4 s8 | xargs -P 2 -I{} node render.js {} && touch scenes/done
