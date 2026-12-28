**Happy New Year!** 🎄

This is version 1.0.0 of my independent port of Initial D: Special Stage, one of the New Year releases of all my racing ports. Thank you to everyone who played, sent logs and told me what was broken. Many of the fixes in these games started with your reports.

1.0.0 doesn't mean finished. It's a new starting point, and I'll keep improving the games in the new year. Have a great 2027, and drive carefully, at least outside the game!

### What it is

Initial D: Special Stage (頭文字D Special Stage, SEGA, 2003) for PlayStation 2, compiled on your computer from your own disc. It needs your own **Japanese PS2 disc image (SLPM-65268, version 1.01)** as `.iso`. Other editions and patched discs are not accepted. No game files or BIOS are included. The game's menus and story are in Japanese.

### New since 0.1.3

- **New keys for driving.** W accelerates and S brakes, A and D or the arrow keys steer, Q and E change gear, and C changes the view. Space and B still accelerate and brake. The mouse buttons no longer do anything, so a click cannot brake by mistake. If you have changed any key, your keys stay as they are.
- **Many more controllers get their right button layout at once**, from the list that the community keeps for over two thousand models and systems, for example 8BitDo pads in D-input mode. A controller that is not on the list still joins when you press a button on it.
- **A controller that comes back**, after an empty battery or a loose cable, belongs to the same player as before, and a message says that it is gone or back. The game does not pause by itself then. The keyboard works meanwhile, and Escape pauses.
- **Computers without Direct3D 12 and Vulkan**, such as those with Intel HD Graphics 4400 of 2013: the game could crash before it began. It should now start and say over the picture what is missing. It is too slow to play there, because the processor has to draw the picture.
- **RecompLauncher** now opens the game directly, and on Windows no empty console window stays beside it. The console can still flash for a moment.
- **"F1: menu and quit"** appears for five seconds at the start. In full screen nothing said how to leave the game.
- **Setup** now finishes even if it cannot prepare the vector programs. The game then compiles them while you play and stutters at first. On a Mac, setup can now prepare the graphics card too.
- **The log** names every second in which the game was too slow and how busy the processor was. If the game is slow for you, please send me that file.

**Coming from an earlier version?** Start the new version the same way and with the same disc image. It sets the game up once more, which takes about as long as the first time, and then removes the old build. Your memory card, quick saves and changed keys stay: they lie outside the part that is replaced.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.0/InitialDSpecialStage-Windows-x64.exe), run it and select the ISO. The [Easy Setup ZIP](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.0/InitialDSpecialStage-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.0/InitialDSpecialStage-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.0/InitialDSpecialStage-Linux-x64.tar.gz) and run `InitialDSpecialStage/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.0/InitialDSpecialStage-macOS-arm64.dmg) and copy InitialDSpecialStage to Applications. The [ZIP](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.0/InitialDSpecialStage-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

You need a graphics card with Direct3D 12 or Vulkan, on a Mac with Metal. Windows downloads its build tools on first use, and so does Linux if the system lacks them; Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/initial-d-special-stage/blob/v1.0.0/README.md#download). Setup compiles the game on your computer and plays the start of two races unseen. This can take tens of minutes. Keep the ISO available for play.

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

- **The new keys:** pressed one after the other in the game's window, in a race on Akagi and in its pause menu, starting with the key file of 0.1.3.
- **Controllers:** virtual ones only: known, unknown, two of the same model, and one pulled out in a race and put back.
- **A computer without a graphics card:** the program started on Linux, and the note appeared and went away by itself.
- **The update from 0.1.3:** memory card and quick saves stay as they were, and so does a key file with a changed key.
- **The game itself**, with 0.1.0 and the builds before it: a test program won the first 18 story stages and drove nine of the eleven courses in unaltered races. The game's own code has not changed since 0.1.1.

The packages for all three systems are built and checked on GitHub's machines without game data.

### Known limits

- **No real controller was tried with the new layouts.** If yours has buttons that do nothing or a stick that is off, please tell me its model and send me the newest file from the `logs` folder. If it has an X-input mode, that one is known.
- **A real SteamOS, its Gaming Mode, and AMD and Intel graphics are untested.** If it does not work for you there, please send me the newest file from the `logs` folder.
- Nobody has checked a real Mac yet, and I have not tested the start through RecompLauncher myself.
- I have not measured how this game answers to a trigger that is only partly pressed, nor its speed on a slow graphics card. Try 1x if the game is slow.
- The story after stage 19 is untested. Two courses, Momiji and Shiona, were driven only in an altered test.
- Akagi in rain is very dark, and headlights close behind burn the road out to white. I do not know yet whether a console shows the same.
- I have not tested time attack myself, nor cars other than the AE86 or whole replays. The first use of a new effect can stutter while it is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/initial-d-special-stage/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owners and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/initial-d-special-stage/blob/v1.0.0/README.md) · [Tested routes](https://github.com/PipeKnight/initial-d-special-stage/blob/v1.0.0/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/initial-d-special-stage/blob/v1.0.0/docs/ACCEPTANCE.md)
