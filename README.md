# Perimeter

Fences, gates and checkpoints for a Java/libGDX survival/building game, as a mod for [EdenModLoader](https://github.com/Jacobr67/EdenModLoader) **0.9.6** or newer (the mod itself needs loader API 2 / 0.7.2+ so the model buffer is large enough).

**Version 0.6.2**, with a matching 0.6.2-1.11d build for the Steam beta. 165 pieces in their own Perimeter tab of the build menu. Fences are placed like conveyors (click start, click end, 15° snap). Gates, doors and barriers open; control panels and card readers can be linked; lights work; the searchlight sweeps; the siren has its own sound.

Singleplayer only. Normal build costs, taken from comparable game pieces.

## If you just want to play

Built release zips can be added on GitHub later. After building (see below):

1. Close the game.
2. Copy the public `perimeter` folder into `C:\EdenMods\mods\` for the regular 1.11 game.
3. Copy the beta `perimeter` folder into `C:\EdenMods [BETA]\mods\` for the Steam 1.11d beta.
4. Start the game with EdenModLoader 0.9.6 or newer and press F8 to confirm Perimeter is listed and on.

See [README-Perimeter.txt](README-Perimeter.txt) for the piece list.

## This repository

Source for the models, descriptors, siren sound, menu and Java code. Public source is in `src/`; the 1.11d beta source (updated game-class letters) is in `beta/src/`. See [README-BUILD.md](README-BUILD.md) for how to build it. You need a local copy of the game's jar and of EdenModLoader.jar; neither is included here.

## License

See [LICENSE](LICENSE) and [CREDITS-LICENSE.txt](CREDITS-LICENSE.txt). All rights reserved unless stated otherwise. All models are original. The siren sound is synthesized from scratch (no recordings or samples). No game files are included.

Unofficial community project for Eden Crafters. Not affiliated with, endorsed by or supported by Osaris Games. All game content and trademarks belong to Osaris Games.
