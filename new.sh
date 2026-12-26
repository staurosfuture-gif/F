#!/bin/bash
# bash new.sh NN : starts the folder videoNN next to the others, with the tools of film 04 and the scene file of the Ferrari film as a base to rewrite
set -e; cd "${2:-/home/claude}"; D=video$1; [ -e $D ] && { echo "$D exists"; exit 1; }; mkdir -p $D/{audio,scenes,stills,out}; cp video04/{tts.py,align.py,mix.py,render.js,renderall.sh,stills.js,full.js,strip.js} $D/; cp video2/{film.js,thumb.js} $D/; ln -s ../video/node_modules $D/node_modules; echo $D
