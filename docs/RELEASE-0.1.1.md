The first start is quicker, and the game now copes with computers that have no sound driver. This version still needs your own **Japanese PS2 disc image of Initial D: Special Stage (頭文字D Special Stage, SLPM-65268, version 1.01)** as `.iso`. No game files or BIOS are included. The game's menus and story are in Japanese.

### Changes since 0.1.0

- **Shorter black window at the first start:** the setup now also prepares the graphics card. On my busy test computer (Linux, NVIDIA) the first picture came after about 3 seconds instead of 21. The setup took 13 to 20 seconds longer for it. Other systems and cards are not tested.
- **No sound driver:** the game now also starts on a computer without a usable sound driver or sound device. It then runs without sound and at the right speed.
- **Full screen on Linux:** without a window manager, full screen now shows the whole picture instead of a part of it.
- **Slow starts on Linux with an NVIDIA card:** some starts could stay very slow until the game was restarted. The game now notices this in more cases and works around it. I could not repeat the fault in this game itself.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v0.1.1/InitialDSpecialStage-Windows-x64.exe), run it and select the ISO. The [Easy Setup ZIP](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v0.1.1/InitialDSpecialStage-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v0.1.1/InitialDSpecialStage-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v0.1.1/InitialDSpecialStage-Linux-x64.tar.gz) and run `InitialDSpecialStage/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v0.1.1/InitialDSpecialStage-macOS-arm64.dmg) and copy InitialDSpecialStage to Applications. The [ZIP](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v0.1.1/InitialDSpecialStage-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Linux and macOS need [build dependencies](https://github.com/PipeKnight/initial-d-special-stage/blob/v0.1.1/README.md#download). Windows downloads its tools on first use. Setup compiles the game on your computer and plays the start of two races unseen. This can take tens of minutes. Keep the ISO available for play.

**Coming from 0.1.0:** start the new version with the same ISO. It runs the setup once more and then removes the old compiled game. Memory card, keys, settings and quick saves lie outside the part that is replaced. I checked on Linux that a memory card and the keys stay the same and that the save still loads.

### Driving

Classic controls are the default. Space accelerates, B brakes, the left and right arrow keys steer, Escape is Start and F1 opens the quick menu. For analog triggers, launch with `--controls racing-triggers`: right trigger for the accelerator, left trigger for the brake, and the buttons keep working. A wheel layout is available with `--controls wheel`.

### What I tested

**I have not played this version by hand.** Test programs did all of this on Linux, without a real screen:

- **Same picture as 0.1.0:** the start of three arcade races (Akagi in rain, Irohazaka by day, Myogi at night) at 1x and 2x on an NVIDIA card gave the same pictures and the same game memory.
- **The changes:** starts without a sound driver, full screen with and without a window manager, first starts with an empty shader cache, a setup without a usable graphics card, and uploads slowed down on purpose.
- **The game**, with 0.1.0 and the builds before it: a test program won the first 18 story stages and drove nine of the eleven courses in unaltered races, in rain, by day and at night. Story progress was still there after a restart.
- **Speed, with 0.1.0:** the race on Akagi in rain, on slow processor cores and a fast graphics card (RTX 4000 SFF Ada). Four cores kept 60 pictures a second at 1x to 4x. Two cores missed it in 10 of 600 pictures at 4x and in one at 1x.

The packages for all three systems are built and checked on GitHub's machines without game data.

### Known limits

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

[Setup and controls](https://github.com/PipeKnight/initial-d-special-stage/blob/v0.1.1/README.md) · [Tested routes](https://github.com/PipeKnight/initial-d-special-stage/blob/v0.1.1/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/initial-d-special-stage/blob/v0.1.1/docs/ACCEPTANCE.md)
