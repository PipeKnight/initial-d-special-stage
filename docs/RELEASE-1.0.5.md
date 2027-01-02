**A start window with the settings on Windows, a smoother opening film on a slow disk, and a setup that waits for slow computers.**

### What it is

Initial D: Special Stage (頭文字D Special Stage, SEGA, 2003) for PlayStation 2, compiled on your computer from your own disc. It needs your own **Japanese PS2 disc image (SLPM-65268, version 1.01 or 2.00)** as `.iso`. No game files or BIOS are included. The game's menus and story are in Japanese.

### New since 1.0.4

- **Windows: a window with the settings before the game.** Start the program by double-click and choose your disc image, window or full screen, resolution, VSync, controls and graphics interface in one place. It remembers your choices. A wrong or missing image is named there, and the window stays open. Where it says "As set in the F1 menu", the choice in the game's own menu counts.
- **You can switch that window off.** To see it again, hold Ctrl while you start the program, or start it with `--settings`. Starts from RecompLauncher and with options on the command line stay as they are.
- **The resolution "Auto" no longer gives up too early.** It starts at 2x and goes to 1x if that is too slow. While the game still compiles programs, it is slow for a moment on every computer. Auto took that for a slow graphics card and stayed at 1x until you closed the game. It now ignores such moments.
- **A slow disk no longer holds up the opening film.** The game now reads ahead from your disc image while it plays, on all three systems. The start before the film, and every jump to another place on the disc, still has to wait for a slow disk. With a fast disk you will notice no difference.
- **The setup gives a slow computer all the time it needs.** Until now it stopped preparing after one hour, even if it was still getting on. You could play, but the game then had to compile the missing programs on the way and could stutter. Now it only gives up when nothing has moved for an hour.
- **Mac: Apple's own Python is enough.** With nothing but Apple's Python 3.9, the setup compiled the whole game and then ended with an error. Until now you needed a newer one, for example from Homebrew.
- **Windows: no game inside another game's folder.** The choice of the folder now refuses the folder of another of my ports. If you had later moved or deleted that other game, the memory card of this one would have gone with it.
- **Windows: a faster start on some computers.** With very many PowerShell modules installed, every start could take 10 to 40 seconds longer.
- **The log says more about a slow moment:** whether the game waited for the disk, the graphics card, the screen, or for a program that was not compiled yet. If the game stutters for you, the newest file from the `logs` folder now helps me much more.

If you come from 1.0.3 or earlier: since [1.0.4](https://github.com/PipeKnight/initial-d-special-stage/releases/tag/v1.0.4) you choose the folder for the game on Windows, half a trigger is half throttle with `--controls racing-triggers`, and F1 has a page with display settings.

If you come from 1.0.1 or earlier: since [1.0.2](https://github.com/PipeKnight/initial-d-special-stage/releases/tag/v1.0.2) the game starts on Windows from RecompLauncher again where it said "[WinError 50] The request is not supported".

**Coming from an earlier version?** Start the new version the same way and with the same disc image. It sets the game up once more, which takes about as long as the first time, and then removes the old build. Your memory card, quick saves and changed keys stay: they lie outside the part that is replaced.

### Start here

- **Windows x64:** [Download the portable EXE](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.5/InitialDSpecialStage-Windows-x64.exe), run it and choose your ISO in the window. The [Easy Setup ZIP](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.5/InitialDSpecialStage-Easy-Setup-Windows-x64.zip) contains that same EXE and the RecompLauncher profile.
- **Linux x64:** run the [AppImage](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.5/InitialDSpecialStage-Linux-x64.AppImage), or extract the [tarball](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.5/InitialDSpecialStage-Linux-x64.tar.gz) and run `InitialDSpecialStage/AppRun`.
- **Apple Silicon, macOS 15+:** open the [DMG](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.5/InitialDSpecialStage-macOS-arm64.dmg) and copy InitialDSpecialStage to Applications. The [ZIP](https://github.com/PipeKnight/initial-d-special-stage/releases/download/v1.0.5/InitialDSpecialStage-macOS-arm64.zip) contains the same app and the RecompLauncher profile. The app is ad-hoc signed.

You need a graphics card with Direct3D 12 or Vulkan, on a Mac with Metal. Windows downloads its build tools on first use, and so does Linux if the system lacks them; Linux needs Python 3.9+ and curl. macOS needs [build tools](https://github.com/PipeKnight/initial-d-special-stage/blob/v1.0.5/README.md#download). Setup compiles the game on your computer and plays the start of a race unseen. This can take tens of minutes. Keep the ISO available for play.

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

The quick menu holds quick saves, picture, resolution, display settings, keys and quit. For analog triggers, choose "Controller with the triggers as pedals" in the start window on Windows, "Racing triggers" in RecompLauncher, or launch with `--controls racing-triggers`: right trigger for the accelerator, left trigger for the brake, and the buttons keep working. A wheel layout is available with `--controls wheel`; I have tried it only with a virtual controller in place of a wheel.

### What I tested

**I have not played this version by hand.** A player drove races in Legend of the Streets, story and time attack with 0.1.1 on Windows 11 and said it ran fine, except for the controller. Test programs did the rest on a Linux server, without a real screen:

- **The finished files with the real disc**, on Linux: the setup of version 1.01 in an empty folder with every setting for RecompLauncher, and that of 2.00. An update over 1.0.4, which I interrupted once, left the memory card, the keys and an old quick save exactly as they were. After the update a whole race on Akagi has the same pictures and sound as with 1.0.4, and so has a story stage on 2.00.
- **Windows with the real game: not tried with this version**, neither on a real PC nor under Wine, a program that runs Windows programs on Linux. 1.0.4 was the last one I tried there under Wine. The Windows files hold the same game sources as the Linux ones.
- **A graphics card: not tried with this version.** 1.0.4 was the last one that ran on one.
- **An earlier build of this version**, on Linux: three more whole drives and the list of stages were exactly the same as with 1.0.4.
- **The start window:** a test on GitHub's Windows machine uses it as a player would, with a made-up program in place of the game: choosing an image, every kind of setting, switching it off and bringing it back. **Not tried yet with the real game, and nobody has used it by hand.**
- **The slow disk,** on Linux, with a disk that I slowed down on purpose: every tenth read took much longer. In a window the disk held up the opening film 26 times before, and not once now. A recorded story stage has exactly the same pictures and sound on a normal and on a slowed disk, and so does the film. Not tried with a real hard disk that goes to sleep, nor on Windows and a Mac with the game.
- **Auto:** its rule, with made-up numbers. Not tried in this game on a real graphics card.
- **Apple's Python:** on a Mac at GitHub with Python 3.9.6, the steps of the setup from compiling to the first start, with a made-up program in place of the game. Not tried with the game.
- **The folder of another game and the faster start,** on GitHub's Windows machine with made-up files. I measured the delay on a PC with 300 made-up PowerShell modules, with the same installer but without this game: 40.6 seconds before, 0.5 after.
- **The patient setup:** with a made-up program and a made-up clock. Not tried with a real setup that takes more than an hour.
- **The folder on Windows, moving and the clean-up**, with 1.0.4: with the real game under Wine. Not tried on a real Windows PC with the game.
- **Triggers and pedals**, with 1.0.4: the car's speed at a quarter, half, three quarters and full, for accelerator and brake, on versions 1.01 and 2.00. All with virtual controllers.
- **Display settings**, with 1.0.4: with real keys in a window on Linux, and "Less input lag" and VSync on and off in the real game on an NVIDIA card, without a hang. I have not measured how much delay the setting saves in this game.
- **Closing the game**, with 1.0.4: on Linux, closed and ended by force while three compilers were at work; none is left. Not tried on a Mac with the game.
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
- In an altered test, races with the Cappuccino stopped for good shortly after the start. The test had swapped only the number of the car in the memory of the game, and that may be the reason. I have not yet tried this car chosen in the menu. If a race ever freezes for you, please tell me the course and the car.
- The story after stage 19 is untested. Two courses, Momiji and Shiona, were driven only in an altered test.
- Akagi in rain is very dark, and headlights close behind burn the road out to white. I do not know yet whether a console shows the same.
- Of time attack and of cars other than the AE86 I have only seen the first 20 seconds of a drive, and no whole replay. The first use of a new graphics effect can stutter while it is compiled.

If something is wrong, please [open an issue](https://github.com/PipeKnight/initial-d-special-stage/issues) with your system, your graphics card and the newest file from the `logs` folder. Please do not post disc data.

The icon is the game's official cover art. It belongs to its owners and is not covered by the MIT licence.

I use AI coding tools to help implement and test the port.

[Setup and controls](https://github.com/PipeKnight/initial-d-special-stage/blob/v1.0.5/README.md) · [Tested routes](https://github.com/PipeKnight/initial-d-special-stage/blob/v1.0.5/docs/STATUS.md) · [Checks and limitations](https://github.com/PipeKnight/initial-d-special-stage/blob/v1.0.5/docs/ACCEPTANCE.md)
