#!/bin/bash
# compile mod/src and install it as mc/game/mods/shotcam.jar ; restart the client afterwards
S=${CAVE_HOME:-$(cd "$(dirname "$0")/.." && pwd)}; M=$(cd "$(dirname "$0")/.." && pwd)/mod; O=$(mktemp -d); unset JAVA_TOOL_OPTIONS _JAVA_OPTIONS
$S/mc/jdk25/bin/javac -encoding UTF-8 -proc:none --release 21 -nowarn -cp "$(cat $S/mc/cp.txt):$S/mc/client.jar" -d $O $(find $M/src -name '*.java') || exit 1
cp $M/resources/* $O/ && $S/mc/jdk25/bin/jar cf $O.jar -C $O . && mv $O.jar $S/mc/game/mods/shotcam.jar && echo "installed $S/mc/game/mods/shotcam.jar"; rm -rf $O
