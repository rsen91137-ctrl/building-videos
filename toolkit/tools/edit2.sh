#!/bin/bash
# 25 s split screen, a beat of black, then slow full-screen rooms
S=${CAVE_HOME:-$(cd "$(dirname "$0")/.." && pwd)}; E=$S/edit; R=$S/shots; G="eq=gamma=1.12:contrast=1.03:saturation=1.05"
X="-c:v libx264 -crf 17 -preset fast -pix_fmt yuv420p -r 24"; B="eq=gamma=1.22:contrast=1.05:saturation=1.08"
# full-size right half for the final 1080p edit
cat > $E/half.txt <<L
file $E/h1.mp4
file $E/h2.mp4
L
for a in split_rest:h1 split_liv:h2; do ffmpeg -v error -y -framerate 24 -i $R/${a%%:*}/%05d.png -vf "$B" -frames:v 300 $X $E/${a##*:}.mp4 & done; wait
ffmpeg -v error -y -f concat -safe 0 -i $E/half.txt -c copy -movflags +faststart $E/friend_half_960x1080.mp4
ffmpeg -v error -y -loop 1 -framerate 24 -t 25 -i $E/left.png -i $E/friend_half_960x1080.mp4 -loop 1 -framerate 24 -t 25 -i $E/split.png -loop 1 -framerate 24 -t 25 -i $E/s1.png -filter_complex "[1]scale=640:720:flags=lanczos[r];[0][r]hstack[b];[b][2]overlay[c];[c][3]overlay=enable='between(t,19.5,24.4)'[v]" -map "[v]" -frames:v 600 $X $E/p0.mp4 &
ffmpeg -v error -y -f lavfi -i color=black:s=1280x720:r=24:d=0.5 $X $E/p1.mp4 &
n=2; for c in rest_wide2:l_rest rest_side: liv_wide2:l_liv liv_fire::rev mic_wide:l_mic mic_tree:; do IFS=: read k t rv <<< "$c"; V="$G"; [ -n "$rv" ] && V="reverse,$G"
 if [ -n "$t" ]; then ffmpeg -v error -y -framerate 24 -i $R/$k/%05d.png -loop 1 -framerate 24 -t 5 -i $E/$t.png -filter_complex "[0]$G[a];[1]fade=in:st=0.4:d=0.4:alpha=1,fade=out:st=3.4:d=0.4:alpha=1[l];[a][l]overlay[v]" -map "[v]" -frames:v 120 $X $E/p$n.mp4 &
 else ffmpeg -v error -y -framerate 24 -i $R/$k/%05d.png -vf "$V" -frames:v 120 $X $E/p$n.mp4 & fi; n=$((n+1)); done; wait
cd $E; for i in 0 1 2 3 4 5 6 7; do echo "file p$i.mp4"; done > list.txt
ffmpeg -v error -y -f concat -safe 0 -i list.txt -c copy -movflags +faststart sample.mp4 && ffprobe -v error -show_entries format=duration,size -of csv=p=0 sample.mp4
