# Initial D: Special Stage Recomp

## Building with ps2nr

This checkout uses [PipeKnight/ps2nr](https://github.com/PipeKnight/ps2nr)
at `670a54a584f1c17ad9d5a79dc198b5431f2ef1e9`. Clone it beside this repository or set
`PIPEKNIGHT_PS2_SOURCE` to the checkout. Setup exports the game profile and verifies its
SHA-256 offline. `patches/` records the original changes; the ps2nr profile replaces
that patch series. The migration is still undergoing gameplay and platform checks.
The release information below describes the earlier public builds.
The Packages workflow builds on relevant pushes to `main`. To prepare a release,
run it on `main` with the version in `tools/package.py`. Select **publish** only
to create the GitHub Release after verification. Credit to PipeKnight, Samir Nuri and exoteric33
for the MIT runtime and adaptations (see `LICENSE` and `patches/LICENSE`).


An independent port of *Initial D: Special Stage* (頭文字D Special Stage, SEGA, 2003) for PlayStation 2. It compiles the game on your
computer from your own disc and runs it in a window. It works with the Japanese disc `SLPM-65268`, versions 1.01 and 2.00, also with a translation on it. The game's menus
and story are in Japanese.

**Early version.** A player has driven races in Legend of the Streets, story and time attack on Windows 11. On Linux a test program has won
the first 18 story stages and driven nine of the eleven courses, the other two only in an altered test, and progress survived a restart.
A real controller and the game on a real Mac are untested. See [status](docs/STATUS.md) for what has been observed and [acceptance](docs/ACCEPTANCE.md) for what is open.

No game data is included: no game code, sound or BIOS files, and no artwork except the cover as the icon. You need an `.iso` image of your own disc.

## Download

Finished versions are on the [releases page](https://github.com/PipeKnight/initial-d-special-stage/releases). The current version is 1.0.1; [its notes](docs/RELEASE-1.0.1.md) say what changed.

| System | File | Needed first |
| --- | --- | --- |
| Windows x64 | `InitialDSpecialStage-Windows-x64.exe`; the Easy Setup ZIP is the same program for RecompLauncher | nothing; the first start downloads the build tools |
| Linux x64 | `InitialDSpecialStage-Linux-x64.AppImage` or `.tar.gz` | Python 3.10+ and curl; the first start downloads the build tools if the system lacks them |
| macOS 15, Apple Silicon | `InitialDSpecialStage-macOS-arm64.dmg`; the ZIP is the same app for RecompLauncher | Python 3.10+, Clang, CMake, Ninja, SDL2, for example `brew install cmake ninja sdl2` and Xcode's command line tools |

The game needs a graphics card with Direct3D 12 or Vulkan (on a Mac: Metal). On Windows, Intel graphics of the 4th Core generation (2013, such
as HD Graphics 4400) and older have neither. From 1.0.0 on the game is meant to start there too, but the processor has to draw the picture, and
that is too slow to play.

The programs are not signed with a paid certificate, so Windows and macOS may warn about an unknown publisher. `SHA256SUMS` lists the
checksums. Where the files of a release come from can be checked with GitHub's tool:

```sh
gh attestation verify InitialDSpecialStage-Windows-x64.exe --repo PipeKnight/initial-d-special-stage
```

## Playing

Start it and choose your disc image. The first start builds the game, compiles the vector programs that it finds in it and plays the beginning of
a race unseen, so that nothing has to be compiled during play. That takes several minutes and about 270 MB, on Windows about 1 GB more for the build tools. A Linux system
without Clang, CMake, Ninja and the SDL2 development files, such as SteamOS, downloads 320 MB of build tools into the data folder; they take
1.5 GB there and change nothing in the system. If the data folder's path has characters such as `:` `,` `[` in it, the tools go to
`~/.local/share/game-build-tools` instead, because CMake cannot work from such a place. Later starts go straight to the game. If something fails, the newest file in the folder `logs`
says why. Keep the image where it is. Memory card, keys, quick saves and logs are kept in the data folder:
`%LOCALAPPDATA%\InitialDSpecialStageRecomp`, `~/.local/share/InitialDSpecialStageRecomp` or
`~/Library/Application Support/InitialDSpecialStageRecomp`.

- **Keyboard:** W or Space accelerates, S or B brakes, A and D or the arrow keys steer, Q and E change gear, C changes the view and Escape pauses. In the menus the arrow keys
  move, Enter chooses and Backspace goes back. These keys are new in 1.0.0; a `keys.ini` with changed keys stays as it is.
- **F1**, or Select and Start together, opens the menu: quick saves, picture, resolution, keys, quit.
- Controllers are known by their model, many of them through the community's list. One that is not known joins when you press a button on it. If its buttons are in the wrong places, F1, Change keys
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
[patches](patches/order.txt), some of them later MIT-licensed changes of the same project fitted to this revision; those whose names begin with
`upstream-` name their authors and commits. It builds on
[ps2-web-recomp](https://github.com/snuri00/ps2-web-recomp). [MoneyMike's iPhone project](https://github.com/MoneyMike/initial-d-ios)
documented this game's extra vector programs. `tools/vectors.py` is shared with my other ports. João Alano found and corrected the
fault with cancelled alarms and found the one with cut disc images in [gt4-staticrecomp](https://github.com/moesuito/gt4-staticrecomp). MIT licence. This is an unofficial project, unconnected to SEGA or the owners of Initial D.

The button layouts of controllers that SDL does not know come from the community's
[SDL_GameControllerDB](https://github.com/mdqinc/SDL_GameControllerDB) at commit `70f82c2cf9390c3f0add552eb36b60d360c4f91d`, unchanged, under the
[zlib licence](third_party/gamecontrollerdb/LICENSE). That a controller gets its old port back comes from the Rumble Racing port.

The build tools for Linux systems without any come from [conda-forge](https://conda-forge.org) and are installed with
[micromamba](https://github.com/mamba-org/mamba). They are downloaded to the player's computer and are not part of this project's files; each
package keeps its own licence.

The icon is the game's official cover art. It belongs to its owners and is [not covered by the MIT licence](packaging/ICON.md).

I use AI coding tools to help implement and test the port.
