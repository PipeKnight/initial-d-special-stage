# Development status

## 2026-12-24 · Original disc: sixteen story stages won, all eleven courses driven

Everything in this section was measured on the Japanese original on the Linux server, with the current build. [Version 0.1.0](https://github.com/PipeKnight/initial-d-special-stage/releases/tag/v0.1.0) was built from `c885d57`. What came after it for [0.1.1](https://github.com/PipeKnight/initial-d-special-stage/releases/tag/v0.1.1) is listed [below](#build-of-25-december-for-011-fixes-from-the-sibling-projects).

### Image

| | |
| --- | --- |
| Source | 30-part RAR release from 2007, all parts match its CRC list |
| Image | 1,861,222,400 bytes, SHA-256 `51f436c3ac9e8291b5a2c2fcb37b31f4b255cc70aab10fccec078c320afe30bb` |
| Volume | created 26 May 2003, 105 files |
| SYSTEM.CNF | `SLPM_652.68`, version 1.01, NTSC |
| Boot program | 4,455,596 bytes, entry `0x100008`, SHA-256 `af2ae3185348cd6824f4f18e1c292f7a7cd51419e9ca897a2796799bb100f2c9`, PCSX2 CRC `B9FA5764` |

The hash has not been compared with an independent disc database.

**There are two program versions under this number, 1.01 and 2.00** (compared on 28 December 2026). The Russian translation is made from a 2.00 disc. Both programs have 306,594 words of code. With the addresses masked, 4,636 of 4,663 functions are the same, 94% of the words; 27 functions changed, and the rest only moved. An earlier note here said the two differ in a third of all words: true of the raw words, but nearly all of that is moved addresses. The programs for the vector units are the same in both.

**The original 2.00 program could be restored.** The translation changed only two tables of names in the program, 129 words. With the tables of 1.01 put back, the program has the CRC `A62EBC2C`, the one PCSX2 lists for this game, and the SHA-256 `a4d4587c50697057895f7b8183eca0abe5638910e0eeff7acf0dc642e74d2a80`.

**This version still has its compiler debug data.** [debug_info.py](../tools/debug_info.py) reads 2,080 named functions with exact ranges, 1,200 variables and the structures. The 2.00 program has none. Names stay in `local/`.

### Build

311,435 instructions, 3,810 functions, 26,879 dispatch entries, 81 units. Runner SHA-256 `16111fb5e3f16da4b34eca71fdb163c9ecf5f5b738a1b8805756d533dbf54594`.

* 289 entries are seeded: 281 from the pointer scan and the 8 functions in the debug data that neither pass had found.
* 146 seeds are rejected and 5 unsupported-instruction stops remain. None was reached.

### Build of 24 December: 30 more shared fixes

The runtime now carries the fixes that the sibling projects share, 100 patches in all ([order.txt](../patches/order.txt)), and builds for AVX2, SSE4.1 or SSE2 (`build.py --cpu`, by default the best this computer has). The results below this section come from the earlier build unless they say otherwise. The AVX2 runner, SHA-256 `7cebbe77294efc5f04103acbb67086cfc0d747b46cfd624f7873d49999036b43`, was compared with it:

| Check | Result |
| --- | --- |
| Software, 1,200 frames each of Akagi in rain and Myogi race 4 from saved states | memory, guest cycles and pictures identical |
| Software, boot to menu | 28 of 28 pictures match the reference |
| Cold start to the result of story stage 1, 12,480 frames | same guest cycles, no missing code |
| Vulkan, the same two scenes, 30 pictures each | cycles and 25 s of sound identical; 47 of 60 pictures identical, the others within 4 pixels over 8 levels |
| Vulkan against software, rain | at most 1 of 255 levels in the 4 pictures compared; before, single dots were off by up to 34 |

The SSE4.1 and SSE2 runners were built from the same translation. On Vulkan, 1,200 frames of Akagi in rain give the same memory, guest cycles and 12 pictures as AVX2.

The dots were ends of lines, which `gpu-line-rounding` now places like the software renderer. No picture showed a change from the other fixes: they concern cases this game has not been seen to reach.

Left out on purpose: `gs-native32`, `intel-dx12-draw` and `parallel-draw`, which are not fitted to this stack yet; `achievements` and its bracket fix, which wait for one decision for all projects; and the two multitap patches, since nothing here is known to use one. `pad-pedal-range` alone changes nothing here, because the game takes the buttons [as switches](#pedals); the [trigger pedals](#trigger-pedals) use it.

**No VU0 programs.** The translated code never calls one, and none ran in the two scenes above.

### Build of 25 December for 0.1.1: fixes from the sibling projects

* **A computer without a usable sound driver.** 0.1.0 stops at once ("Audio target ... not available"). With [sound-driver.patch](../patches/sound-driver.patch) the game says so in the log and runs without sound: 400 frames to the end with a driver name that does not exist. [silent-clock.patch](../patches/silent-clock.patch) keeps the right speed in that case. Both come from the Battle Gear 3 port and have their own tests, now part of the package check.
* **Full screen on Linux without a window manager** showed only a part of the picture. [fullscreen-guard.patch](../patches/fullscreen-guard.patch) from the Enthusia port takes a borderless window there. Its test passes on a virtual screen with and without a window manager. Not tried on a real screen.
* **Slow uploads to the graphics card.** The new form of [host-uploads.patch](../patches/host-uploads.patch), now from the Battle Gear 3 port, also notices small slow uploads and moves the textures to ordinary memory as well. In that port, which could repeat the real fault, a race without the speed limit ran at 8.0 and 12.5 pictures a second after such a start with the form before, and at 70.3 and 59.8 with this one. I have never repeated the fault in this game. Here uploads were only slowed on purpose, once the textures and once the others, from the first on: the runner changed over both times, and pictures, cycles and memory of 700 frames on Akagi at 2× stayed the same. Against the build before, they are the same at 1× and 2× too. The patch's own test is part of the package check.
* **The packages** choose the runtime's source files by one rule, which the packer and the checks share (from the Enthusia port). A source that includes a file left behind now stops the packing.
* **Nothing else changed.** Against the runner of 0.1.0, arcade races on Akagi, Irohazaka and Myogi, 700 frames each at 1× and 2× on the graphics card: all 28 pictures of each of the six runs, the cycles and the whole memory at the end are the same.

### Results

* **Race.** [first-race-win.inputs](../tests/first-race-win.inputs) goes from a clean boot through menus, story and briefing, drives the tofu delivery on Akina to its goal and opens the result: CLEAR, 1'58"750, water 61%, rank C. No missing code in 12,480 frames.
* **Story stage 2**, Akina downhill within 220 seconds: CLEAR, 3'15"288, rank B ([story-stage-2.inputs](../tests/story-stage-2.inputs)). Replayed from a cold start on Vulkan with pictures.
* **Story stage 3**, the first rival: pass Keisuke within two minutes and lead by 40 m. CLEAR, 0'57"033, 41.5 m ahead, rank B ([story-stage-3.inputs](../tests/story-stage-3.inputs)). Replayed from a cold start on the software renderer. Unlocked music and cars were announced after both stages.
* **Story stage 4**, the second half of the Akina downhill, first to the goal against Keisuke: CLEAR, 1'38"818, 20.8 m ahead, rank C ([story-stage-4.inputs](../tests/story-stage-4.inputs)). Replayed from a cold start on the software renderer; pictures from just before the goal on. The game then saved.
* **Story stages 5 to 16**, played one after another by [story.py](../tools/story.py) from the save after stage 4, in one unbroken chain of saved states ([story-stages-5-16.inputs](../tests/story-stages-5-16.inputs)). Among them: make Iketani faint by sliding (5), Ryosuke (9, won by 312 m), the first locked course, Usui in full (10), Myogi in full in rain (11), and Shomaru there, back and there again against Wataru (16). No missing code. On 24 December the chain was replayed on the AVX2 build from power-on in one piece, with the recorded buttons alone: 180,460 frames, stages 5 to 16 won, no missing code, no new vector program. That run drew only around its captures.
* **Story stage 17**, Irohazaka against Kyoichi, where being passed once ends the race: won on 25 December, about 46 m ahead at the goal, and the game went on to stage 18. The search found it in sections of 450 frames from the state after stage 16 ([story-stage-17.inputs](../tests/story-stage-17.inputs)). No missing code, no new vector program. The car touched walls on the way. These buttons were not yet replayed in one piece from power-on.
* **Story stage 18**, the same mountain again: won on 25 December. Three whole races with one line each were lost, the search in sections won without going back once ([story-stage-18.inputs](../tests/story-stage-18.inputs)). No missing code, no new vector program. Not yet replayed in one piece either.
* **The story was driven up to stage 18, and testing it stops there.** Playing it to the end is not part of acceptance, and stages 5 to 18 needed no code or vector program beyond the 48 prepared. Stage 19, a run against the clock, was cleared too: the game showed CLEAR and went on to the next scene. My test stopped in that scene, so the start of stage 20 was not seen. All later stages are untested.
* **Arcade mode, Myogi races 3 and 4**, both at night, can be chosen without winning races 1 and 2. Three laps each with the AE86: race 3 won, about 120 m ahead ([myogi-race-3.inputs](../tests/myogi-race-3.inputs)); race 4 finished in time but lost, about 80 m behind ([myogi-race-4.inputs](../tests/myogi-race-4.inputs)). Both replay from a cold start; the last seconds were captured after a run that skipped drawing. A run with pictures all the way was stopped by its time limit around the finish of each race, with the same lap times.
* **Other arcade courses**, one race each with the AE86, each replayed from a cold start with pictures from just before the goal on:

  | Race | Conditions | Result | Inputs |
  | --- | --- | --- | --- |
  | Usui 4 | night, rain | finished, lost | [arcade-usui-4.inputs](../tests/arcade-usui-4.inputs) |
  | Akagi 2, downhill | day, rain | won | [arcade-akagi-2.inputs](../tests/arcade-akagi-2.inputs) |
  | Happogahara 1 | night, dry | won | [arcade-happogahara-1.inputs](../tests/arcade-happogahara-1.inputs) |
  | Irohazaka 1 | day, dry | finished, lost by a quarter second | [arcade-irohazaka-1.inputs](../tests/arcade-irohazaka-1.inputs) |

  Akagi race 3, uphill at night, was driven until time ran out at three quarters of the course. The program's table holds 34 arcade races and marks rain in only two of them, the two above. Eight are on five further courses that are not selectable yet; those are untested.
* **Open: rain at Akagi is very dark.** Not verified against a console. Vulkan and software agree (30 pictures, at most 34 of 255 levels and 6 pixels per picture off by more than 8), and so do compiled and interpreted vector programs. That rules out one renderer or a compiled program as the cause, not an error common to all.
* **Open: headlights burn the road out to pure white** when a rival follows closely, for example in stage 16. Seen with everything drawn, in software. Not verified against a console.
* **Opening film.** It plays to its end and the title screen follows. The file holds 106.5 s of picture and 106.3 s of sound; the recording has sound for the same 106 s, with no sample at full scale. Pictures were taken once a second. Nobody has listened to it or checked lip or beat timing.
* **Losing.** Time up was seen on the translation and here in Myogi, and losing at the finish in Myogi race 4.
* **Replay.** The game's own replay of the race starts and pauses. It was not watched to the end.
* **Save.** The game formatted a blank card, saved, and loaded it by itself at the next start. A card saved after the race shows stage 1 with rank C and stage 2 open after a cold start; a card saved before it shows stage 1 only. The same was done after stages 2, 3 and 4: the last card shows ranks C, B, B and C with stage 5 open. After stage 16 the game saved again (24 December, AVX2 build); a cold start with that card lists stages 1 to 16 with their ranks, and stage 17 is open. Formatting and the card saved before the race were run on the previous build, which lacked 8 entries; the save after the race and the reload were repeated on this one with identical pictures (80 of 80).
* **Repeatability.** 97 of 97 pictures up to the goal are identical in two clean boots on two builds (Vulkan, RTX 4000 SFF Ada, 1×).
* **Renderers.** Software and Vulkan take the same number of guest cycles. Pictures differ by at most 2 of 255 levels over 28 from boot to menu and 3 of 255 over 5 in the race. Software hashes: [menu.sha256](../tests/menu.sha256), inputs in [menu.inputs](../tests/menu.inputs).
* **Renderers, Myogi races 3 and 4.** From one saved state each, 30 pictures over the first 25 seconds of driving: Vulkan and software differ by at most 15 of 255 levels, with at most 2 pixels per picture off by more than 8. The top two rows are lit on both and differ by at most 1.
* **Sound.** The 208-second recording of that run has sound throughout, apart from the silent loading and logo screens. 0.04% of samples are at full scale. Nobody has listened to it.

**Not tested.** Stages after the sixteenth, the other 26 arcade races (eight on courses that are still locked), time attack, listening to the sound, analog input and wheel, Windows and macOS.

### Setup and packages

The player's setup, the packages and their checks follow the pattern of my other PS2 ports (Racing Battle, d7101c5).

* **Vector programs.** Up to 1.0.1 the setup played the first 20 seconds of two arcade races unseen, Akagi 2 in rain and Myogi 4 at night: [prepare-rain.route](../tests/prepare-rain.route) and [prepare-night.route](../tests/prepare-night.route), 7,900 frames each from power-on without a memory card. Started from an empty set they asked for 42 and 44 programs, together for exactly the 48 known ones. Since 1.0.2 the setup compiles every program that it finds in the boot program and plays only the race in rain, see [Vector programs](#vector-programs).
* **Package contents**, unpacked on Linux: the tools build and run a small made-up program, reuse its vector programs on the second start, and pass the controller tests for the classic, racing trigger and wheel layouts.
* **Setup from the disc**, through the packaged entry point on Linux, with the launcher's arguments and a folder name with spaces and brackets: a wrong file is refused, the game is translated and compiled, every vector program is prepared and found again by the next start. Then the game starts with each setting of [recomplauncher.json](../recomplauncher.json), without a real screen and in software. Everything together took 8 minutes on a busy computer and 254 MB.
* **Package files.** [Run 51643114152](https://github.com/PipeKnight/initial-d-special-stage/actions/runs/51643114152) built them for Windows, Linux and macOS from `9e3f021` at the first attempt. On each system the entry program starts, lists its options and refuses a wrong image; the packaged tools build and run the made-up program; and all packages hold the same sources.
* **Release build.** A manual start of the package workflow with a version builds the files without "-dev", collects them with their checksums, attests where they come from and verifies that. It publishes nothing. It signs only on `main` or, from 1.0.4 on, on a branch named `release-VERSION` after that very version, so the signed files can be checked before `main` names the new release. The version stands in `tools/package.py` only. The launcher profile now lies at the top of the AppImage and the tarball too; run 51643114152 was made before that, so RecompLauncher would not have found it on Linux. [LAUNCHER.md](LAUNCHER.md) lists the launcher features with their evidence.
* **The AppImage with these changes**, built here from `2cf4d0b`, went through the same setup from the disc and started with every launcher setting.
* **Trial build of version 0.1.0.** [Run 51644703866](https://github.com/PipeKnight/initial-d-special-stage/actions/runs/51644703866) built, compared and signed all files from `2cf4d0b`. They still carry my drawn icon. The signed AppImage set the game up from the disc, refused a wrong file and started with every launcher setting.
* **Icon.** The packages now carry the game's official cover instead of a drawing; [ICON.md](../packaging/ICON.md) names the owners and the source. The larger icon needed `tools/launcher_zip.py` to read the Windows program in the checks. The change comes from my Bomberman Kart port.
* **Windows package under Wine.** The EXE of the trial build stopped at once, because this Wine has no .NET. What it does after that was run by hand: the files it unpacks, with the Python, Clang, CMake and Ninja that its installer names. They recognised the disc, refused another game, built the runner and compiled all 48 vector programs in 12 minutes, and the game ran 2,600 frames from power-on into the opening film (software renderer, pictures looked at). The build tools and three libraries were put in place beforehand, so the downloads were not tested.
* **Release 0.1.0** (`c885d57`). The finished AppImage set the game up from the disc, refused a wrong file and started with every launcher setting (Linux, no screen).
* **Preparing the graphics card** (from the Kaido Battle 2 port, for 0.1.1). A first start showed a black window until the driver had compiled the shaders for all four resolutions. The setup now does this at its end, by drawing two pictures without a window, and the driver keeps the result. Measured on Linux with an RTX 4000 SFF Ada on a busy computer, each time with an empty shader cache: the first picture came after 20.5 and 21.3 seconds without the step, and after 3.3 and 2.2 seconds with it. The step took 20.3 and 12.5 seconds. With the graphics card hidden, the setup said so and still finished. Other cards, Windows and macOS are not tested. A driver update empties the cache, and the wait comes back once.
* **Release 0.1.1** (`9cd90f0`), tried with the finished AppImage on Linux. In an empty folder it refused a wrong file, set the game up from the disc and started with every launcher setting. Set up over 0.1.0, which had been started with the save after stage 16, it left the memory card and the key settings byte for byte the same, also after a start, and removed the old compiled game. The updated game shows stages 1 to 16 with their ranks and stage 17 open. In a window on the graphics card (virtual screen) I looked at 36 pictures from 3,000 frames after power-on: loading screen, logos, warning text and opening film look right. Quick saves made by 0.1.0 were not tried.
* **Linux without build tools** (for [0.1.2](https://github.com/PipeKnight/initial-d-special-stage/releases/tag/v0.1.2); `tools/linux_tools.py`, after WRC: Rally Evolved Recomp). A player on SteamOS could not install the game. With only the programs of a published SteamOS package list in reach, 0.1.0 and 0.1.1 stopped with "Clang (clang++) is missing" and left no log. The setup now fetches a locked set of packages. In the same surroundings the whole setup ran in 332 seconds: 48 vector programs ready, no header of the test computer used, at most 1.4 GB of memory for all processes and 350 MB for one compiler. The game takes SDL2, the Vulkan loader and the graphics driver from the system. It also started with the set's SDL2, for systems without one. 36 pictures of 3,000 frames in a window on an NVIDIA card look right. A system with its own tools fetched nothing, and both builds gave the same 17 pictures over 1,700 frames. Checked besides: no internet, a broken and a damaged download, too little space. In these runs the packages came from a copy. The real download was tried by itself: 110 files with the listed checksums; it went on after a cut connection at 90 MB and after the setup was killed at 202 MB. The first build of 0.1.2 failed its trial in a folder with `[2]` in its name; now the whole setup and a start of 600 frames pass in `Initial D: Special Stage (SD) & [2], it's #1`. For that the tools move to `~/.local/share` if the path has such characters, and [any-folder.patch](../patches/any-folder.patch) protects the paths in the runtime's own build steps, which failed with any compiler. A `;` in the path is not possible with CMake. Not tested: a real SteamOS, Gaming Mode, a Radeon card, a read-only system.
* **Release 0.1.2** (`09b598f`), tried with the finished packages on the Linux server. Set up over 0.1.1, it left the memory card with the save after stage 16 and the key settings byte for byte the same, also after a start, and removed the old compiled game; the stage list shows stages 1 to 16 with their ranks and stage 17 open. The setup with only SteamOS's programs in reach passed in `Initial D: Special Stage (SD) & [2], it's #1`, with the build tools from a copy; 39 pictures of a start in a window on an NVIDIA card look right up to the opening film. The game starts with every launcher setting. The Windows EXE ran under Wine with Wine-Mono: it accepts the original disc, refuses another game and goes on to the setup, which ends there because Wine has no PowerShell.
* **On a real Windows PC**, a player set 0.1.1 up on Windows 11 and played races in Legend of the Streets, story and time attack (report at RecompLauncher, 26 December). Their controller did not work, see the next point.
* **Controllers without a known layout** (for 0.1.3; [pad-layout.patch](../patches/pad-layout.patch)). SDL had no layout for the player's 8BitDo pad, which Windows shows as 6 axes, 24 buttons and a hat, and the runner ignored it. It now gets the usual layout for its shape and joins at its first button. Test `ps2padtest` with SDL's virtual pads: with the window code of 0.1.2, 63 of 155 checks fail; with the new code none, in the classic, racing trigger and wheel layouts, and the checks of ordinary pads are unchanged. In the running game, a virtual pad of that shape shows both messages on the picture and its first button accelerates the car. Not tested with a real pad; the places of buttons and triggers are the usual ones and can differ on a model.
* **Memory card writes** (for 0.1.3; the changed `ps2-native-recomp-z-card-write.patch` from the WRC: Rally Evolved port, `fb5f1d4`). The card is copied for the writer in 32 parts instead of all in one frame. From a saved state in the race of stage 16 to its end and through the save, the old and the new runner give 68 identical pictures. Their cards differ in 21 bytes on 3 pages: time stamps and their checksums. The game pauses inside a save, so the card file is written twice. Ended by force after the first write, the game calls its data damaged at the next start, with the old runner as with the new one; the card from before the save lies in `card.backups`. Ended by force after the second write, the save loads.
* **[Release 0.1.3](https://github.com/PipeKnight/initial-d-special-stage/releases/tag/v0.1.3)** (`c7128b5`, 26 December 2026), tried with the finished packages on the Linux server. Set up over the published 0.1.2, the AppImage left the memory card with the save after stage 16, the key settings and a quick save byte for byte the same, also after a start, and removed the old compiled game; the stage list still shows ranks. Started in a window on an NVIDIA card (virtual screen), the pictures look right from the loading screen to reading the memory card. The quick save that 0.1.2 made before a race on Akagi loads there, and the race runs on. With that installation, a virtual pad with the shape of the player's joins as player 1 and drives the car to 111 km/h. The Windows EXE ran under Wine with Wine-Mono: it accepts the original disc, refuses another game and goes on to the setup, which ends there because Wine has no PowerShell. The macOS packages were only compared: the app in the DMG is the one in the ZIP.
* **The community's list of controllers** (for 1.0.0; [pad-list.patch](../patches/pad-list.patch)). [SDL_GameControllerDB](https://github.com/mdqinc/SDL_GameControllerDB) is part of the packages, unchanged. It is asked only about a pad that SDL does not know; a pad that works keeps its layout. Exactly this version of a model counts most, then another version of it, then the same model on another connection. Without the file, the game runs as before. Test with SDL's virtual pads: for all 71 Windows entries of 8BitDo pads, every button, hat and axis that the entry names arrives in the right place, and two pads of one model that are connected together both join (154 checks). The second one was left out at first; the correction comes from the Bomberman Kart port (`eb7936a`), and without it that check fails. In a race, a virtual pad drives the car with the layout of a changed entry that differs from the usual one. Not tested with a real pad.
* **Controllers that come back** (for 1.0.0; [pad-ports.patch](../patches/pad-ports.patch) from the Rumble Racing port, `a50c700`, with the switch `PS2_PAD_EMPTY` of the Wangan Midnight port, `a9f7999`; the place of its test in the file differs). A controller gets the port it had. The patch can show the game an empty port 1 for a moment, so that it pauses when the first player's controller is gone. This game does not pause: in a race on Akagi it went on, without throttle, with the port empty for 30 frames and for 400, and then set the controller up again. So the start leaves the empty moment out. With that, a pad that is back after 70 frames accelerates at once. Pad test with the patch: 180 checks in the classic layout, 182 with racing triggers, 22 with the wheel, none failed.
* **Started by RecompLauncher on Windows** (for 1.0.0, from the Wangan Midnight port, `ea6e309`). RecompLauncher does not hide the console of a game it starts, so an empty console window stood beside the game. The EXE now lets go of it when started with `--direct` and nobody else uses that console. Tried under Wine with a small program in place of the launcher, Python and the game: with the EXE of 0.1.2 the console stands beside the game the whole time, with the new one never; output and exit code arrive the same.
* **Computers without a usable graphics card** (for 1.0.0; [no-software-card.patch](../patches/no-software-card.patch) from the Enthusia port, `1cda224`, with the correction of the Wangan Midnight port; its check is in `tools/check_package.py`). A player of Enthusia has an Intel chip of 2013 without Direct3D 12 or Vulkan on Windows. The runner took Microsoft's Basic Render Driver, a graphics card that a program only plays, and crashed inside it before the game began. This port chose its card the same way. Now such a card is passed over, the runner's own software renderer draws, and a note over the picture names the cause for 12 seconds; the setup says it too.
  * Tried on Linux with this port's runner and a small program instead of the game: without any driver, with a software driver (lavapipe), and with that driver asked for by name, it starts with the software renderer and the note. With `PS2_GPU_SOFTWARE_ADAPTER=1` it takes the software driver as before; tests that draw with lavapipe need that setting now. An NVIDIA card is used as before. The runner without the patch takes the software driver.
  * In its first form the note never went away: it was still there after 33 seconds. In the corrected form it goes when its time is up and stays away in 50 seconds of pictures, also after a controller message that followed it. After F1 was open for 22 seconds it came back for the rest of its time and then went for good.
  * The crash itself was not reproduced, by either port, and this port has not been tried on such a computer.
  * It is too slow to play. In a race on Akagi in rain the runner needs about 440 million processor cycles for a picture with the software renderer (efficiency cores, 300 pictures). Two cores at 1.7 GHz have 3,400 million a second in all: fewer than 8 pictures a second instead of 60. This is counted, not measured on such a computer.
  * On a Mac, the step of the setup that prepares the graphics card asked for a Metal window without a screen, which SDL does not offer, and went on without it (correction from the Enthusia port, `e49ca32`). Not yet seen on a Mac.
* **Default keys for driving** (for 1.0.0; [driving-keys.patch](../patches/driving-keys.patch) from the ports of WRC: Rally Evolved, `e4bf165`, and Wangan Midnight, `b0cf188`, with a table for this game). Each button was pressed in a race on Akagi first: Cross accelerates, Square brakes, L1 and R1 change gear, R2 changes the view, Start pauses. L2, L3, R3, Select, Circle, Triangle, the right stick, and up and down do nothing there, so the arrow keys cannot be pedals. In the car selection, Cross and Circle choose, Triangle and Square go back. Real key presses in the window of the finished game, which began with the key file of 0.1.3, did all of this: W, Space, S, B, Q, E, C, A and the right arrow in the race; Escape and P opened the pause menu, the arrow keys moved in it, Enter and X went back to the race. Backspace does nothing in that menu, because Triangle does nothing there.
* **How to leave the game** (for 1.0.0; [start-hint.patch](../patches/start-hint.patch) from WRC: Rally Evolved, `19a9c44`). "F1: menu and quit" stands over the picture for five seconds, once per start. In pictures of the first 14 seconds of the finished game it stood over the black loading screen, clear of the "Now Loading" text, and was gone before the notice about the memory card.
* **A line in the log for each slow second** (for 1.0.0; [slow-seconds.patch](../patches/slow-seconds.patch) from Enthusia, `72d2637`, in the form of Kaido Battle 2): the load of the processor, and how often and how long the program waited for values from the graphics card.
* **A setup that goes on** (for 1.0.0, from Wangan Midnight, `b0cf188`). When the vector programs could not be prepared, the whole setup failed although the game was built. Now it finishes, and the game compiles them while it runs. A unit test covers it with programs that fail; it was not forced in a real setup of this game. Since 1.0.2 the programs that were finished before the failure stay; until now they were thrown away. The step now also counts the programs that were made and not the places asked for (found by my Battle Gear 3 port, `62633fa`): a place that cannot be compiled would have been reported as a failed preparation. On the discs of 1.01 and 2.00 and the translated one every place could be compiled, so 1.0.1 never met this.
* **Version 2.00 and changed programs are accepted** (for 1.0.1; [entries.py](../tools/entries.py)). Versions 0.1.0 to 1.0.0 refused every program but that of 1.01, original discs of version 2.00 included. Now a program is recognised by its code alone, so changed names or texts do not matter. For changed code, the known places where code begins are looked for by the sixteen instructions there, with addresses masked; the lists of 1.01 and 2.00 find each other completely this way. What is not found is translated when the game first needs it. Tried on 28 December 2026 with the scripts of the package:
  * *Version 2.00*, on the translated disc and on one with the restored original program: setup, all 48 programs for the vector units prepared, story stage 3 won against Keisuke ([story-stage-3-v200.inputs](../tests/story-stage-3-v200.inputs)), saved, started again, and the stage list shows it won. No code was missing. The presses recorded on 1.01 do not win on 2.00; why was not looked into.
  * *Version 1.01*: 60 pictures of story stage 2 and 15 after loading an old quick save are the same as with 1.0.0. An update over 1.0.0 left every file of the player as it was.
  * *A 1.01 program with changed code*: only 99 places were found, and the beginnings of two races needed nothing more. With an empty list the game stopped after 378 frames without the translation during play; with it, the same beginnings of two races ran, and it waited 36 times, some 1.6 seconds each.
* **Quick saves for each disc** (for 1.0.1). A quick save holds the game's code and places on the disc, so it fits one disc only. The original 1.01 program keeps the old folder; every other disc gets one of its own. The memory card is shared, and 2.00 reads the card of 1.01.
* **A refused disc is described in the log** (for 1.0.1; [disc_report.py](../tools/disc_report.py) from the Wangan Midnight port, `c242b92`): volume, version and checksums. Tried under Wine and on Linux with another game.
* **A cut disc image is refused** (for 1.0.2; the check of my Kaido Battle 2 port, `215a8cf`, after a finding by João Alano in [moesuito/gt4-staticrecomp](https://github.com/moesuito/gt4-staticrecomp), `516e58a`; no code taken). Every file of the disc has to lie inside the image. The images of 1.01, of the translated 2.00 disc and of the one with the restored 2.00 program are accepted, also without the empty sectors at their end. With one sector or 256 MB less they are refused. The setup named the missing file for a copy of 1.01 cut off after 1,500 MB.
* **Cancelled alarms of the I/O processor are forgotten at once** (for 1.0.2; [alarm-cancel.patch](../patches/alarm-cancel.patch) from my R: Racing Evolution port, `8d5850f`, unchanged, after a finding and its correction by João Alano in [moesuito/gt4-staticrecomp](https://github.com/moesuito/gt4-staticrecomp), `3254ddb`, MIT). They used to stay in memory for ever. `ps2alarmtest` fails without the patch (202,160 bytes left after 10,000 cancelled alarms) and passes with it (140 bytes). This game shows no gain: in story stage 1, a time attack in rain and the start, saved states are as large as before, and 160 pictures and the cycles are the same. A state saved by the runner before the patch loads and goes on the same.
* **More progress in the long steps of the setup** (for 1.0.2). A player of another of my ports took a standing 5 % for a hang and closed the setup. Three steps stood still: the translator, the vector programs, and on Windows the download of the build tools. Now each reports what is finished. In a complete setup on Linux with two compile jobs, before the translator reported its steps too, the vector programs took 238 seconds and were never more than 24 seconds without news. The Windows script was tried in Windows PowerShell with small made-up archives, not with the real download. The rest of the unseen race still reported nothing in 1.0.2: 52 seconds in the setup of the finished files.
* **The unseen race shows how far it is** (for 1.0.3). After five seconds without other news the setup says "Playing the start of a race unseen, picture 4400 of 7900". It reads that from the names of small pictures that the game saves every 100 frames, and deletes them. In a complete setup on Linux with two compile jobs, the vector programs and the race were never more than 15 seconds without news; the longest pause of the whole setup was 43 seconds, for one large file of the game. The race takes the same number of processor cycles of the PS2 with and without the pictures and 0.2 % more instructions.
* **Windows players choose the folder of the game** (for 1.0.4; [GameFolder.cs](../packaging/GameFolder.cs) from my port of The Fast and the Furious, `7339adb` and `bfea995`). A player asked for another place than drive C. The first start by double-click asks, shows the free space and suggests a folder beside the program. An installation of 1.0.x is found where it is. `--move`, or Shift at the start, moves everything. Temporary files are in the same folder now. A finished build no longer depends on the folder of its compiler, so it stays valid after a move. Nothing moves while the game or its setup runs, also when only the game itself is left without its start program (`aef3831`). With `--data-dir`, as RecompLauncher starts the game, nothing changes. [windows_folder.py](../tests/windows_folder.py) tests it on Windows without a disc.
* **Under Wine the setup works in a folder whose path has square brackets** (for 1.0.4; from my Rumble Racing port, `56c21ec`). CMake reads its own folder as a pattern and then finds no compiler. Until now the program passed the folder's short name. On a real Windows that helps, as Rumble Racing measured on GitHub, so players were not affected; under Wine CMake gets the long name again. Now it runs from a copy. The fault was seen with the real disc in two of my other ports, not in this one. [windows_brackets.py](../tests/windows_brackets.py) from my Racing Battle port sets up again on GitHub's Windows in "New place [2]", with the finished EXE after a real clean-up, and downloads the real tools again.
  * *A setup that was interrupted there* (from my Rumble Racing port, `559d0dd`; the idea is from WRC 3, `518deb3`). Every start runs a copy of CMake of its own, and the files of the build name the copy of the start before, which is gone. Now the build is configured again and keeps its finished objects. That also helps when a package manager has moved CMake. Rumble Racing broke builds off on Linux, under Wine and on GitHub's Windows, also with an old copy that was only half there, and they went on. Here the unit test passes; [windows_brackets.py](../tests/windows_brackets.py) breaks a build off twice with the finished EXE and passes on GitHub's Windows.
* **The setup deletes what only it needed** (for 1.0.4; [tidy.py](../tools/tidy.py) from my port of The Fast and the Furious, `3d87b95`; both games use the same build tools and the same files of the build). The compiler stays, because the game compiles vector programs that turn up late. Parts of the tools and the downloads go by an exact list with sizes and checksums, and a folder that holds anything else stays whole. The build's own files go after the game has drawn one picture without them. The game is ready before that begins, and an interrupted clean-up goes on at a later start. When the game has to be compiled again, the Windows program says so, names the 115 MB and downloads the tools again. Without a connection that fails, but the note about the missing tools stays, so an older version that is still finished goes on (from my Rumble Racing port, `4bf516a`).
* **Both tried with the real disc** on 30 December, before 1.0.4 was finished.
  * Under Wine with the finished EXE, over an installation of 1.0.3 in the usual place: it is found and updated, and the game starts. It moves to another drive and starts there without a new setup. While only the real game still runs, a move is refused and the game goes on. After every step card, keys and quick saves are the same.
  * The clean-up under Wine leaves 514 MB, of which 353 are the compiler. That compiler still makes a library. The build tools came from another installation, with the marks of the installer added by hand.
  * On Linux the setup's folder shrinks from 257 to 56 MB. A whole race without any prepared vector program compiled 6 libraries while it ran; its 34 pictures, cycles and sound are those of an ordinary setup. A clean-up that was cut off is finished by the next setup, and a damaged program is built again.
  * Not tried: a real Windows PC with the disc, a race with the EXE, and an update that has to download the tools again with the real game.
* <a id="pedals"></a>**Accelerator and brake are switches** (measured on 30 December with 1.0.3, in one downhill race on Akagi in the rain, by the project of my Kaido Battle 2 port). The pressure byte that the game gets for Cross and Square was set to 21 values from 0 to 255 in 62 runs, and the game's whole memory was compared.
  * Pressure 1 does the same as 255. After three seconds the car does 100 km/h at 8, 48 and 255, and 4 km/h without the accelerator. After about a second of braking it does 98 km/h at 8, 80 and 255, and 115 without the brake.
  * So a pressure range for the triggers would change nothing. A trigger counts as pressed after about 6 % of its way.
  * No option of the game changes that, by the code of version 1.01. The function that reads the controller, `PS2ReadPad`, takes the buttons and the sticks and leaves the pressure bytes alone; it sets the game's four values for analog pedals to 0. While a button is held, the throttle rises by itself.
  * The game does have gradual pedals, but only from Logitech's USB wheel: `LGSetupDevice` and the functions around it fill the same four values. No wheel was tried here.
* **F1 has a page "Display settings"** (for 1.0.4; [display-settings.patch](../patches/display-settings.patch) from my Battle Gear 3 port, `88f03f4`). It holds full screen, window size, VSync, less input lag and a line with the pictures a second. The choices are kept in `keys.ini`; what is set at the start wins and is locked on the page. *Less input lag* lets no finished picture wait to be drawn, else up to two may wait. It is off at first, because it can cost speed on slow PCs.
  * *Without a choice nothing changes*: the recorded story stage 3 takes the same cycles, 37 pictures and sound as with 1.0.3. With less input lag they are the same too, on the software renderer.
  * *The page* with real keys and a small program of my own, once through WebGPU with a software Vulkan driver and once through SDL: VSync three times back and forth, less input lag, the speed line and the window size. All of it was kept over a restart. A saved size larger than the screen is left out.
  * *No hang* with less input lag on and off: quick save and load, full screen, picture look, menu, a hidden window and quitting. Tried with the small program through WebGPU and SDL, and with the real game from a saved race through WebGPU on an NVIDIA card.
  * Not tried: the delay itself in this game, a real Windows PC, a Mac.
* **Two checks no longer depend on files that others replace** (for 1.0.4; from my Rumble Racing port, `83eadb8` and `6940504`). The launcher's schema comes from its repository, with a fixed hash, when its website does not answer. AppImage's tools come from numbered releases, and a finished AppImage has to hold exactly the files that it was made from.
* <a id="trigger-pedals"></a>**Gradual pedals on the triggers and on a wheel** (for 1.0.4; [game-pedals.patch](../patches/game-pedals.patch), [pedals.py](../tools/pedals.py)). An addition that the original does not have on a controller, only in the layouts `racing-triggers` and `wheel`. At the one place where the game reads a wheel's pedal, the translated code asks how far the trigger or the wheel's pedal is down that stands for it. Nothing else of the game's wheel code runs. The place is there once in version 1.01 and once in 2.00; a program without it is built as before, with a note.
  * The game divides a pedal by 107 and takes everything above as full. So the way of a trigger is spread over 1 to 108.
  * *Buttons and keys stay as they were*: story stage 3 as recorded, in both versions, with 1.0.3, with the change, and with the change in the trigger layout: 11,100 frames with the same cycles, 37 pictures and sound. The saved states at frame 4690 are the same too. The memory cards of 2.00 differ only in the time of the save.
  * *Speed*, version 1.01, from 148 km/h, 100 frames later. Accelerator released 126, a quarter 132, half 138, three quarters 145, full 152, the button 152. Brake released 126, a quarter 120, half 113, three quarters 103, full 93, the button 97: the game lets a button rise over half a second and takes a trigger almost at once. Version 2.00 gives the same order. With a full trigger and with the button on the accelerator the car takes exactly the same way.
  * *Menus*: with every Cross pressed by the trigger instead of the button, 93 pictures up to the race and the cycles are the same, in both versions.
  * The way from a controller to the car was tried with SDL's virtual one, half and full; ps2padtest has 34 checks for it. The game's own menu can give the pedals to other buttons. The code follows that, and a trigger whose button is no pedal there does what that button does; this was read and tested in the controller test, not played.
  * *A wheel* still steers as before, and its buttons and the keys stay switches: in both versions the recorded story stage 3 in the wheel layout takes the same cycles, pictures and sound as with the classic buttons. With SDL's virtual controller as a wheel, the steering and the buttons that reach the game are the same before and after the change. Speed with analog steering, version 1.01, from 148 km/h, 100 frames later: accelerator at a quarter 103, half 110, full 122, the button 122; brake at half 46, full 7, the button 13. Version 2.00 gives the same order. The game itself still sees a controller, never its own wheel.
  * *A whole race*, version 1.01: story stage 3 driven to its end by the test driver, with triggers that it presses by degrees, on two different lines. Both times CLEAR, and the game went on to stage 4, menus included. One of them took 0'31"866 and won by 41.4 m; this stage ends when the lead is 40 m. The same lines with the buttons win as well, 53 and 144 frames later. The driver is mostly at full throttle: a pedal was partly down in 80 of 2346 and 55 of 2314 frames.
  * Not tried: a real controller, a real wheel.
* **Letters in the folder's name stopped the setup on Windows** (for 1.0.3; from my Rumble Racing port, `0f781df`). Python reads and prints in the old code page of Windows, and the translator names its files in UTF-8. So some letters in the path of the data folder, such as a user's name, stopped the setup: Ł on a Western Windows, and by the code tables also names like Łukasz on a Polish Windows or Иван on a Russian one. Now every part of the setup that runs on Windows uses UTF-8. The package test builds in a folder with such letters. The error and the fix were seen with Rumble Racing on GitHub's Windows. Initial D had the same lines. Its own Windows job passed with the change ([run 52686409109](https://github.com/PipeKnight/initial-d-special-stage/actions/runs/52686409109)), and a whole setup under Wine is described [below](#the-files-of-103).
* **A second start is refused while the game runs** (for 1.0.3; the form of my Bomberman Kart port, `6fb03d3`, with the look at the memory card from my TOCA ports, `8f30352`). The start program keeps the setup's lock while the game is played, so a second start waited for the end of the first game with nothing on the screen. Tried with the real game on Linux on 29 December: with 1.0.2 a second start said nothing for the 45 seconds that I let it wait, whether plain, with `--direct` or with `--prepare`. Now each ends within a second with "The game is already running. Close it before you start it again." The first game goes on, and a start after it has its memory card. When the start program is ended by force and the game goes on alone, a new start is refused as well. A start during another setup says that it waits. On Windows 11 only the unit tests ran.
* **A closed game leaves no compiler behind** (for 1.0.4; [stop-compilers.patch](../patches/stop-compilers.patch) from my WRC II Extreme port, `0c0f0b2`, made for my engine ps2nr). While the game runs, it compiles vector programs that the setup did not find. On Linux and macOS these compilers went on after the game had ended; Windows ends them by itself.
  * The real game in a window, from a saved race and with no program prepared, was closed or ended by force while three compilers worked. Before, all three were there a second later, now none. The game itself is gone 4 seconds after the close button, before it was 5.
  * The patch also stops the compilers right when the window is closed, for games that wait for them. This game does not wait, so the fault it repairs did not show here.
  * `ps2exitcompilerstest` checks it without a game, on GitHub's Mac too. The recorded story stage 3 takes the same cycles, pictures and sound as before. Not tried: a Mac with the real game.
* **A clean-up that was ended by force leaves no temporary folder** (for 1.0.4; from my WRC II Extreme port, `96eb32c`). The next one deletes it. A unit test covers it.
* **Not taken: two repairs that change nothing in this game** (looked up on 31 December).
  * *Places of smaller texture levels* (from my Tokyo Xtreme Racer 3 port). The game uses none: seven whole recordings, with menus and six courses by day, at night and in rain, set the register for them between 2 and 16 million times and never switched them on.
  * *Vector programs behind empty instructions* (from my WRC port, `a5d61be`). The search finds the same 141 places with it, in 1.01 and in 2.00.
* **A closed setup leaves no compiler behind** (for 1.0.3; [together.py](../tools/together.py) from my WRC port, `e7a758f`). The start program was ended by force at step 20 of 168, with three compile jobs. With 1.0.2 two compilers were still running at a look a few seconds later; now none was. The next setup went on from there to its end. Its longest pause without news was 18 seconds, with two compile jobs and no compiler cache: every slow step of the compiler is shown now, and the graphics card step says how long it has taken.
* **Not taken: less work for the I/O processor** (`iop-held-blocks.patch` of my Racing Battle port, `501ac6f`). In two downhill races, Akagi in rain and Irohazaka, it saves 0.02 of 109 and 121 million instructions a picture. This game's sound driver does not work the way that the patch speeds up.
* **The game did not start on Windows: "[WinError 50] The request is not supported"** (for 1.0.2; the common form of my Kaido Battle 2 port, `4139e38` and `1a6b027`). RecompLauncher starts the finished game with `--direct`. The EXE then closes its own empty console, but the number of that console's input stayed behind and went on to Python. Python copies the input for every program whose output it redirects, and Windows refuses a number that no longer belongs to an input. Players reported it for two of my other ports. Now the EXE hands on an empty input, and every start in the tools names one as well. Tried on Windows 11 on 29 December, without game data:
  * *The start program of 1.0.1*, compiled from its source: started for the game with a console of its own, it hands on an input that Windows refuses with error 50; with an input number that belongs to nothing, error 6. The new one hands on a usable input in all four ways of starting it.
  * *The tools*: with such an input, the check of the compiler, the choice of the processor type, the vector programs, the graphics card step and the start of the game all fail in 1.0.1 and all work now. Both tests run with every build of the packages.
  * Not tried: the whole way from RecompLauncher into the game on such a computer.
* <a id="the-files-of-104"></a>**The published files of 1.0.4** ([release](https://github.com/PipeKnight/initial-d-special-stage/releases/tag/v1.0.4) of 31 December 2026, built from `d90497a` in [run 52951036917](https://github.com/PipeKnight/initial-d-special-stage/actions/runs/52951036917)), tried on the Linux server on the same day before the release. The checksums on the release page are those of the tried files:
  * *Packages*: the signed statement names exactly these six files, the branch `release-1.0.4` and `d90497a`. All packages hold the same 262 sources, and only the expected files differ from 1.0.3. The EXE under Wine accepts a disc of each version and refuses another game.
  * *Setup on Linux*: the original in an empty folder (138 vector programs; about 400 seconds without a pause of the server, never more than 26 seconds without news) and every setting of the launcher, VSync included. The trigger and wheel layouts switch the gradual pedals on, the classic one does not. The restored 2.00 program was set up and started.
  * *Update over 1.0.3 on Linux*: memory card, keys and quick save byte for byte the same, the old build is gone, and the game starts.
  * *EXE under Wine*: an installation of 1.0.3 in the usual place is found and updated, in 795 seconds with four compile jobs. The clean-up leaves 441 of 1,311 MB. The game starts, and the next setup finds the finished build. While the game runs, a second start and a move are refused. The move to another drive, into a folder named "José [2] Ł Ж", works, and the game starts there without a new setup. Memory card, keys and quick save are the same after the update and after the move.
  * *Drives*: three whole drives, a whole race on Akagi, the old quick save and the stage list give the same 220 pictures and take the same cycles as with 1.0.3. The sound of the four drives is byte for byte the same. Story stage 3 on version 2.00 takes the same cycles, pictures and sound as before. No vector program was compiled late.
  * *Graphics card*: window, full screen at 2x with the trigger layout, and VSync on and off as set at the start, on an NVIDIA card with Vulkan. The display page opens; what the start has set is locked there. This looked at the start of the game only, not at a race.
  * *Not tried*: the setup and the game on a real Windows PC or Mac, the start from RecompLauncher itself, races with the EXE, a real controller or wheel, the change for the older shader compiler (FXC), and speed.
* <a id="the-files-of-103"></a>**The published files of 1.0.3** ([release](https://github.com/PipeKnight/initial-d-special-stage/releases/tag/v1.0.3) of 31 December 2026, built from `0fda000` in [run 52686409109](https://github.com/PipeKnight/initial-d-special-stage/actions/runs/52686409109)), tried on the Linux server on 30 December 2026 before the release. They hold the same as an earlier build from `130fd36`, except for the UTF-8 option in the start programs, the date in the Linux description and the signature on the Mac:
  * *Folder letters*: the finished EXE under Wine, code page 1252, data folder "José Ł Ж", output in a pipe. The earlier build stops there with an error about the letter Ł. This one set the original up (138 vector programs), started it and refused a second start while it ran. The next start worked too.
  * *Update over 1.0.2*: memory card, keys and quick save byte for byte the same, and the game starts.

  The rest was tried with the files of `130fd36`:
  * *Packages*: all of them hold the same 259 sources, and only the expected files differ from 1.0.2.
  * *EXE under Wine*: it accepts a disc of each version and refuses another game. While a stand-in holds the lock of a running game, it refuses a second start with `--direct`, with `--prepare` and by double-click, which shows "The game is already running" in a window.
  * *Setup*: the original in an empty folder (165 seconds with a compiler cache, 138 vector programs, never more than 14 seconds without news), every setting of the launcher, and the restored 2.00 program. The update over 1.0.2 left the memory card, the keys and the quick save byte for byte the same.
  * *Second start with the real game*: refused in every way, also after the start program was ended by force. A start after the game had ended worked.
  * *Drives*: three whole drives, 141 pictures and their sound, are the same as in the check of the vector patches. The old quick save, the stage list and story stage 3 on version 2.00 take the same cycles as with 1.0.2. Of their 430 pictures 241 are the same. The others differ in small spots, at worst 232 of 229,376 pixels clearly. No vector program was compiled late.
  * *Sound*: a whole race on Akagi, 190 seconds, is byte for byte that of 1.0.2.
  * *Graphics card*: window, full screen, and a change from 1x to 2x and back in the middle of a race, on an NVIDIA card with Vulkan.
  * *Not tried*: the setup and the game on a real Windows PC or Mac, the start from RecompLauncher on Windows, races with the EXE, the change for the older shader compiler (FXC), and speed.
* **The published files of 1.0.2** ([release](https://github.com/PipeKnight/initial-d-special-stage/releases/tag/v1.0.2) of 29 December 2026, built from `fc488c9`), tried on the Linux server before the release:
  * *Packages*: all of them hold the same sources, and only the expected files differ from 1.0.1. The EXE under Wine accepts a disc of each version and refuses another game.
  * *Setup*: the original in an empty folder (414 seconds, 138 vector programs), every setting of the launcher, and the restored 2.00 program. The update over 1.0.1 left the memory card, the keys and the quick save byte for byte the same.
  * *Drives*: 575 pictures are the same as with 1.0.1, from story stage 2, the old quick save, a time attack in rain, story stage 3 on version 2.00 and the stage list. No vector program was compiled late.
  * *Sound*: the sound chip's output of a whole race on Akagi, 190 seconds, is byte for byte that of 1.0.1.
  * *Resolution*: changed under F1 from 1x to 2x and back in the middle of a race, on an NVIDIA card with Vulkan.
  * *First start*: with an empty driver cache the graphics step took 27 seconds, and the next start showed its first two pictures in 4. With 1.0.1 it was 29 and 4.
  * *Not tried*: the change for the older shader compiler (FXC), the start from RecompLauncher on Windows, a real Mac, and speed. The server was busy, so races in a window ran at 10 to 15 pictures a second there, as they did when 1.0.1 was checked.
* **The published files of 1.0.1** ([release](https://github.com/PipeKnight/initial-d-special-stage/releases/tag/v1.0.1), built from `5f1fe0e`), tried on the Linux server before the release on 28 December 2026: package check, the EXE under Wine with a disc of each version and another game, setup of 1.01 and of the translated 2.00 disc with every setting of the launcher, setup and start with the restored 2.00 program, and an update over 1.0.0 that left the memory card, the keys and the quick save byte for byte the same. With the finished build, 60 pictures of story stage 2 and 15 after loading the old quick save are the same as with 1.0.0. Story stage 3 was won on both 2.00 discs, saved, and shown as won after a restart. A whole race on Akagi started 855 sounds, as with 1.0.0. Not tried: an untouched disc of version 2.00, a real Windows PC or Mac, and speed.
* **The published files of 1.0.0**, tried on the Linux server before the release: package check, the EXE under Wine, setup with every setting of the launcher, update over 0.1.3, pictures in a window, in full screen and in a race. In 173 seconds of a race 855 sounds started, none twice on the same voice within 200 ms. 700 frames of a race took 54.78 billion processor cycles, with 0.1.3 54.87 billion.
* **A test build of 1.0.0** on the Linux server. The package check passes, on a system without a graphics driver; controller tests 200, 202 and 22 checks and 154 of the list, 0 failed. Set up over 0.1.3, the AppImage left the memory card and the quick save byte for byte the same and removed the old compiled game. The first start gave the untouched key file the new keys and kept a comment in it; a file with a changed key stayed byte for byte the same. The save from before the update shows its stage list.
* **Packages of 0.1.4 (never released)**, built from an earlier state of this source and tried on the Linux server. The package check passes. Set up over 0.1.2, the AppImage left the memory card and the key settings byte for byte the same and removed the old compiled game. Started with the launcher's arguments, only the game's window was there in 834 looks at the list of windows. The Windows EXE accepts the original disc under Wine, refuses another game and goes on to the setup.
* **Not checked yet:** the game on a real Mac, SteamOS or a Radeon card, and anything else a person has to see or hear.

### Speed

**25 December 2026, 15:04, version 0.1.0 as its AppImage builds it, on an idle computer.** Arcade race on Akagi in rain, the heaviest of the scenes timed on 24 December, the same 600 frames in every run, without the speed limit. Linux, efficiency cores at 3.5 GHz as a stand-in for a weak processor, Vulkan on an RTX 4000 SFF Ada, drawn straight into a tiny window. One run each, all valid. The game needs 60 pictures a second, 16.7 ms each.

| Scale | Cores | Average fps | Slowest 5% | Slowest 1% | Worst frame, ms | Frames over 16.7 ms | Card, ms a picture |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4× | 2 | 91 | 62 | 56 | 19.0 | 10 of 600 | 7.0 |
| | 4 | 114 | 100 | 93 | 14.0 | 0 | 7.0 |
| | 8 | 115 | 101 | 94 | 14.0 | 0 | 7.0 |
| 3× | 2 | 107 | 68 | 62 | 16.5 | 0 | 6.0 |
| | 4 | 142 | 119 | 112 | 11.6 | 0 | 6.0 |
| | 8 | 145 | 123 | 115 | 11.3 | 0 | 6.0 |
| 2× | 2 | 118 | 73 | 65 | 16.6 | 0 | 4.3 |
| | 4 | 186 | 158 | 148 | 8.7 | 0 | 4.3 |
| | 8 | 190 | 161 | 151 | 8.6 | 0 | 4.3 |
| 1× | 2 | 126 | 72 | 61 | 16.9 | 1 of 600 | 3.9 at a lower clock |
| | 4 | 194 | 172 | 161 | 7.5 | 0 | 3.2 |
| | 8 | 198 | 177 | 171 | 6.4 | 0 | 3.2 |

* Four such cores keep 60 a second at every scale, and more than four gain next to nothing. On two cores the slowest frames come close to the limit at every scale.
* The last column adds up the renderer's own timers for about five pictures right after the timed ones, at 2.1 to 2.3 GHz (1.7 GHz at 1× on two cores). It is what matters for a weaker graphics card: by plain arithmetic, one at half this speed would need about 14 ms at 4× and 9 ms at 2×. No such card was tested.
* Not included: scaling the picture to a full-size window. Only this one scene was timed here. Windows and macOS were not measured.

* **Triangle strips in blocks: tested and left out** (26 December). My WRC ports set up triangle strips eight at a time to relieve the drawing thread. The corrected form works here: its order test passes, and 60 pictures from each of four story races are the same at 1× and at 2×, with the cycles and the whole memory. I did not check whether these scenes contain motion blur. The drawing thread needs 11% fewer processor cycles at 1× and 16% fewer at 2×, measured against the emulation thread in the same run: Akagi in rain, two cores, four runs each way, no overlap. But the emulation and the vector programs each need more than one and a half times as many cycles as the drawing thread, so they set the speed. All threads together save about 3%, and four cores already hold 60 pictures a second at every scale. That is too little for about 900 changed lines.

The older run below compares the instruction sets.

24 December 2026, 19:22 to 19:28, build of `96977be`, Linux, only on efficiency cores at 3.5 GHz as a stand-in for a weak computer. Vulkan on an RTX 4000 SFF Ada that nothing else used, unpaced, no real screen. This project's other work was paused, but another program kept the performance cores of the same processor busy. 900 frames per run with [measure_races.py](../tools/measure_races.py), one run each, every vector program prepared. Range over three scenes: Myogi 3 and 4 (night) and Akagi 2 (day, rain). 60 frames a second need 16.7 ms.

| Cores, scale | Build | Average fps | 1% low fps | Worst frame, ms | Frames over 16.7 ms, per scene |
| --- | --- | ---: | ---: | ---: | ---: |
| 8 cores, 1× | AVX2 | 136 to 149 | 114 to 130 | 10.4 | 0 |
| | SSE4.1 | 140 to 144 | 114 to 124 | 11.2 | 0 |
| | SSE2 | 115 to 135 | 92 to 109 | 12.8 | 0 |
| 8 cores, 2× | AVX2 | 102 to 115 | 85 to 94 | 13.9 | 0 |
| | SSE4.1 | 102 to 114 | 85 to 92 | 13.3 | 0 |
| | SSE2 | 96 to 108 | 80 to 88 | 14.3 | 0 |
| 2 cores, 1× | AVX2 | 92 to 101 | 57 to 62 | 20.6 | 2, 3, 9 |
| | SSE4.1 | 91 to 97 | 10 to 60 | 733, else 20.3 | 4, 4, 15 |
| | SSE2 | 86 to 95 | 52 to 59 | 21.1 | 6, 15, 21 |

* On eight such cores no frame misses 60 a second, not even at 2×. On two cores a few in a hundred at most do, and the rain race is the hardest.
* **The 2× figures of 24 December are too low.** Those runs had no window, so every finished picture was copied back from the graphics card, which players do not have. The table of 25 December replaces them.
* **Irohazaka and Happogahara** were only compared with Akagi in rain, on a busy computer, twice 300 frames each at 4x and 1x in turn: Irohazaka took between 21% less and 11% more time a frame than Akagi.
* **One start on Irohazaka crept**, in a window at 4x on Linux with Vulkan: normal at first, then evenly 4 to 5 seconds a picture until the end, 445 frames in four minutes. The next start of the same scene reached 2,416. I first blamed the other work on the computer. My Racing Battle port has since found the likely cause: the NVIDIA driver can lose the fast way into the card's memory, and every upload then crawls until the game is restarted. That one run kept no log that could prove it. [host-uploads.patch](../patches/host-uploads.patch) notices such an upload and changes over to ordinary memory. It passed its tests in the Racing Battle port. Here I played 700 frames of this scene at 4x with the runner before the patch, with the new one, and with the new one forced to change over after 200 uploads: 14 of 14 pictures, the cycles and the whole memory at the end are the same in all three. The fault itself did not occur in these runs.
* **One frame took 733 ms**: SSE4.1, Myogi 3, 1×, two cores, frame 8161. It is unexplained. Another project saw a single frame like it on the same computer that never came back in ten repeats, so the computer is being looked at first.
* An earlier measurement the same day, build of `d9cfdfb`, SSE2, gave 13.2 to 13.7 ms per frame for Myogi 3 and 4 on 8 and on 2 cores. It ran without the window code, so the two are not a before and after.
* With all vector programs interpreted, that build took 68 to 87 ms per frame, about 12 to 15 frames a second. The programs have to be prepared before play.

### Test driver

[driver.py](../tools/driver.py) links a second runner that drives by pressing pad buttons. It reads the car structure and never writes game memory. The buttons it records replay on the normal runner.

* [racing_line.py](../tools/racing_line.py) computes a line and speeds from the road in a memory dump, for a road or a circuit.
* Every frame the driver simulates 45 button sequences over the next 50 frames with a fitted car model and takes the best. The model: steering moves 5% per frame, turning is 0.019 × steering ÷ speed, and the path follows the body by 7% per frame. After touching a wall the game cuts the steering for about a second.
* The usable road is only about 3 m either side of the centre, so the line keeps 5.2 to 5.6 m from the stored edges.
* `PS2_DRIVE_BLIND=1` skips drawing. A drive can then run in software, several at a time. Checked against a fully drawn run of the same buttons, 1,200 frames each of Akagi in rain and Myogi race 4: memory at the end, guest cycles and the list of vector programs (41 and 43) are identical. Its pictures are weaker evidence: whatever the game draws once into a texture is lost. Number plates of rivals loaded during such a run are garbage; with everything drawn they are right.
* Before the start signal the game drives by itself and ignores the pad.
* `PS2_DRIVE_STORY=1` also steps through scenes, briefing, result and the choice of the next stage. It tells screens apart by the game's own process list, saves a state at the next race start and ends the run. [story.py](../tools/story.py) uses it to play one stage after another, with three lines at a time per stage. If none wins, it searches the race in sections: several lines start from one saved state, are compared after 25 seconds, and the best one is kept for the first 15. That turned a loss by half a second against Ryosuke into a win by 312 m. It draws only around captures.
* A button still held on the last frame used to be missing from the log, and such a replay coasted to a stop. The driver now lets go of everything on its last frame.

### Vector programs

Each section was run with an empty set, recording every program it asked for. A program is counted by the hash of its reachable code.

| Section | Programs used | Not seen in the sections above |
| --- | ---: | ---: |
| Boot, menus, story intro | 33 | 33 |
| Story stage 1 | 25 | 8 |
| Story stage 2 | 35 | 3 |
| Story stage 3, first rival | 42 | 0 |
| Myogi race 3, night | 38 | 0 |
| Myogi race 4, night | 43 | 0 |
| Story stage 4 | not counted | 0 |
| Akagi 3 (part) and Happogahara 1, night, dry | not counted | 0 |
| Myogi 1 and Irohazaka 1, day, dry | not counted | 3, the same in both |
| Usui 4, night, rain | not counted | 1 |
| Akagi 2, day, rain | not counted | 0; uses the 3 for daylight and the 1 for rain |
| Story stages 5 to 16, among them the locked courses Usui in full (10), Myogi in full, in rain (11) and Shomaru (16) | not counted | 0 |
| Momiji and Shiona, night, dry (altered test, see below) | not counted | 0 |
| All | 48 | |

**Myogi races 3 and 4 need no program that story stages 1 and 2 have not already used.** With the first 44 prepared, three full laps of each asked for no other.

**All eleven courses are covered.** Momiji and Shiona open only after story stage 24. For the count alone, a memory patch pointed the third arcade race at them (`probe.py --patches`). Both were driven from start to goal, downhill. This says which programs the courses need, not that the locked races work in the unaltered game. Other cars and time attack were counted later, see below. Replays from start to end were not.

**Weather and time of day decide, not the course.** Three programs appear only in daylight and one only in rain. 12 pictures each of the rain and the daylight race are identical with the vector programs compiled and interpreted.
 What the setup does not prepare, the runner compiles in batches while the race already runs on the interpreter.

**One program was missing in 1.0.1** (28 December 2026). With its 48 prepared, the finished 1.0.1 compiled one more in time attack on Myogi by day in rain with the Subaru Impreza. Story stages 1, 2 and 4, one race each on Usui, Happogahara, Irohazaka and Myogi, and time attack with the AE86, Mazda RX-7 and Nissan asked for none.

**Version 1.0.2 prepares every program that it finds in the boot program** ([vectors.py](../tools/vectors.py) and [vu1-prepare-programs.patch](../patches/vu1-prepare-programs.patch) from my Kaido Battle 2 port, `3607b8b`, both unchanged). It reads the game's three vector modules and lists each place where a program can start: 141, the same number in versions 1.01 and 2.00. Five of the 48 known programs are not among them, because the game keeps their addresses as plain numbers. The race in rain starts those five, so the setup still plays it. The race at night added nothing and was dropped.

| | 1.0.1 | 1.0.2 |
| --- | ---: | ---: |
| Programs ready after the setup, versions 1.01 and 2.00 | 48 | 138 |
| Compiled in time attack, Subaru, Myogi, day, rain | 1 | 0 |
| Compiled in story stages 1 and 4, Usui 4, Irohazaka 1, time attack Mazda and Nissan | 0 | 0 |
| Compiled in time attack in rain with Honda, Mitsubishi and Suzuki, and with the Subaru on 2.00 | not counted | 0 |
| Processor time of this step of the setup | 300 to 316 s | 412 to 448 s |
| The same by the clock, on a busy server with 6 compilers at once instead of 2 | 227 to 249 s | 131 to 203 s |

The pictures of the seven drives compared with 1.0.1 are the same (360 pictures). In the Subaru race 218,000 calls of compiled programs were compared with the interpreter, without a difference. These drives ran with the set of two races; the race at night had added no program to it on either version, and with one race 138 were ready again. A complete setup of version 1.01 from `694cafe` in an empty folder, with the one race, also had 138 ready, and the Subaru race with it compiled none and gave the same 85 pictures.

**Less work for the vector unit** (29 December 2026, for 1.0.3). Five patches at the end of [order.txt](../patches/order.txt), fitted from my Racing Battle port, `80c466e`. The vector programs round toward zero, as the console does, and the processor itself cleans up tiny numbers, so most checks around each result can go. Three are later changes of ps2-native-recomp by exoteric33 and ripsnort from before its change of licence, two come from my ports of The Fast and the Furious and WRC 3.

* What it saves, in million instructions a picture for the whole game without drawing (1.0.2 against the same source with the patches, AVX2; the same run counted twice differs by less than 0.001 %). No frame rate was measured.

| Race | 1.0.2 | now | |
| --- | ---: | ---: | ---: |
| Myogi, day, rain | 109.8 | 107.0 | -2.6 % |
| Akagi, day, rain | 113.0 | 109.4 | -3.2 % |
| Usui, night, rain | 108.6 | 102.4 | -5.7 % |
| Irohazaka, day | 125.2 | 120.9 | -3.4 % |

* Nine drives with 391 pictures, before and after: the cycles are the same, and no vector program was compiled late. 258 pictures differ in single pixels, at worst 317 of 229,376 clearly (by more than 24 of 255). In the eight that differ most, nothing is missing or in another place.
* Against the exact interpreter the pictures are closer than before. 90 pictures in a row in story stage 4, close behind the rival's car: 2,830 clearly different pixels in all instead of 9,213; on Irohazaka 1,628 instead of 14,695. No picture stands out, so nothing flickers there. In ten pictures of Usui 70 instead of 50 pixels differ clearly, 47 of them in one picture, most along one thin line.
* The three processor types agree: the same nine drives with a complete setup each for AVX2, SSE4.1 and SSE2 give the same 391 pictures, the same cycles and byte for byte the same sound of the console's sound chip, and nothing was compiled late. All ran on one Linux computer; Windows and Mac were not tried.
* The backend's own generator test passes in its native parts for all three; its last part needs Node and concerns the web build only.
* The package check now runs the tests of this rounding and this clean-up.

[The iPhone port's notes](https://github.com/MoneyMike/initial-d-ios/blob/main/ios/README.md) report 13–24 fps on an iPhone 15 Pro Max in night races whose vector programs had not been translated in advance. That fits a missing set, not special programs in these races. The speed above supports it: interpreted, these races run at 12 to 15 frames a second here too. The phone itself was not tested.

## Next

1. Listen to a race recording and to the film.
2. The packages on a real Windows PC and a real Mac.
3. English text and widescreen as options, see below.

## Planned options: English text and widescreen

Both will be off by default and tested separately. Nothing of this is built in yet, and no date is set. MoneyMike will be credited in the README when it is.

[MoneyMike's initial-d-ios](https://github.com/MoneyMike/initial-d-ios) (MIT, read at `be7968b8`, 18 December 2026) holds an English translation in `ios/translate/`: dialogue, part names, the save screens and drawn textures, with scripts that build a patch from the player's own disc. Checked here on 24 December 2026:

* The translation tables hold English only, each line filed under a fingerprint of the Japanese. No file of the repository looks like game data.
* **The dialogue fits this disc completely.** All 3,581 message boxes in its 63 scene files have a translation; 3,028 of the table's 3,032 entries are used.
* The program addresses do not carry over. The scripts and the 16:9 patch are made for the program with PCSX2 CRC `A62EBC2C`; this disc has `B9FA5764`. The speaker and car name tables, the part names and the widescreen patch need their places in version 1.01. The debug data should help to find them.
* The scripts draw with two macOS fonts, so a free font has to replace them.
* The runner needs a way to read changed disc sectors from a patch file. The project has one in `runtime/src/disc.cpp` (`PS2_DISC_PATCH`).

Order: dialogue, then names and save screens, then textures; widescreen on its own.

## Earlier the same day · Russian translation

Provisional work from before the original arrived. The original above is the reference.

### Image: Russian translation (provisional)

| | |
| --- | --- |
| Image | 1,973,846,016 bytes, SHA-256 `adab6c33c48da54ad89a27e3e55f839dd5c50100769c1583dfa3ab80e3f571af` |
| Volume | `SPECIAL STAGE`, rebuilt 7 April 2024, 107 files |
| SYSTEM.CNF | `SLPM_652.68`, version 2.00, NTSC |
| Boot program | 1,933,488 bytes, entry `0x100008`, SHA-256 `17d21e93e637761f7cf5630a14614c731233e9129c0b92dc612d12945cc6d713` |

There are no other EE programs among the disc's files. 18 IRX modules plus three IOP images; the game boots with `IOPRP.IMG` (libraries 2.5.5). Films are Sofdec, sound is CRI ADX with SEGA's `SND_CTLI`. `LGDEV.IRX` and `USBD.IRX` suggest Logitech wheel support, not tested.

Its boot program has the PCSX2 CRC `60A990B0`. The original of version 2.00 has `A62EBC2C`; see [above](#image). On screen it credits rzhumen88, working from Alexvgz's English patch, and some text is still Japanese.

**Translation to C++.** 311,461 instructions, 3,801 functions, 26,882 dispatch entries, 81 units.

* The first pass alone stopped at frame 378 on a missing call target, `0x001E35F0`. [scan_entries.py](../tools/scan_entries.py) then added 279 function pointers, including that one. The list is in `config/`.
* Code ends at `0x0022B688`. Without that limit the scan also took data for code.
* 146 seeds are still rejected. Five unsupported-instruction stops remain: three sit in data (two library version strings and a table), and two are the kernel's `tlbwi` at `0x0022A3C0` and `0x0022A424`. None was reached.

**Observed, with no memory card.** No missing code in any run of this build, through frame 5000:

* the "no memory card, start anyway?" prompt, SEGA, Sega Rosso and Sofdec logos, title screen and main menu;
* story mode, first chapter, transmission choice with the AE86 in 3D, mission briefing;
* the first story race, the tofu delivery on Akina: intro, countdown, timer, mirror, map and speedometer;
* Cross accelerates (112 km/h against 78 without it at frame 4380), left and right on the pad steer, hitting a barrier lowers the water gauge, and facing backwards brings up the wrong-way warning.

**Repeatability.** Vulkan on the server's RTX 4000 SFF Ada, 1×.

* The race section gave identical pictures twice from a checkpoint, and again in one run from a clean boot ([first-race.inputs](../tests/first-race.inputs)): 11 of 11 pictures.
* The software renderer took the same number of guest cycles. Its pictures differ from Vulkan by at most 2 of 255 levels over 27 pictures from boot to menu, and 3 of 255 over 5 race pictures.
* Software reference hashes for boot to menu: [menu-russian.sha256](../tests/menu-russian.sha256), inputs in [menu.inputs](../tests/menu.inputs).

**Not tested.** Finishing a race, results, rivals, sound and film playback (the opening film was skipped), saving and loading, arcade mode, any other course, analog input, Windows, macOS, and speed. The server is shared, so no speed figure is given.
