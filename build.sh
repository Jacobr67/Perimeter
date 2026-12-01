#!/bin/sh
# Builds Perimeter 0.6.2 (models, descriptors, menu, jar).
# Required:
#   - Python 3 with numpy
#   - JDK 17+ (javac, jar, java)
#   - GAME_JAR  = a local copy of the game's jar (do not redistribute it)
#   - LOADER_JAR = EdenModLoader.jar 0.7.2 or newer
# Usage:
#   GAME_JAR=/path/to/AlchemistPG.jar LOADER_JAR=/path/to/EdenModLoader.jar ./build.sh
set -e
cd "$(dirname "$0")"

if [ -z "$GAME_JAR" ] || [ ! -f "$GAME_JAR" ]; then
  echo "Set GAME_JAR to your local game jar (not included, do not redistribute)." >&2
  exit 1
fi
if [ -z "$LOADER_JAR" ] || [ ! -f "$LOADER_JAR" ]; then
  echo "Set LOADER_JAR to EdenModLoader.jar 0.7.2 or newer." >&2
  exit 1
fi
if ! command -v python3 >/dev/null; then echo "Python 3 is required." >&2; exit 1; fi
if ! command -v javac >/dev/null; then echo "JDK 17 or newer is required." >&2; exit 1; fi

PKG=pkg/EdenMods/mods/perimeter
mkdir -p "$PKG/data/models" "$PKG/data/descriptors" "$PKG/sounds" build/tools build/game build-classes

echo "Generating models..."
python3 models/gen_perimeter.py "$PKG/data/models" >/dev/null
echo "Generating descriptors, menu and mod.json..."
python3 tools/gen_data.py >/dev/null
cp README-Perimeter.txt CREDITS-LICENSE.txt "$PKG/"

LIB=tools/lib
javac --release 17 -encoding UTF-8 -cp "$LIB/asm-9.7.1.jar:$LIB/asm-commons-9.7.1.jar:$LIB/asm-tree-9.7.1.jar" -d build/tools tools/Unclash.java
# Rename a few clashing class names so javac can compile against the game jar. Keep the result private.
java -cp "build/tools:$LIB/asm-9.7.1.jar:$LIB/asm-commons-9.7.1.jar:$LIB/asm-tree-9.7.1.jar" \
  Unclash "$GAME_JAR" build/game/game-unclashed.jar

javac --release 17 -encoding UTF-8 -nowarn -d build-classes \
  -cp "build/game/game-unclashed.jar:$LOADER_JAR" \
  $(find src -name '*.java')

java -cp "build/tools:$LIB/asm-9.7.1.jar:$LIB/asm-commons-9.7.1.jar:$LIB/asm-tree-9.7.1.jar" \
  Unclash --back build-classes

rm -f "$PKG/perimeter.jar"
jar --create --file "$PKG/perimeter.jar" -C build-classes .
echo "Built $PKG/perimeter.jar"
# Do not leave the unclashed game jar behind
rm -f build/game/game-unclashed.jar
