This is the first public build of my independent port of Initial D: Special Stage (頭文字D Special Stage, SEGA, 2003). It needs your own **Japanese PS2 disc image (SLPM-65268, version 1.01)** as `.iso`. No game files or BIOS are included. The game's menus and story are in Japanese.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v0.1.0/InitialDSpecialStage-Windows-x64.exe), run it and select the ISO. The Easy Setup ZIP contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the AppImage or extract the tarball and run `InitialDSpecialStage/AppRun`.
- **Apple Silicon, macOS 15+:** open the DMG and copy InitialDSpecialStage to Applications. The ZIP contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Linux and macOS need [build dependencies](https://github.com/PipeKnight/initial-d-special-stage/blob/v0.1.0/README.md#download). Windows downloads its tools on first use. Setup compiles the game on your computer and plays the start of two races unseen. This can take tens of minutes. Keep the ISO available for play.

### Driving

Classic controls are the default. Space accelerates, B brakes, the left and right arrow keys steer, Escape is Start and F1 opens the quick menu. For analog triggers, launch with `--controls racing-triggers`: right trigger for the accelerator, left trigger for the brake, and the buttons keep working. A wheel layout is available with `--controls wheel`.

### What I tested

**I have not played this version by hand.** A test program drove the game on Linux without a screen. It won the first 16 story stages and drove nine of the eleven courses in unaltered races, in rain, by day and at night. Story progress was still there after a restart.

The packages for all three systems are built and checked on GitHub's machines without game data. On Linux I also set the game up from the disc with the AppImage and started it with every setting the RecompLauncher profile offers.

The Windows part was tried under Wine: with the Python, compiler and scripts of the Windows package, the setup built the game from the disc in 12 minutes, and the game then ran from power-on into its opening film with the software renderer. The EXE itself needs .NET, which was missing there, so its own window and its download of the build tools are untested.

### Known limits

- Nobody has checked the picture on a screen, the sound from speakers, a real controller, a real Windows PC or a real Mac.
- Starting the game through RecompLauncher is untested.
- I have not measured how this game answers to a trigger that is only partly pressed.
- The story has not been played beyond stage 16. Two courses, Momiji and Shiona, were driven only in an altered test.
- Akagi in rain is very dark, and headlights close behind burn the road out to white. I do not know yet whether a console shows the same.
- Time attack, cars other than the AE86 and whole replays are untested. The first use of a new effect can stutter while it is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/initial-d-special-stage/issues) with your system, your graphics card and the newest file from the `logs` folder.

The icon is the game's official cover art. It belongs to its owners and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/initial-d-special-stage/blob/v0.1.0/README.md) · [Tested routes](https://github.com/PipeKnight/initial-d-special-stage/blob/v0.1.0/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/initial-d-special-stage/blob/v0.1.0/docs/ACCEPTANCE.md)
