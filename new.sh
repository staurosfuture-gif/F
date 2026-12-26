#!/bin/bash
# bash new.sh NN : starts the folder videoNN next to the others, with the working files of the Ferrari film as a base to rewrite
set -e; cd "${2:-/home/claude}"; D=video$1; [ -e $D ] && { echo "$D exists"; exit 1; }; mkdir -p $D/{audio,scenes,stills,out}; cp video2/{tts.py,align.py,mix.py,film.js,render.js,renderall.sh,stills.js,thumb.js} $D/; ln -s ../video/node_modules $D/node_modules; echo $D
