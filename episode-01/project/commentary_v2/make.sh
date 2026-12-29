#!/bin/bash
# make.sh [NAME]       the English film from the pictures to res/NAME. Pieces that exist in out/ are kept: `rm -r commentary_v2/out` after a change of the picture, only the touched ones after changing a line.
# before the first run: motion.py, pace.py (which frames of the recording are shown; run it again after a change of script.py), perf.py + ../film.sh 960 720 _w2 NW (the two people), ../film.sh 1920 1080 _f2 NW and _h2 (the friend's films), films_jpg.py
cd "$(dirname "$0")" || exit 1; mkdir -p ../res ../work out; L=120; END=$(python3 -c "from script import END;print(END)"); N=$(((END+L-1)/L))
seq 0 $((N-1)) | while read k; do f=$(printf out/%03d.mp4 $k); [ -f $f ] || echo $k; done | xargs -P${JOBS:-4} -I{} sh -c "python3 render.py \$(({}*$L)) \$(({}*$L+$L)) {} || echo FAIL {}"
[ "$1" = pieces ] && exit
O=../res/${1:-commentary_en_v3.mp4}; python3 snd.py > ../work/snd_v3.txt || exit 1
for k in $(seq 0 $((N-1))); do printf "file '%03d.mp4'\n" $k; done > out/list.txt
ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -i film.wav -c:v copy -af volume=-0.8dB,aresample=192000,alimiter=limit=0.68:attack=2:release=60:level=false,aresample=48000 -c:a aac -b:a 320k -movflags +faststart -shortest $O || exit 1
ffprobe -v error -show_entries stream=codec_type,nb_frames,duration,width,height,r_frame_rate -of csv=p=0 $O; echo "$O"
