**A small update:** the game answers when you start it twice, the setup shows what it is doing, and the processor has a little less work.

### What it is

Initial D: Special Stage (頭文字D Special Stage, SEGA, 2003) for PlayStation 2, compiled on your computer from your own disc. It needs your own **Japanese PS2 disc image (SLPM-65268, version 1.01 or 2.00)** as `.iso`. No game files or BIOS are included. The game's menus and story are in Japanese.

### New since 1.0.2

- **Starting the game twice:** the second start now says that the game is already running. Before, it waited with nothing on the screen until you closed the first one, and looked like a game that doesn't start.
- **Closing the setup in the middle** no longer leaves compilers running in the background. The next setup goes on where it stopped.
- **Windows:** the setup no longer stops when the name of a folder on the way to the game's data has certain letters, for example when your user name is Łukasz or Иван.
- **The setup shows what it is doing** in the last long step too, and every slow step of the compiler appears by itself.
- **A little less work for the processor:** 3 to 6 % in the four races I counted, drawing not included. Pictures can differ from 1.0.2 in single dots, which you won't see while playing.

If you come from 1.0.1 or earlier: since [1.0.2](https://github.com/PipeKnight/initial-d-special-stage/releases/tag/v1.0.2) the game starts on Windows from RecompLauncher again where it said "[WinError 50] The request is not supported".

**Coming from an earlier version?** Start the new version the same way and with the same disc image. It sets the game up once more, which takes about as long as the first time, and then removes the old build. Your memory card, quick saves and changed keys stay: they lie outside the part that is replaced.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.3/InitialDSpecialStage-Windows-x64.exe), run it and select the ISO. The [Easy Setup ZIP](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.3/InitialDSpecialStage-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.3/InitialDSpecialStage-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.3/InitialDSpecialStage-Linux-x64.tar.gz) and run `InitialDSpecialStage/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.3/InitialDSpecialStage-macOS-arm64.dmg) and copy InitialDSpecialStage to Applications. The [ZIP](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.3/InitialDSpecialStage-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

You need a graphics card with Direct3D 12 or Vulkan, on a Mac with Metal. Windows downloads its build tools on first use, and so does Linux if the system lacks them; Linux needs Python 3.10+ and curl. macOS needs [build tools](https://github.com/PipeKnight/initial-d-special-stage/blob/v1.0.3/README.md#download). Setup compiles the game on your computer and plays the start of a race unseen. This can take tens of minutes. Keep the ISO available for play.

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

- **The finished files of this version**, on Linux: a whole setup in an empty folder, every setting of the launcher, and an update from 1.0.2 that left the memory card, the keys and the quick save as they were. A whole race sounds exactly the same as in 1.0.2. The resolution changed from 1x to 2x and back in the middle of a race.
- **Starting twice and closing the setup:** with the real game on Linux. On Windows 11 only with made-up programs. The Windows version refused a second start under Wine, a program that runs Windows programs on Linux, while the real game ran.
- **Folder names with special letters:** the Windows version set the real game up and started it under Wine in a folder named "José Ł Ж". The same test without the fix stopped with an error. Not tried on a real Windows PC with such a user name.
- **Less work for the processor:** nine whole drives on each of three processor types (AVX2, SSE4.1 and SSE2). All three give the same pictures and exactly the same sound. Against a test build without this change, 258 of 391 pictures differ in single dots, and nothing is missing or in another place.
- **The start on Windows**, with 1.0.2: on Windows 11 with a made-up program in place of the game. **Nobody has tried the whole way from RecompLauncher into the game on a Windows PC with the error above yet.** If it still doesn't start for you, please tell me.
- **Not tried:** the change of 1.0.2 for the older shader compiler (FXC), and the progress line with the real download on Windows.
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

[Setup and controls](https://github.com/PipeKnight/initial-d-special-stage/blob/v1.0.3/README.md) · [Tested routes](https://github.com/PipeKnight/initial-d-special-stage/blob/v1.0.3/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/initial-d-special-stage/blob/v1.0.3/docs/ACCEPTANCE.md)
