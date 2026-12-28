#!/bin/bash
# Part A, 25 s, 1920x1080: left = player's own timelapse (placeholder until it exists), right = the friend building
S=${CAVE_HOME:-$(cd "$(dirname "$0")/.." && pwd)}; E=$S/edit; R=$S/shots; X="-c:v libx264 -crf 17 -preset fast -pix_fmt yuv420p -r 24"; B="eq=gamma=1.22:contrast=1.05:saturation=1.08"
for a in split_rest:h1 split_liv:h2; do ffmpeg -v error -y -framerate 24 -i $R/${a%%:*}/%05d.png -vf "$B" -frames:v 300 $X $E/${a##*:}.mp4 & done; wait
printf 'file %s\n' $E/h1.mp4 $E/h2.mp4 > $E/half.txt; ffmpeg -v error -y -f concat -safe 0 -i $E/half.txt -c copy -movflags +faststart $E/friend_half_960x1080.mp4
L="-loop 1 -framerate 24 -t 25 -i $E/hd/left.png"; [ -n "$1" ] && L="-i $1"
ffmpeg -v error -y $L -i $E/friend_half_960x1080.mp4 -loop 1 -framerate 24 -t 25 -i $E/hd/split.png -loop 1 -framerate 24 -t 25 -i $E/hd/s1.png -filter_complex "[0]scale=960:1080:force_original_aspect_ratio=increase,crop=960:1080,fps=24[l];[l][1]hstack[b];[b][2]overlay[c];[c][3]overlay=enable='between(t,19.5,24.4)'[v]" -map "[v]" -frames:v 600 $X -movflags +faststart $E/A_build_split_1080p.mp4
