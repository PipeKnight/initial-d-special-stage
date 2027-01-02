# Initial D: Special Stage Recomp

An independent port of *Initial D: Special Stage* (頭文字D Special Stage, SEGA, 2003) for PlayStation 2. It compiles the game on your
computer from your own disc and runs it in a window. It works with the Japanese disc `SLPM-65268`, versions 1.01 and 2.00, also with a translation on it. The game's menus
and story are in Japanese.

**Early version.** A player has driven races in Legend of the Streets, story and time attack on Windows 11. On Linux a test program has won
the first 18 story stages and driven nine of the eleven courses, the other two only in an altered test, and progress survived a restart.
A real controller and the game on a real Mac are untested. See [status](docs/STATUS.md) for what has been observed and [acceptance](docs/ACCEPTANCE.md) for what is open.

No game data is included: no game code, sound or BIOS files, and no artwork except the cover as the icon. You need an `.iso` image of your own disc.

## Download

Finished versions are on the [releases page](https://github.com/PipeKnight/initial-d-special-stage/releases). The current version is 1.0.4; [its notes](docs/RELEASE-1.0.4.md) say what changed.

| System | File | Needed first |
| --- | --- | --- |
| Windows x64 | `InitialDSpecialStage-Windows-x64.exe`; the Easy Setup ZIP is the same program for RecompLauncher | nothing; the first start downloads the build tools |
| Linux x64 | `InitialDSpecialStage-Linux-x64.AppImage` or `.tar.gz` | Python 3.10+ and curl; the first start downloads the build tools if the system lacks them |
| macOS 15, Apple Silicon | `InitialDSpecialStage-macOS-arm64.dmg`; the ZIP is the same app for RecompLauncher | Python 3.10+, Clang, CMake, Ninja, SDL2, for example `brew install python cmake ninja sdl2` and Xcode's command line tools. From 1.0.5 on Apple's own Python 3.9 is enough |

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
says why. Keep the image where it is.

**The data folder** holds everything of the game: memory card, keys, quick saves, logs, the compiler and the compiled game. On Windows it takes about 0.5 GB
after the setup, which needs 2.5 GB free while it runs. Deleting the folder removes the game. The program says at the start where it is.

- **Windows, from 1.0.4 on:** the first start also asks for the folder, shows the free space of the drive and suggests `InitialDSpecialStageRecomp` beside the program.
  If you have played an older version, its folder stays in use: `%LOCALAPPDATA%\InitialDSpecialStageRecomp`. To move it, hold Shift while you start the program, or
  start it with `--move`. A small file `InitialDSpecialStageRecomp.txt` in `%LOCALAPPDATA%` only notes the folder, so that a newer program finds it. `--where` lists
  where everything is.
- **Linux:** `~/.local/share/InitialDSpecialStageRecomp`.
- **macOS:** `~/Library/Application Support/InitialDSpecialStageRecomp`.
- **RecompLauncher** says itself where the folder is, and nothing changes there.

On Linux and macOS, `INITIAL_D_DATA` or `--data-dir` names another folder. Graphics drivers keep their own stores of finished graphics programs elsewhere.

- **Keyboard:** W or Space accelerates, S or B brakes, A and D or the arrow keys steer, Q and E change gear, C changes the view and Escape pauses. In the menus the arrow keys
  move, Enter chooses and Backspace goes back. These keys are new in 1.0.0; a `keys.ini` with changed keys stays as it is.
- **Windows, from 1.0.5 on:** started without options, the program shows a window with the disc image, full screen, resolution, VSync, controls and graphics interface, and
  remembers them. "As set in the F1 menu" leaves a choice to the game's own menu. Switched off, the window comes back when you hold Ctrl while you start the program, or start it
  with `--settings`.
- **F1**, or Select and Start together, opens the menu: quick saves, picture, resolution, display settings, keys, quit.
- **Display settings** in F1 holds full screen, window size, VSync, less input lag and the pictures a second. A change counts at once and is kept in `keys.ini`. With VSync off each picture is shown without waiting for the screen, so it may tear. *Less input lag* lets no picture wait to be drawn; it can cost speed on slow PCs. Until you choose, the game runs as before. `--vsync on` or `off` at the start wins over the menu, which then says so.
- Controllers are known by their model, many of them through the community's list. One that is not known joins when you press a button on it. If its buttons are in the wrong places, F1, Change keys
  swaps them. If a pad has an X-input mode, that one is always known.
- `--controls racing-triggers` puts accelerator and brake on the triggers and leaves the buttons free. Half a trigger is half throttle or half braking; on the PS2 only a steering wheel could do that. The pedals of a wheel are gradual as well with `--controls wheel`. Buttons and keys are either pressed or not, as on the PS2.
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

The runtime is [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp) at a pinned revision with the changes in
[patches](patches/order.txt), some of them later MIT-licensed changes of the same project fitted to this revision; those whose names begin with
`upstream-` name their authors and commits. It builds on
[ps2-web-recomp](https://github.com/snuri00/ps2-web-recomp). [MoneyMike's iPhone project](https://github.com/MoneyMike/initial-d-ios)
documented this game's extra vector programs. `tools/vectors.py` is shared with my other ports. João Alano found and corrected the
fault with cancelled alarms and found the one with cut disc images in [gt4-staticrecomp](https://github.com/moesuito/gt4-staticrecomp). MIT licence. This is an unofficial project, unconnected to SEGA or the owners of Initial D.

The button layouts of controllers that SDL does not know come from the community's
[SDL_GameControllerDB](https://github.com/mdqinc/SDL_GameControllerDB) at commit `70f82c2cf9390c3f0add552eb36b60d360c4f91d`, unchanged, under the
[zlib licence](third_party/gamecontrollerdb/LICENSE). That a controller gets its old port back comes from the Rumble Racing port.

The choice of the game's folder on Windows, the folder for temporary files and the check for Apple's Python come from my engine [ps2nr](https://github.com/PipeKnight/ps2nr) (MIT).

That the resolution Auto waits for the compiler comes from my TOCA Race Driver 3 port (`61414bf`), by way of my WRC II Extreme port.

The build tools for Linux systems without any come from [conda-forge](https://conda-forge.org) and are installed with
[micromamba](https://github.com/mamba-org/mamba). They are downloaded to the player's computer and are not part of this project's files; each
package keeps its own licence.

The icon is the game's official cover art. It belongs to its owners and is [not covered by the MIT licence](packaging/ICON.md).

I use AI coding tools to help implement and test the port.
