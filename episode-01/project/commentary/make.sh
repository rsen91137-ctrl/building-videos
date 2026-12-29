#!/bin/bash
# make.sh LANG [NAME]        one language, from the pictures to the finished film: res/NAME   (LANG = en or zh)
# make.sh base               the picture without captions: only when script.py ME/SHARE/FR or comp.py changed (about 4 minutes on 4 cores; one language after that: 3)
# after changing words only: make.sh en ; make.sh zh
cd "$(dirname "$0")/.." || exit 1; mkdir -p res work commentary/out; END=$(python3 -c "import sys;sys.path.insert(0,'commentary');from script import END;print(END)"); N=$(((END+243)/244))
piece(){ seq 0 $((N-1)) | xargs -P${JOBS:-4} -I{} sh -c "python3 commentary/render.py $1 \$(({}*244)) \$(({}*244+244)) {} || echo FAIL {}"; }
if [ "$1" = base ]; then python3 commentary/grab.py && piece base; exit; fi
L=${1:?en, zh or base}; O=res/${2:-commentary_$L.mp4}
[ -f commentary/out/base_00.mkv ] || { echo "first: commentary/make.sh base"; exit 1; }
LANG_=$L python3 commentary/snd.py > work/snd_$L.txt || exit 1
piece "cap $L"
for k in $(seq 0 $((N-1))); do printf "file '%s_%02d.mp4'\n" $L $k; done > commentary/out/$L.txt
ffmpeg -v error -y -f concat -safe 0 -i commentary/out/$L.txt -i commentary/film_$L.wav -c:v copy -af volume=-0.8dB,aresample=192000,alimiter=limit=0.68:attack=2:release=60:level=false,aresample=48000 -c:a aac -b:a 320k -movflags +faststart -shortest $O || exit 1
ffprobe -v error -show_entries stream=codec_type,nb_frames,duration,width,height,r_frame_rate -of csv=p=0 $O
ffmpeg -hide_banner -nostats -i $O -af ebur128=peak=true -vn -f null - 2>&1 | grep -E "I:|Peak:|LRA:" | tail -3
ffmpeg -hide_banner -nostats -i $O -vf "scale=480:-2,blackdetect=d=0.05:pix_th=0.06,freezedetect=n=0.0006:d=0.5" -an -f null - 2>&1 | grep -E "black_start|freeze_" | cut -c1-140
echo "$O"
