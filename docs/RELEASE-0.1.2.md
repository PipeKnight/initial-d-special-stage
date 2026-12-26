**Draft. Version 0.1.2 is not released.** The newest release is [0.1.1](https://github.com/PipeKnight/initial-d-special-stage/releases/tag/v0.1.1).

### Changes since 0.1.1

- **SteamOS and other Linux systems without build tools:** the setup stopped at once because Clang was missing. It now downloads the build tools itself: 320 MB once, 1.5 GB in the data folder, nothing in the system. A broken download goes on where it stopped. Systems that have the tools use their own, as before.
- **When a setup fails:** the newest file in the folder `logs` now says why. Started without RecompLauncher, the game on Linux also shows the error in a window, on KDE as well.
- **Little memory:** the setup compiles fewer files at the same time when less than 3 GB of memory is free.
- **Disc images in other forms**, such as `.chd` or `.bin`, get a message that says what to do.

I tested the setup on a Linux server with only the programs that SteamOS has, not on a real SteamOS or a Radeon card. The download itself was not tested in full: the test took the same files from a copy.

**Coming from 0.1.1:** start the new version with the same ISO. It runs the setup once more. Memory card, keys, settings and quick saves stay.
