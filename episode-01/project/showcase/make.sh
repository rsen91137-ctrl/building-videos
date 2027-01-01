#!/bin/bash
# compose the filmed showcase: make.sh H OUT.mp4 [crf]   (MUSIC=/path/haggstrom.ogg, without it: no music ; CAVE_WORK = the scanned world)
H=$1;O=$2;Q=${3:-17};cd "$(dirname "$0")";D=out_$H;rm -rf $D;mkdir -p $D
python3 cut.py render $H $D || exit 1
ffmpeg -v error -y -f concat -safe 0 -i $D/l.txt -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset ${P:-medium} -crf $Q -colorspace bt709 -color_primaries bt709 -color_trc bt709 -r 30 $D/video.mp4 || exit 1
python3 snd.py $D/mix.wav $([ -z "$MUSIC" ] && echo --no-music) || exit 1
L=$(ffmpeg -hide_banner -i $D/mix.wav -af ebur128 -f null - 2>&1 | awk '/I:/{v=$2} END{print v}')
G=$(python3 -c "print(round(${LUFS:--15}-($L),2))")
ffmpeg -v error -y -i $D/video.mp4 -i $D/mix.wav -c:v copy -af "volume=${G}dB,aresample=192000,alimiter=limit=0.7:attack=2:release=60:level=false,aresample=48000" -c:a aac -b:a 256k -movflags +faststart -shortest "$O"
echo "loudness $L, gain $G dB"; ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$O"
