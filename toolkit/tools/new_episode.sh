#!/bin/bash
# new_episode.sh 02 [FROM]     starts episode-02/project from the commentary project of episode FROM (01): same folders, same code; letters, textures, sounds, the tune's functions and the game are shared by links
# next: rec_prepare.py RECORDING episode-02/project ; then .claude/skills/gameplay-recording-edit/references/new-episode.md
R=$(cd "$(dirname "$0")/../.." && pwd); N=${1:?number of the new episode, two digits}; F=${2:-01}; A=$R/episode-$F/project; B=$R/episode-$N/project
[ -d "$A/commentary_v2" ] || { echo "no $A/commentary_v2"; exit 1; }
[ -e "$B/commentary_v2" ] && { echo "$B/commentary_v2 is there already: nothing touched"; exit 1; }
mkdir -p "$B"/{commentary_v2/data,inserts,shots,work,res} || exit 1
cp "$A"/commentary_v2/*.py "$A"/commentary_v2/make.sh "$B/commentary_v2/"; cp "$A"/inserts/*.py "$B/inserts/"; cp "$A/film.sh" "$A/.gitignore" "$B/"; echo '{}' > "$B/commentary_v2/data/tag.json"
ln -s "../../episode-$F/project/opening" "$B/opening"; ln -s "../../../episode-$F/project/commentary_v2/tex" "$B/commentary_v2/tex"; [ -e "$A/mc" ] && ln -s "../../episode-$F/project/mc" "$B/mc"
[ -e "$A/opening/tex/ascii.png" ] || echo "first run: python3 episode-$F/project/setup.py assets"
echo "$B"
