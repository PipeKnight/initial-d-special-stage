Controllers that the game did not know used to be ignored, for example 8BitDo pads in D-input mode. Now they get a standard layout and can be used. If your controller already works with 0.1.2, you do not need this version. It still needs your own **Japanese PS2 disc image of Initial D: Special Stage (頭文字D Special Stage, SLPM-65268, version 1.01)** as `.iso`. No game files or BIOS are included. The game's menus and story are in Japanese.

### Changes since 0.1.2

- **Unknown controllers:** press a button on the pad and it joins with the usual layout. A message on the picture says which player it is. If some buttons are in the wrong places, F1, Change keys swaps them. Unknown wheels and flight sticks are not taken as pads, and a message says so; wheels have their own setting, see Driving.
- **Saving:** the small hitch about a second after a save to the memory card, which weak computers could show, should be gone.
- **Windows:** if you choose the wrong disc image, the message now says which disc it found.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v0.1.3/InitialDSpecialStage-Windows-x64.exe), run it and select the ISO. The [Easy Setup ZIP](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v0.1.3/InitialDSpecialStage-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v0.1.3/InitialDSpecialStage-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v0.1.3/InitialDSpecialStage-Linux-x64.tar.gz) and run `InitialDSpecialStage/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v0.1.3/InitialDSpecialStage-macOS-arm64.dmg) and copy InitialDSpecialStage to Applications. The [ZIP](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v0.1.3/InitialDSpecialStage-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

Windows downloads its build tools on first use, and so does Linux if the system lacks them; Linux needs Python 3.10+ and curl. macOS needs [build dependencies](https://github.com/PipeKnight/initial-d-special-stage/blob/v0.1.3/README.md#download). Setup compiles the game on your computer and plays the start of two races unseen. This can take tens of minutes. Keep the ISO available for play.

**Coming from an older version:** start the new version with the same ISO. It runs the setup once more and then removes the old compiled game. Memory card, keys, settings and quick saves lie outside the part that is replaced.

### Driving

Classic controls are the default. Space accelerates, B brakes, the left and right arrow keys steer, Escape is Start and F1 opens the quick menu. For analog triggers, launch with `--controls racing-triggers`: right trigger for the accelerator, left trigger for the brake, and the buttons keep working. A wheel layout is available with `--controls wheel`.

### What I tested

**I have not played this version by hand.** A player drove races in Legend of the Streets, story and time attack with 0.1.1 on Windows 11 and said it ran fine, except for the controller. Test programs did the rest on a Linux server, without a real screen:

- **Unknown controllers**, with virtual pads of six kinds, one of them like the player's 8BitDo pad: every button I checked, the sticks and the triggers arrive in the right place. In a race that pad drives the car. Pads that worked before behave as before.
- **Saving**, from a race of story stage 16 through the save after it: the pictures and the saved game are the same as with 0.1.2.
- **The update from 0.1.2:** the memory card and the key settings stay as they were.
- **The game itself**, with 0.1.0 and the builds before it: a test program won the first 18 story stages and drove nine of the eleven courses in unaltered races. The game's own code has not changed since 0.1.1.

The packages for all three systems are built and checked on GitHub's machines without game data.

### Known limits

- **No real controller was tried with the new layout.** If yours has buttons that do nothing or a stick that is off, please tell me its model and send me the newest file from the `logs` folder. If it has an X-input mode, that one is known.
- **A real SteamOS, its Gaming Mode and AMD Radeon cards are untested.** If it does not work for you there, please send me the newest file from the `logs` folder.
- Nobody has checked a real Mac yet.
- I have not tested the start through RecompLauncher myself.
- I have not measured how this game answers to a trigger that is only partly pressed, nor its speed on a slow graphics card. Try 1x if the game is slow.
- The story after stage 19 is untested. Two courses, Momiji and Shiona, were driven only in an altered test.
- Akagi in rain is very dark, and headlights close behind burn the road out to white. I do not know yet whether a console shows the same.
- I have not tested time attack, cars other than the AE86 and whole replays. The first use of a new effect can stutter while it is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/initial-d-special-stage/issues) with your system, your graphics card and the newest file from the `logs` folder.

The icon is the game's official cover art. It belongs to its owners and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/initial-d-special-stage/blob/v0.1.3/README.md) · [Tested routes](https://github.com/PipeKnight/initial-d-special-stage/blob/v0.1.3/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/initial-d-special-stage/blob/v0.1.3/docs/ACCEPTANCE.md)
