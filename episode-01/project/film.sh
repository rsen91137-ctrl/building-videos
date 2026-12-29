#!/bin/bash
# film.sh WIDTH HEIGHT SUFFIX WORLD...    films shots/cmd_WORLD SUFFIX.txt in the game, one world after another
#   film.sh 1920 1080 _f NW     the friend's three films of the commentary film
#   film.sh 960 720 _w NW       the two people in the corners
# needs the game in ./mc (see .claude/skills/build-showcase/references/engine.md) and the world in mc/game/saves/WORLD
D=$(cd "$(dirname "$0")" && pwd); export CAVE_HOME=$D; T=$D/../../toolkit/tools; W=$1; H=$2; X=$3; shift 3; mkdir -p $D/work
[ -d $D/mc ] || { echo "no game here: put it (or a link to it) at $D/mc"; exit 1; }
for w in "$@"; do
  CAVE_WORLD=$w bash $T/start.sh $W $H || exit 1
  cp $D/shots/cmd_$w$X.txt $D/shots/c.tmp && mv $D/shots/c.tmp $D/shots/cmd.txt
  while pgrep -f KnotClient >/dev/null; do sleep 2; done                    # the last command of every list is quit
  echo "== $w"; grep -E "ERR|recorded" $D/shots/log.txt; sleep 2
done; echo ALLDONE
