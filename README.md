# Initial D: Special Stage Recomp

Early research into a static recompilation of *Initial D: Special Stage* (SEGA, PlayStation 2, Japan, `SLPM-65268`). There is no playable build. See the [development status](docs/STATUS.md).

You need your own disc. This repository holds no game code, artwork, sound or BIOS files, and everything produced from the disc stays in `local/`, outside Git.

## Build on Linux x64

Needs Python 3.10+, Clang 18, CMake 3.24+, Ninja and SDL2 development files.

```sh
python3 tools/disc.py "/path/to/disc.iso"                  # identify the disc
python3 tools/build.py --disc "/path/to/disc.iso"          # translate and build
python3 tools/probe.py "/path/to/disc.iso" boot --frames 600   # run without a window and hash the pictures
```

Use a separate `--work` directory for each disc image and for each version of the patches. `build.py --cpu` chooses the instructions the runner may use (AVX2, SSE4.1 or SSE2); by default it takes the best this computer has.

## Credits

The runtime is [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp) at a pinned revision with the changes in [patches](patches/order.txt), some of them later MIT-licensed changes of the same project fitted to this revision. It builds on [ps2-web-recomp](https://github.com/snuri00/ps2-web-recomp). [MoneyMike's iPhone project](https://github.com/MoneyMike/initial-d-ios) documented this game's extra vector programs. This is an unofficial project, unconnected to SEGA or the owners of Initial D.
