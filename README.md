# Initial D: Special Stage Recomp

## Building with ps2nr

This checkout uses [PipeKnight/ps2nr](https://github.com/PipeKnight/ps2nr)
at `e5728d994ca47bf59c842d82a982723facb08b56`. Clone it beside this repository or set
`PIPEKNIGHT_PS2_SOURCE` to the checkout. Setup exports the game profile and verifies its
SHA-256 offline. `patches/` records the original changes; the ps2nr profile replaces
that patch series. The migration is still undergoing gameplay and platform checks.
The release information below describes the earlier public builds.
The Packages workflow builds on relevant pushes to `main`. To prepare a release,
run it on `main` with the version in `tools/package.py`. Select **publish** only
to create the GitHub Release after verification. Credit to PipeKnight, Samir Nuri and exoteric33
for the MIT runtime and adaptations (see `LICENSE` and `patches/LICENSE`).


An independent port of *Initial D: Special Stage* (頭文字D Special Stage, SEGA, 2003) for PlayStation 2. It compiles the game on your
computer from your own disc and runs it in a window. It works with the Japanese disc `SLPM-65268`, version 1.01, only. The game's menus
and story are in Japanese.

**Early version.** A player has driven races in Legend of the Streets, story and time attack on Windows 11. On Linux a test program has won
the first 18 story stages and driven nine of the eleven courses, the other two only in an altered test, and progress survived a restart.
A real controller and the game on a real Mac are untested. See [status](docs/STATUS.md) for what has been observed and [acceptance](docs/ACCEPTANCE.md) for what is open.

No game data is included: no game code, sound or BIOS files, and no artwork except the cover as the icon. You need an `.iso` image of your own disc.

## Download

Finished versions are on the [releases page](https://github.com/PipeKnight/initial-d-special-stage/releases). The newest is [0.1.2](https://github.com/PipeKnight/initial-d-special-stage/releases/tag/v0.1.2); [its notes](docs/RELEASE-0.1.2.md) say what changed.

| System | File | Needed first |
| --- | --- | --- |
| Windows x64 | `InitialDSpecialStage-Windows-x64.exe`; the Easy Setup ZIP is the same program for RecompLauncher | nothing; the first start downloads the build tools |
| Linux x64 | `InitialDSpecialStage-Linux-x64.AppImage` or `.tar.gz` | Python 3.10+ and curl; the first start downloads the build tools if the system lacks them |
| macOS 15, Apple Silicon | `InitialDSpecialStage-macOS-arm64.dmg`; the ZIP is the same app for RecompLauncher | Python 3.10+, Clang, CMake, Ninja, SDL2, for example `brew install cmake ninja sdl2` and Xcode's command line tools |

The programs are not signed with a paid certificate, so Windows and macOS may warn about an unknown publisher. `SHA256SUMS` lists the
checksums. Where the files of a release come from can be checked with GitHub's tool:

```sh
gh attestation verify InitialDSpecialStage-Windows-x64.exe --repo PipeKnight/initial-d-special-stage
```

## Playing

Start it and choose your disc image. The first start builds the game and then plays the beginning of two races unseen, so that nothing has
to be compiled during play. That takes several minutes and about 270 MB, on Windows about 1 GB more for the build tools. A Linux system
without Clang, CMake, Ninja and the SDL2 development files, such as SteamOS, downloads 320 MB of build tools into the data folder; they take
1.5 GB there and change nothing in the system. If the data folder's path has characters such as `:` `,` `[` in it, the tools go to
`~/.local/share/game-build-tools` instead, because CMake cannot work from such a place. Later starts go straight to the game. If something fails, the newest file in the folder `logs`
says why. Keep the image where it is. Memory card, keys, quick saves and logs are kept in the data folder:
`%LOCALAPPDATA%\InitialDSpecialStageRecomp`, `~/.local/share/InitialDSpecialStageRecomp` or
`~/Library/Application Support/InitialDSpecialStageRecomp`.

- **F1**, or Select and Start together, opens the menu: quick saves, picture, resolution, keys, quit.
- A controller that is not known by its model joins when you press a button on it. If its buttons are in the wrong places, F1, Change keys
  swaps them. If a pad has an X-input mode, that one is always known.
- `--controls racing-triggers` puts accelerator and brake on the triggers and leaves the buttons free.
- `--help` lists every option.

## Developing

Linux x64 with Python 3.10+, Clang 18, CMake 3.24+, Ninja and SDL2 development files:

```sh
python3 tools/disc.py IMAGE.iso local/game                                          # identify the disc and take its boot program
python3 tools/build.py --entries config/af2ae3185348.entries.txt --cpu auto         # translate and build the runner
python3 tools/probe.py IMAGE.iso menu --route tests/menu.inputs --frames 1700       # run without a window and hash the pictures
python3 -m unittest discover -s tests                                               # needs no disc
python3 tools/package.py                                                            # packages for this system, in local/packages
```

Use a separate `--work` directory for each disc image and for each version of the patches. `config/` lists code addresses that the
translator cannot find by itself; `tools/scan_entries.py` found them. For the Windows package see
[docs/WINDOWS-PACKAGE.md](docs/WINDOWS-PACKAGE.md). Images, the boot program, generated code, saves and captures stay under `local/`,
outside Git.

## Credits

The runtime is [ps2nr](https://github.com/PipeKnight/ps2nr), adapted from ps2-native-recomp by exoteric33 and the changes in
[patches](patches/order.txt), some of them later MIT-licensed changes of the same project fitted to this revision. It builds on
[ps2-web-recomp](https://github.com/snuri00/ps2-web-recomp). [MoneyMike's iPhone project](https://github.com/MoneyMike/initial-d-ios)
documented this game's extra vector programs. MIT licence. This is an unofficial project, unconnected to SEGA or the owners of Initial D.

The build tools for Linux systems without any come from [conda-forge](https://conda-forge.org) and are installed with
[micromamba](https://github.com/mamba-org/mamba). They are downloaded to the player's computer and are not part of this project's files; each
package keeps its own licence.

The icon is the game's official cover art. It belongs to its owners and is [not covered by the MIT licence](packaging/ICON.md).

I use AI coding tools to help implement and test the port.
