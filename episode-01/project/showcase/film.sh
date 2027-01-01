#!/bin/bash
# film.sh W H LIST [WORLD]   films showcase/LIST.txt in the game ; every finished take is packed to showcase/takes_H/NAME.mp4 and its single pictures are deleted, so that the disk never fills up
D=$(cd "$(dirname "$0")/.." && pwd);export CAVE_HOME=$D CAVE_WORLD=${4:-NW};W=$1;H=$2;L=$3;T=$D/../../toolkit/tools;O=$D/showcase/takes_$H;mkdir -p $O $D/work
bash $T/start.sh $W $H || exit 1
cp $D/showcase/$L.txt $D/shots/c.tmp && mv $D/shots/c.tmp $D/shots/cmd.txt
pack(){ for n in $(grep -o "recorded [^ ]*" $D/shots/log.txt 2>/dev/null|cut -d' ' -f2);do d=$D/shots/$n;[ -d $d ]||continue
  nice ffmpeg -v error -y -framerate ${R:-30} -i $d/%05d.png -c:v libx264 -preset fast -crf 11 -pix_fmt yuv444p -threads 2 $O/$n.tmp.mp4 && mv $O/$n.tmp.mp4 $O/$n.mp4 && rm -rf $d && echo "$(date +%T) $n $(du -h $O/$n.mp4|cut -f1)";done; }
while pgrep -f KnotClient >/dev/null;do pack;sleep 3;done;pack;grep ERR $D/shots/log.txt;echo ALLDONE
