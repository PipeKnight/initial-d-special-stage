**Draft. Version 1.0.4 is not finished, and nothing of it is released.**

### New since 1.0.3

- **Windows: you choose where the game goes.** Until now the build tools and the compiled game, about 1.3 GB, went to drive C without asking. The first start now asks for a folder, shows the free space of the drive and suggests one beside the program. Everything is in that one folder, temporary files too, so deleting it removes the game.
- **An existing installation goes on as it is.** To move it to another drive, hold Shift while you start the program, or start it with `--move`. Memory card, keys, quick saves and logs are copied and compared first; only then the old folder is deleted. `--where` lists where everything is.
- **Windows, square brackets in the folder's path:** the setup stopped, because CMake did not find the compiler. Now it works.
- **The game takes less than half the space.** After the setup, whatever only the setup needed is deleted. The game stays playable while that happens. When a later update has to compile the game again, it says so first and downloads about 115 MB of build tools on Windows.
- **From RecompLauncher nothing changes in this:** the launcher already says where the game's files go.
