**You choose the folder on Windows, triggers and pedals work by degrees, and F1 has display settings.**

### What it is

Initial D: Special Stage (頭文字D Special Stage, SEGA, 2003) for PlayStation 2, compiled on your computer from your own disc. It needs your own **Japanese PS2 disc image (SLPM-65268, version 1.01 or 2.00)** as `.iso`. No game files or BIOS are included. The game's menus and story are in Japanese.

### New since 1.0.3

- **Windows: you choose where the game goes.** Until now the build tools and the compiled game, about 1.3 GB, went to drive C without asking. The first start now asks for a folder, shows the free space of the drive and suggests one beside the program. Everything is in that one folder, temporary files too, so deleting it removes the game.
- **An existing installation goes on as it is.** To move it to another drive, hold Shift while you start the program, or start it with `--move`. Memory card, keys, quick saves and logs are copied and compared first; only then the old folder is deleted. `--where` lists where everything is.
- **The game takes less than half the space.** After the setup, whatever only the setup needed is deleted. The game stays playable while that happens. When a later update has to compile the game again, it says so first and downloads about 115 MB of build tools on Windows.
- **From RecompLauncher nothing changes in this:** the launcher already says where the game's files go.
- **Triggers and wheel pedals by degrees.** With `--controls racing-triggers`, or "Racing triggers" in RecompLauncher, half a trigger is half throttle or half braking. The same goes for the pedals of a wheel with `--controls wheel`. On the PS2 only a wheel could do that. Buttons and keys work as before.
- **F1 has a page "Display settings":** full screen, window size, VSync, less input lag and the pictures a second. *Less input lag* can cost speed on slow PCs and is off at first. Until you choose, the game runs as before. RecompLauncher has a VSync setting too.
- **Closing the game ends everything it started.** On Linux and macOS compilers could go on for a while after the game was closed, and take power from whatever you did next.

If you come from 1.0.1 or earlier: since [1.0.2](https://github.com/PipeKnight/initial-d-special-stage/releases/tag/v1.0.2) the game starts on Windows from RecompLauncher again where it said "[WinError 50] The request is not supported".

**Coming from an earlier version?** Start the new version the same way and with the same disc image. It sets the game up once more, which takes about as long as the first time, and then removes the old build. Your memory card, quick saves and changed keys stay: they lie outside the part that is replaced.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.4/InitialDSpecialStage-Windows-x64.exe), run it and select the ISO. The [Easy Setup ZIP](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.4/InitialDSpecialStage-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.4/InitialDSpecialStage-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.4/InitialDSpecialStage-Linux-x64.tar.gz) and run `InitialDSpecialStage/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.4/InitialDSpecialStage-macOS-arm64.dmg) and copy InitialDSpecialStage to Applications. The [ZIP](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.4/InitialDSpecialStage-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

You need a graphics card with Direct3D 12 or Vulkan, on a Mac with Metal. Windows downloads its build tools on first use, and so does Linux if the system lacks them; Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/initial-d-special-stage/blob/v1.0.4/README.md#download). Setup compiles the game on your computer and plays the start of a race unseen. This can take tens of minutes. Keep the ISO available for play.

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

The quick menu holds quick saves, picture, resolution, display settings, keys and quit. For analog triggers, launch with `--controls racing-triggers`: right trigger for the accelerator, left trigger for the brake, and the buttons keep working. A wheel layout is available with `--controls wheel`; I have tried it only with a virtual controller in place of a wheel.

### What I tested

**I have not played this version by hand.** A player drove races in Legend of the Streets, story and time attack with 0.1.1 on Windows 11 and said it ran fine, except for the controller. Test programs did the rest on a Linux server, without a real screen:

- **The finished files of this version**, on Linux: the setup from the disc in an empty folder, a start with every setting of RecompLauncher, and the update over 1.0.3, which left memory card, keys and quick save the same. Whole drives with buttons look, sound and run exactly as with 1.0.3. Version 2.00 was set up too, and a recorded story stage runs as before.
- **The folder on Windows, moving and the clean-up**, with the real game and the finished EXE: under Wine, a program that runs Windows programs on Linux. An installation of 1.0.3 was found and updated, and the clean-up left 441 of 1,311 MB. It was moved to another drive, into a folder named "José [2] Ł Ж", and the game started there without a new setup. Memory card, keys and quick save stayed the same. Not tried on a real Windows PC with the game.
- **Triggers and pedals:** the car's speed at a quarter, half, three quarters and full, for accelerator and brake, on versions 1.01 and 2.00. A test program won the third story stage with half-pressed triggers in between. A recorded race with buttons is exactly the same as before. All with virtual controllers.
- **Display settings:** with real keys in a window on Linux, and "Less input lag" and VSync on and off in the real game on an NVIDIA card, without a hang. Without a choice a recorded race is exactly the same as with 1.0.3. I have not measured how much delay the setting saves in this game.
- **Closing the game:** with the real game on Linux, closed and ended by force while three compilers were at work. Before, all three were still there a second later; now none is. Not tried on a Mac with the game.
- **Folder names with special letters**, with 1.0.3: the Windows version set the real game up and started it under Wine in a folder named "José Ł Ж". Not tried on a real Windows PC with such a user name.
- **Less work for the processor**, with 1.0.3: nine whole drives on each of three processor types gave the same pictures and exactly the same sound.
- **The start on Windows**, with 1.0.2: on Windows 11 with a made-up program in place of the game. **Nobody has tried the whole way from RecompLauncher into the game on a Windows PC with the error above yet.** If it still doesn't start for you, please tell me.
- **Not tried:** the change of 1.0.2 for the older shader compiler (FXC), and the progress line with the real download on Windows.
- **Version 2.00**, with 1.0.1: I don't have an untouched disc of it. I used a disc of this version with a translation. The translation had changed two tables of names in the program; with them put back, the program has the checksum that PCSX2 lists for this game. The setup ran with the translated disc and with one that holds the restored program. On both, a test program won the third story stage against Keisuke, saved, started the game again and found the stage won. On the translated disc it also drove the first story stage and a rain race on Akagi.
- **Version 1.01**, with 1.0.1: sixty pictures of a story race are the same as with 1.0.0, and so are fifteen after loading a quick save made before the update. The memory card, the quick save and the keys stayed as they were.
- **The keys of 1.0.0:** pressed one after the other in the game's window, in a race on Akagi and in its pause menu, starting with the key file of 0.1.3.
- **Controllers:** virtual ones only: known, unknown, two of the same model, and one pulled out in a race and put back.
- **A computer without a graphics card:** the program started on Linux, and the note appeared and went away by itself.
- **The game itself**, with 0.1.0 and the builds before it: a test program won the first 18 story stages and drove nine of the eleven courses in unaltered races, all with version 1.01. The game's own code has not changed since 0.1.1, except for the one place that reads the pedals.

The packages for all three systems are built and checked on GitHub's machines without game data.

### Known limits

- **No untouched disc of version 2.00 was tried**, and no "PlayStation 2 the Best" disc. If you have one, I'd be glad to hear how it goes.
- **No real controller was tried with the new layouts.** If yours has buttons that do nothing or a stick that is off, please tell me its model and send me the newest file from the `logs` folder. If it has an X-input mode, that one is known.
- **A real SteamOS, its Gaming Mode, and AMD and Intel graphics are untested.** If it does not work for you there, please send me the newest file from the `logs` folder.
- Nobody has checked a real Mac yet, and I have not tested the start through RecompLauncher myself.
- I have not measured the speed on a slow graphics card. Try 1x if the game is slow.
- The story after stage 19 is untested. Two courses, Momiji and Shiona, were driven only in an altered test.
- Akagi in rain is very dark, and headlights close behind burn the road out to white. I do not know yet whether a console shows the same.
- Of time attack and of cars other than the AE86 I have only seen the first 20 seconds of a drive, and no whole replay. The first use of a new graphics effect can stutter while it is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/initial-d-special-stage/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owners and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/initial-d-special-stage/blob/v1.0.4/README.md) · [Tested routes](https://github.com/PipeKnight/initial-d-special-stage/blob/v1.0.4/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/initial-d-special-stage/blob/v1.0.4/docs/ACCEPTANCE.md)
