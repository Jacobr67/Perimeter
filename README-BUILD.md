Building Perimeter 0.6.2 (public 1.11 and Steam 1.11d beta).

Use EdenModLoader 0.9.6 or newer as `LOADER_JAR`. Public sources are in `src/`; beta sources are in `beta/src/`.

# Building Perimeter 0.6.2

## Requirements

- **Python 3** with **numpy** (for the model generator and the optional siren generator)
- **JDK 17 or newer** (`javac`, `jar`, `java`)
- **EdenModLoader 0.7.2 or newer** (`LOADER_JAR`)
- A **local copy of the game's jar** (`GAME_JAR`, usually `AlchemistPG.jar` in the game folder)

Do not copy the game jar into this repository and do not redistribute it. Official ASM 9.7.1 jars (BSD-3-Clause) used only at build time are in `tools/lib/` (checksums in `tools/lib/SHA256SUMS`).

## Build

```
GAME_JAR=/path/to/AlchemistPG.jar LOADER_JAR=/path/to/EdenModLoader.jar ./build.sh
```

The script:

1. Generates the 240 original `.model` files into `pkg/EdenMods/mods/perimeter/data/models/`
2. Writes descriptors, colliders, `menu.json` and `mod.json`
3. Copies the two editable-sign descriptors and `sounds/siren.ogg`
4. Runs `Unclash` on a private copy of the game jar so `javac` can compile (a few of the game's class names clash with package names)
5. Compiles `src/` against that copy plus EdenModLoader.jar
6. Maps the compiled names back (`Unclash --back`) and writes `pkg/EdenMods/mods/perimeter/perimeter.jar`
7. Deletes the private unclashed game jar

The playable layout is `pkg/EdenMods/mods/perimeter/`. Zip the `EdenMods` folder (from inside `pkg/`) to install: unzip to `C:\`.

`mod.json` sets `"minLoaderVersion": "0.7.2"` (informational) and `"loaderApi": 2`. Piece IDs use the loader's stable formula; do not rename the sign descriptor files (`sign_large-kwjtja`, `sign_huge-iytbmt`) or saved signs will break.

## Regenerating the siren

`sound/siren.ogg` is already in the tree. To rebuild it from `sound/gen_siren.py` you need Python, numpy, and a way to encode Ogg Vorbis (the script writes a WAV first).

## What is not in this repository

- The game's jar, textures, sounds or other assets
- EdenModLoader itself (see the EdenModLoader repository)
- Prebuilt `perimeter.jar` (build it, or use the Nexus release zip)
