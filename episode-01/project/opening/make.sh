#!/bin/bash
# make.sh LANG [NAME]             the whole opening in one language (en | zh): res/NAME
# BLANK=1 opening/make.sh zh      the same without any words, for writing own ones
cd "$(dirname "$0")/.." || exit 1; mkdir -p res work; L=${1:?en or zh}; X=$L${BLANK:+_blank}; O=res/${2:-opening_$X.mp4}; export LANG_=$L
[ -d opening/hut ] || python3 opening/open2.py grab
N=$(python3 opening/open2.py info | awk '{print $2}'); rm -rf opening/o2_$X
NP=${JOBS:-3} python3 opening/open2.py 0 $N 1 && python3 opening/snd2.py > work/snd2_$X.txt || exit 1
ffmpeg -v error -y -framerate 30 -i opening/o2_$X/%05d.png -i opening/open2_$X.wav -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -vf "scale=out_color_matrix=bt709:out_range=tv" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af aresample=192000,alimiter=limit=0.8:attack=2:release=60:level=false,aresample=48000 -c:a aac -b:a 256k -movflags +faststart -shortest $O
ffprobe -v error -show_entries stream=codec_type,nb_frames,duration,width,height -of csv=p=0 $O; echo "$O"
