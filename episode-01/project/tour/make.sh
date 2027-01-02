#!/bin/bash
# make.sh [NAME]   act 4 from TOUR (the recording) to ../res/NAME.  WIDTH=960 CRF=26 : a quick one to look at.  Pieces in out_$WIDTH/ are kept: delete the folder after a change of the cut
cd "$(dirname "$0")" || exit 1; : "${TOUR:?the recording}"; export TOUR WIDTH=${WIDTH:-1920} CRF=${CRF:-18} PRESET=${PRESET:-medium}; T=out_$WIDTH; mkdir -p $T ../res; L=150; N=$(python3 film.py n); K=$(((N+L-1)/L))
seq 0 $((K-1)) | while read k; do f=$(printf $T/%03d.mp4 $k); [ -f $f ] || echo $k; done | xargs -P${JOBS:-3} -I{} sh -c 'f=$(printf '$T'/%03d.mp4 {}); python3 film.py $(({}*'$L')) $(({}*'$L'+'$L')) $f || echo FAIL {}'
[ "$1" = pieces ] && exit
python3 sound.py $T/film.wav || exit 1; for k in $(seq 0 $((K-1))); do printf "file '%03d.mp4'\n" $k; done > $T/list.txt; O=../res/${1:-tour_en.mp4}
ffmpeg -v error -y -f concat -safe 0 -i $T/list.txt -i $T/film.wav -c:v copy -af aresample=192000,alimiter=limit=0.68:attack=2:release=60:level=false,aresample=48000 -c:a aac -b:a 320k -movflags +faststart -shortest $O || exit 1
ffprobe -v error -show_entries stream=codec_type,nb_frames,duration,width,height,r_frame_rate -of csv=p=0 $O; echo "$O"
