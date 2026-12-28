#!/bin/bash
S=${CAVE_HOME:-$(cd "$(dirname "$0")/.." && pwd)}; cd $S/mc/game; unset JAVA_TOOL_OPTIONS _JAVA_OPTIONS
W=${1:-1280};H=${2:-720}
export XDG_RUNTIME_DIR=/tmp/xdgrt SDL_VIDEO_DRIVER=x11 SDL_VIDEO_FORCE_EGL=1 LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=llvmpipe
exec xvfb-run -a -s "-screen 0 ${W}x${H}x24 +extension GLX" ../jdk25/bin/java -Xmx5G -XX:+UseG1GC --enable-native-access=ALL-UNNAMED --add-exports java.base/jdk.internal.misc=ALL-UNNAMED -Dshotcam.dir=$S/shots -Dfabric.gameJarPath=$S/mc/client.jar -cp "$(cat ../cp.txt):$S/mc/client.jar" net.fabricmc.loader.impl.launch.knot.KnotClient --username Player --version 26.3 --gameDir . --assetsDir ../assets --assetIndex 34 --uuid 00000000000000000000000000000001 --accessToken 0 --versionType release --width $W --height $H --quickPlaySingleplayer ${CAVE_WORLD:-NW}
