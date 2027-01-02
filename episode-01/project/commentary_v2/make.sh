#!/bin/bash
# make.sh [NAME]       the English film from the pictures to res/NAME. Pieces that exist in out/ are kept: `rm -r commentary_v2/out` after a change of the picture, only the touched ones after changing a line.
# with voices: python3 ../tour/voices.py me act2 ; python3 dub.py ; GAIN=1.4 DUB=1 OUT=out_dub ./make.sh NAME (pieces of their own: the captions last as long as the sentences)
# before the first run: motion.py (only for the sound of the steps), calm.py, perf.py + ../film.sh 960 720 _w2 NW (the two people), ../film.sh 1920 1080 _f2 NW, _h2 NW, _i NW, _o TV (the friend's films and the cutaways), films_jpg.py, nosub.py (takes the game's Chinese writing out)
cd "$(dirname "$0")" || exit 1; T=${OUT:-out}; mkdir -p ../res ../work $T; L=120; END=$(python3 -c "from script import END;print(END)"); N=$(((END+L-1)/L))
seq 0 $((N-1)) | while read k; do f=$(printf $T/%03d.mp4 $k); [ -f $f ] || echo $k; done | xargs -P${JOBS:-4} -I{} sh -c "python3 render.py \$(({}*$L)) \$(({}*$L+$L)) {} || echo FAIL {}"
[ "$1" = pieces ] && exit
O=../res/${1:-me_vs_friend_commentary_en_v4.mp4}; python3 snd.py > ../work/snd_v4.txt || exit 1
for k in $(seq 0 $((N-1))); do printf "file '%03d.mp4'\n" $k; done > $T/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $T/list.txt -i film.wav -c:v copy -af volume=${GAIN:--0.8}dB,aresample=192000,alimiter=limit=0.68:attack=2:release=60:level=false,aresample=48000 -c:a aac -b:a 320k -movflags +faststart -shortest $O || exit 1
ffprobe -v error -show_entries stream=codec_type,nb_frames,duration,width,height,r_frame_rate -of csv=p=0 $O; echo "$O"
