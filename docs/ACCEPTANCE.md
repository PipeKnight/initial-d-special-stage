# Acceptance

Every item is open until a dated result names the disc image and build.

- [x] Original disc identified by its contents, with SHA-256 (2026-12-23, `51f436c3`; not compared with a disc database)
- [ ] Boot program translated without rejected entries or unsupported instructions
- [x] Boot, title screen and menu shown by hashed captures that repeat (2026-12-23, `51f436c3`, runner `16111fb5`, Linux)
- [x] Early story race: start, throttle, steering, finish and result (2026-12-23, `51f436c3`, runner `16111fb5`, Linux, scripted input)
- [ ] Myogi races 3 and 4: extra vector programs recorded (2026-12-23, `51f436c3`: none beyond story stages 1 and 2), pictures compared between renderers (passed, 30 per race), speed measured (2026-12-24, AVX2, efficiency cores: no frame over 16.7 ms on eight at 1× and 2×; 2, 3 and 9 of 900 on two at 1×)
- [ ] Music, engine, speech and film sound (film plays to its end with sound, 2026-12-23; not listened to)
- [ ] Save, full exit and reload (passed on Linux 2026-12-23 with `51f436c3`; repeat on each packaged platform)
- [ ] 4:3 original presentation, resolution and API fallback
- [ ] Classic pad, racing triggers, wheel
- [x] Setup from the disc through the packaged entry point, with every setting of the launcher profile (2026-12-24, `51f436c3`, Linux, no screen)
- [x] Windows x64, Linux x64 and macOS arm64 packages from one commit ([run 51643114152](https://github.com/PipeKnight/initial-d-special-stage/actions/runs/51643114152), 9e3f021; for 0.1.3 [run 51978209292](https://github.com/PipeKnight/initial-d-special-stage/actions/runs/51978209292), c7128b5; for 1.0.2 [run 52483837611](https://github.com/PipeKnight/initial-d-special-stage/actions/runs/52483837611), fc488c9; for 1.0.3 [run 52686409109](https://github.com/PipeKnight/initial-d-special-stage/actions/runs/52686409109), 0fda000; for 1.0.4 [run 52951036917](https://github.com/PipeKnight/initial-d-special-stage/actions/runs/52951036917), d90497a; for 1.0.5 [run 53285758283](https://github.com/PipeKnight/initial-d-special-stage/actions/runs/53285758283), 29a6a1d)
- [x] Setup from the disc and first pictures with the Windows package's scripts, Python and compiler (2026-12-24, `51f436c3`, under Wine, not the EXE itself)
- [x] Setup, first start and races on a real Windows PC (0.1.1 on Windows 11, a player's report at RecompLauncher, 2026-12-26)
- [x] Version 2.00: setup, a won battle, save, restart and load (2026-12-28, translated disc `adab6c33` and the same with the restored original program `a4d4587c`, Linux)
- [ ] An untouched disc of version 2.00, and "PlayStation 2 the Best" (`SLPM-74420`)
- [ ] Setup and first start on a real Mac
- [ ] The profile used through RecompLauncher itself; [six features](LAUNCHER.md) are claimed and tested without it
- [ ] RecompLauncher: 4 of 4 features on the Developer Hub card (2026-12-26: 3 of 4, "Straight to Game" is missing; the profile claims it from 1.0.0, see [LAUNCHER.md](LAUNCHER.md))

Later: English text, widescreen.
