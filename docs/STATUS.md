# Development status

## 2026-12-23 · Russian translation reaches the first story race; Japanese original not tested

**The original has not arrived.** The unmodified Japanese disc (`SLPM-65268`) is the reference. Everything measured below comes from a Russian translation and must be repeated on the original before it counts for [acceptance](ACCEPTANCE.md).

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

### Vector programs

43 vector programs were compiled on the way to the first race. New ones appear on loading a course, and one took 68 seconds to compile on the busy server, so a player setup must prepare them in advance.

[The iPhone port's notes](https://github.com/MoneyMike/initial-d-ios/blob/main/ios/README.md), not checked here, report 13–24 fps on an iPhone 15 Pro Max in night races whose vector programs had not been translated in advance. Compare Myogi races 3 and 4 once they can be reached.

## Next

1. When the Japanese disc arrives, identify it, compare its files with the translation and repeat boot to first race with the same inputs.
2. Finish the first race and see its result, then save and reload.
3. Reach Myogi races 3 and 4 and record their vector programs.
