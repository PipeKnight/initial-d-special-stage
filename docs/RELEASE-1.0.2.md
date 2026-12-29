**On Windows, 1.0.1 may not start from RecompLauncher** and say "[WinError 50] The request is not supported", although the setup has finished. The mistake was in my own start program. I'm sorry! If you play on Windows, please take this version.

### What it is

Initial D: Special Stage (頭文字D Special Stage, SEGA, 2003) for PlayStation 2, compiled on your computer from your own disc. It needs your own **Japanese PS2 disc image (SLPM-65268, version 1.01 or 2.00)** as `.iso`. No game files or BIOS are included. The game's menus and story are in Japanese.

### New since 1.0.1

- **Windows:** the game starts from RecompLauncher again, also where it said "[WinError 50] The request is not supported" or "[WinError 6] The handle is invalid".
- **Windows with the older shader compiler (FXC):** the first start no longer prepares the shaders of resolutions that you don't use. The first time you choose another resolution under F1 can take longer instead. Auto goes back to 1x as fast as before, and nothing changes with DXC, Vulkan or Metal.
- **Less stutter:** the setup now prepares every program for the console's vector unit that it finds in the game, 138 instead of 48. In 1.0.1 one was still missing, for example in time attack with the Subaru in rain. On a slow computer this part of the setup can take longer than before.
- **The setup shows more progress:** while it downloads the Windows build tools, builds the translator and prepares the vector programs. On slow computers these steps could stand still for minutes and look like a hang. Only the last check still runs without news, about a minute on my server and longer on a slow computer.
- **A disc image that was cut off is refused**, and the message says which file is missing.

**Coming from an earlier version?** Start the new version the same way and with the same disc image. It sets the game up once more, which takes about as long as the first time, and then removes the old build. Your memory card, quick saves and changed keys stay: they lie outside the part that is replaced.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.2/InitialDSpecialStage-Windows-x64.exe), run it and select the ISO. The [Easy Setup ZIP](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.2/InitialDSpecialStage-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.2/InitialDSpecialStage-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.2/InitialDSpecialStage-Linux-x64.tar.gz) and run `InitialDSpecialStage/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.2/InitialDSpecialStage-macOS-arm64.dmg) and copy InitialDSpecialStage to Applications. The [ZIP](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.2/InitialDSpecialStage-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

You need a graphics card with Direct3D 12 or Vulkan, on a Mac with Metal. Windows downloads its build tools on first use, and so does Linux if the system lacks them; Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/initial-d-special-stage/blob/v1.0.2/README.md#download). Setup compiles the game on your computer and plays the start of a race unseen. This can take tens of minutes. Keep the ISO available for play.

### Controls

| | Keyboard | Controller |
| --- | --- | --- |
| Accelerate | W or Space | Cross |
| Brake | S or B | Square |
| Steer | A and D, or the left and right arrow keys | left stick or D-pad |
| Gear down, gear up | Q, E | L1, R1 |
| Change the view | C | R2 |
| Pause | Escape | Start |
| Move through the menus, choose, back | arrow keys, Enter, Backspace | D-pad, Cross, Triangle |
| Quick menu | F1 | Select and Start together |

The quick menu holds quick saves, picture, resolution, keys and quit. For analog triggers, launch with `--controls racing-triggers`: right trigger for the accelerator, left trigger for the brake, and the buttons keep working. A wheel layout is available with `--controls wheel`; I have not tried it in this game.

### What I tested

**I have not played this version by hand.** A player drove races in Legend of the Streets, story and time attack with 0.1.1 on Windows 11 and said it ran fine, except for the controller. Test programs did the rest on a Linux server, without a real screen:

- **The start on Windows:** on Windows 11 with a made-up program in place of the game. 1.0.1 hands on an input that Windows refuses, this version does not. **Nobody has tried the whole way from RecompLauncher into the game on such a computer yet.** If it still doesn't start for you, please tell me.
- **No stutter from vector programs:** in twelve drives by day and at night, dry and in rain, with seven cars, none had to be compiled. One of them was on version 2.00. The pictures that I compared with 1.0.1 are the same.
- **The finished files of this version**, on Linux: a whole setup in an empty folder, every setting of the launcher, and an update from 1.0.1 that left the memory card, the keys and the quick save as they were. A whole race sounds exactly the same as in 1.0.1. The resolution changed from 1x to 2x and back in the middle of a race.
- **Not tried:** the change for the older shader compiler (FXC), and the new progress line with the real download on Windows.
- **Version 2.00**, with 1.0.1: I don't have an untouched disc of it. I used a disc of this version with a translation. The translation had changed two tables of names in the program; with them put back, the program has the checksum that PCSX2 lists for this game. The setup ran with the translated disc and with one that holds the restored program. On both, a test program won the third story stage against Keisuke, saved, started the game again and found the stage won. On the translated disc it also drove the first story stage and a rain race on Akagi.
- **Version 1.01**, with 1.0.1: sixty pictures of a story race are the same as with 1.0.0, and so are fifteen after loading a quick save made before the update. The memory card, the quick save and the keys stayed as they were.
- **The keys of 1.0.0:** pressed one after the other in the game's window, in a race on Akagi and in its pause menu, starting with the key file of 0.1.3.
- **Controllers:** virtual ones only: known, unknown, two of the same model, and one pulled out in a race and put back.
- **A computer without a graphics card:** the program started on Linux, and the note appeared and went away by itself.
- **The game itself**, with 0.1.0 and the builds before it: a test program won the first 18 story stages and drove nine of the eleven courses in unaltered races, all with version 1.01. The game's own code has not changed since 0.1.1.

The packages for all three systems are built and checked on GitHub's machines without game data.

### Known limits

- **No untouched disc of version 2.00 was tried**, and no "PlayStation 2 the Best" disc. If you have one, I'd be glad to hear how it goes.
- **No real controller was tried with the new layouts.** If yours has buttons that do nothing or a stick that is off, please tell me its model and send me the newest file from the `logs` folder. If it has an X-input mode, that one is known.
- **A real SteamOS, its Gaming Mode, and AMD and Intel graphics are untested.** If it does not work for you there, please send me the newest file from the `logs` folder.
- Nobody has checked a real Mac yet, and I have not tested the start through RecompLauncher myself.
- I have not measured how this game answers to a trigger that is only partly pressed, nor its speed on a slow graphics card. Try 1x if the game is slow.
- The story after stage 19 is untested. Two courses, Momiji and Shiona, were driven only in an altered test.
- Akagi in rain is very dark, and headlights close behind burn the road out to white. I do not know yet whether a console shows the same.
- Of time attack and of cars other than the AE86 I have only seen the first 20 seconds of a drive, and no whole replay. The first use of a new graphics effect can stutter while it is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/initial-d-special-stage/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owners and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/initial-d-special-stage/blob/v1.0.2/README.md) · [Tested routes](https://github.com/PipeKnight/initial-d-special-stage/blob/v1.0.2/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/initial-d-special-stage/blob/v1.0.2/docs/ACCEPTANCE.md)
