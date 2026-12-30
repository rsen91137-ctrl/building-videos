#!/bin/bash
# second cut of the English opening, whole: bash opening/make3.sh [NAME]   (~1 min on 4 cores) -> res/NAME.mp4
set -e;cd "$(dirname "$0")/..";export LANG_=en;NAME=${1:-opening_en_v2};T=opening/o3;mkdir -p $T res;[ -d opening/fpx ]||python3 opening/open1.py grab;[ -f opening/hut3/080.png ]||python3 opening/open3.py grab
python3 opening/snd3.py
E=$(python3 -c "import sys;sys.path.insert(0,'opening');import open3;print(open3.END)");Q=$(((E+3)/4));P=()
for k in 0 1 2 3;do python3 opening/open3.py $((k*Q)) $(((k+1)*Q)) | ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1920x1080 -r 30 -i - -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -crf 16 -threads 1 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv $T/$k.mp4 & P+=($!);done
for p in ${P[@]};do wait $p;done
for k in 0 1 2 3;do echo "file '$k.mp4'";done > $T/list.txt
ffmpeg -v error -y -f concat -i $T/list.txt -i opening/open3.wav -map 0:v -map 1:a -c:v copy -af volume=1dB,aresample=192000,alimiter=limit=0.7:attack=2:release=60:level=false,aresample=48000 -c:a aac -b:a 320k -shortest -movflags +faststart res/$NAME.mp4
ffprobe -v error -show_entries format=duration,size -of csv=p=0 res/$NAME.mp4
