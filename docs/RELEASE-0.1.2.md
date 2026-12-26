The setup now works on Linux systems that come without build tools. SteamOS seems to be one, but I could not try a real one. If 0.1.1 already works for you, you do not need this version. It still needs your own **Japanese PS2 disc image of Initial D: Special Stage (頭文字D Special Stage, SLPM-65268, version 1.01)** as `.iso`. No game files or BIOS are included. The game's menus and story are in Japanese.

### Changes since 0.1.1

- **SteamOS and other Linux systems without build tools:** the setup stopped at once because Clang was missing. It now downloads the build tools itself: 320 MB once, 1.5 GB in the game's data folder, nothing in the system. A broken download goes on where it stopped. Systems that have the tools use their own, as before.
- **Folder names:** on Linux the setup now works in folders with round brackets, an apostrophe or `&` in their name, such as "Games (SD card)".
- **When a setup fails:** the newest file in the folder `logs` now says why. On Linux, a start without RecompLauncher also shows a window with the error, on KDE too, and the disc can be chosen in a KDE window.
- **Little memory:** the setup compiles fewer files at the same time when less than 3 GB of memory is free.
- **Disc images in other forms**, such as `.chd` or `.bin`, get a message that says what to do.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v0.1.2/InitialDSpecialStage-Windows-x64.exe), run it and select the ISO. The [Easy Setup ZIP](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v0.1.2/InitialDSpecialStage-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v0.1.2/InitialDSpecialStage-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v0.1.2/InitialDSpecialStage-Linux-x64.tar.gz) and run `InitialDSpecialStage/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v0.1.2/InitialDSpecialStage-macOS-arm64.dmg) and copy InitialDSpecialStage to Applications. The [ZIP](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v0.1.2/InitialDSpecialStage-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Windows downloads its build tools on first use, and so does Linux if the system lacks them; Linux needs Python 3.10+ and curl. macOS needs [build dependencies](https://github.com/PipeKnight/initial-d-special-stage/blob/v0.1.2/README.md#download). Setup compiles the game on your computer and plays the start of two races unseen. This can take tens of minutes. Keep the ISO available for play.

**Coming from 0.1.0 or 0.1.1:** start the new version with the same ISO. It runs the setup once more and then removes the old compiled game. Memory card, keys, settings and quick saves lie outside the part that is replaced.

### Driving

Classic controls are the default. Space accelerates, B brakes, the left and right arrow keys steer, Escape is Start and F1 opens the quick menu. For analog triggers, launch with `--controls racing-triggers`: right trigger for the accelerator, left trigger for the brake, and the buttons keep working. A wheel layout is available with `--controls wheel`.

### What I tested

**I have not played this version by hand.** Test programs did all of this on a Linux server, without a real screen:

- **The setup without build tools**, with only the programs of a published SteamOS package list in reach: the whole setup, then a start in a window on an NVIDIA card. The pictures up to the opening film look right.
- **The download:** all files arrived with the right checksums. I cut the connection once and ended the setup once in the middle; it went on both times.
- **A system with its own tools:** nothing was downloaded, and the game drew the same pictures from power-on into the menus.
- **The game itself**, with 0.1.0 and the builds before it: a test program won the first 18 story stages and drove nine of the eleven courses in unaltered races. The game's own code has not changed since 0.1.1.

The packages for all three systems are built and checked on GitHub's machines without game data.

### Known limits

- **A real SteamOS, its Gaming Mode and AMD Radeon cards are untested.** If it does not work for you there, please send me the newest file from the `logs` folder.
- Nobody has checked the picture on a screen, the sound from speakers, a real controller, a real Windows PC or a real Mac.
- The Windows setup has run with a real disc only on Linux under Wine, with the files of a trial build of 0.1.0 and without its start window.
- Starting the game through RecompLauncher is untested.
- I have not measured how this game answers to a trigger that is only partly pressed, nor its speed on a slow graphics card. Try 1x if the game is slow.
- The story after stage 19 is untested. Two courses, Momiji and Shiona, were driven only in an altered test.
- Akagi in rain is very dark, and headlights close behind burn the road out to white. I do not know yet whether a console shows the same.
- Time attack, cars other than the AE86 and whole replays are untested. The first use of a new effect can stutter while it is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/initial-d-special-stage/issues) with your system, your graphics card and the newest file from the `logs` folder.

The icon is the game's official cover art. It belongs to its owners and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/initial-d-special-stage/blob/v0.1.2/README.md) · [Tested routes](https://github.com/PipeKnight/initial-d-special-stage/blob/v0.1.2/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/initial-d-special-stage/blob/v0.1.2/docs/ACCEPTANCE.md)
