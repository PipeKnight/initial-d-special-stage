# Development status

## 2026-12-23 · Original disc: first story race won, saved and reloaded

Everything in this section was measured on the Japanese original on the Linux server, with the current build. There is no playable package yet.

### Image

| | |
| --- | --- |
| Source | 30-part RAR release from 2007, all parts match its CRC list |
| Image | 1,861,222,400 bytes, SHA-256 `51f436c3ac9e8291b5a2c2fcb37b31f4b255cc70aab10fccec078c320afe30bb` |
| Volume | created 26 May 2003, 105 files |
| SYSTEM.CNF | `SLPM_652.68`, version 1.01, NTSC |
| Boot program | 4,455,596 bytes, entry `0x100008`, SHA-256 `af2ae3185348cd6824f4f18e1c292f7a7cd51419e9ca897a2796799bb100f2c9`, PCSX2 CRC `B9FA5764` |

The hash has not been compared with an independent disc database.

**There are at least two program versions.** The Russian translation reports version 2.00 and has a different `SND_CTLI.IRX`. Its code and data differ from this program in a third of all words, far more than a text patch needs. The iPhone project's CRC, `A62EBC2C`, matches neither, so a retail 2.00 disc may exist. Addresses from one version do not apply to another.

**This version still has its compiler debug data.** [debug_info.py](../tools/debug_info.py) reads 2,080 named functions with exact ranges, 1,200 variables and the structures. The 2.00 program has none. Names stay in `local/`.

### Build

311,435 instructions, 3,810 functions, 26,879 dispatch entries, 81 units. Runner SHA-256 `16111fb5e3f16da4b34eca71fdb163c9ecf5f5b738a1b8805756d533dbf54594`.

* 289 entries are seeded: 281 from the pointer scan and the 8 functions in the debug data that neither pass had found.
* 146 seeds are rejected and 5 unsupported-instruction stops remain. None was reached.

### Results

* **Race.** [first-race-win.inputs](../tests/first-race-win.inputs) goes from a clean boot through menus, story and briefing, drives the tofu delivery on Akina to its goal and opens the result: CLEAR, 1'58"750, water 61%, rank C. No missing code in 12,480 frames.
* **Losing** was seen only on the translation: time up, result, retry menu.
* **Replay.** The game's own replay of the race starts and pauses. It was not watched to the end.
* **Save.** The game formatted a blank card, saved, and loaded it by itself at the next start. A card saved after the race shows stage 1 with rank C and stage 2 open after a cold start; a card saved before it shows stage 1 only. Formatting and the card saved before the race were run on the previous build, which lacked 8 entries; the save after the race and the reload were repeated on this one with identical pictures (80 of 80).
* **Repeatability.** 97 of 97 pictures up to the goal are identical in two clean boots on two builds (Vulkan, RTX 4000 SFF Ada, 1×).
* **Renderers.** Software and Vulkan take the same number of guest cycles. Pictures differ by at most 2 of 255 levels over 28 from boot to menu and 3 of 255 over 5 in the race. Software hashes: [menu.sha256](../tests/menu.sha256), inputs in [menu.inputs](../tests/menu.inputs).
* **Sound.** The 208-second recording of that run has sound throughout, apart from the silent loading and logo screens. 0.04% of samples are at full scale. Nobody has listened to it.

**Not tested.** Rivals, stages after the first, arcade mode, time attack, other courses, the opening film (skipped), listening to the sound, analog input and wheel, Windows, macOS, and speed. The server is shared, so no speed figure is given.

### Test driver

[driver.py](../tools/driver.py) links a second runner that follows the course by pressing pad buttons. It reads the car and road structures and never writes game memory. The buttons it records replay on the normal runner with identical pictures. Useful settings so far: `PS2_DRIVE_AHEAD=36 PS2_DRIVE_GRIP=0.0055` wins stage 1 with one second left. Before the start signal the game drives by itself and ignores the pad.

### Vector programs

On the translation, 43 vector programs were compiled on the way to the first race. New ones appear on loading a course, and one took 68 seconds to compile on the busy server, so a player setup must prepare them in advance.

[The iPhone port's notes](https://github.com/MoneyMike/initial-d-ios/blob/main/ios/README.md), not checked here, report 13–24 fps on an iPhone 15 Pro Max in night races whose vector programs had not been translated in advance. Compare Myogi races 3 and 4 once they can be reached.

## Next

1. Drive on through the story with the test driver: stage 2 first, then the first race against a rival.
2. Reach Myogi races 3 and 4 and record their vector programs.
3. Play the opening film and listen to a race recording.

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

Its boot program has the PCSX2 CRC `60A990B0`. The iPhone project's patch file for this game is named `A62EBC2C`, presumably the original, so the translators probably changed the program. On screen it credits rzhumen88, working from Alexvgz's English patch, and some text is still Japanese.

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
