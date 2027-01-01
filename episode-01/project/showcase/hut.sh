#!/bin/bash
# my own cave, for his cinema screen: walking in, then the dinner ; real speed
cd "$(dirname "$0")"; mkdir -p hut; I=../../ME_cave_hut_1080p_no_music.mp4
ffmpeg -v error -y -ss 137.4 -t 2.7 -i $I -ss 126.2 -t 5 -i $I -filter_complex "[0:v]fps=30[a];[1:v]fps=30[b];[a][b]concat=n=2:v=1" -q:v 2 hut/%03d.jpg; ls hut | wc -l
