**Draft. Version 1.0.4 is not finished, and nothing of it is released.**

### New since 1.0.3

- **Windows: you choose where the game goes.** Until now the build tools and the compiled game, about 1.3 GB, went to drive C without asking. The first start now asks for a folder, shows the free space of the drive and suggests one beside the program. Everything is in that one folder, temporary files too, so deleting it removes the game.
- **An existing installation goes on as it is.** To move it to another drive, hold Shift while you start the program, or start it with `--move`. Memory card, keys, quick saves and logs are copied and compared first; only then the old folder is deleted. `--where` lists where everything is.
- **The game takes less than half the space.** After the setup, whatever only the setup needed is deleted. The game stays playable while that happens. When a later update has to compile the game again, it says so first and downloads about 115 MB of build tools on Windows.
- **From RecompLauncher nothing changes in this:** the launcher already says where the game's files go.
- **Triggers and wheel pedals by degrees.** With `--controls racing-triggers`, or "Racing triggers" in RecompLauncher, half a trigger is half throttle or half braking. The same goes for the pedals of a wheel with `--controls wheel`. On the PS2 only a wheel could do that. Buttons and keys work as before.
- **F1 has a page "Display settings":** full screen, window size, VSync, less input lag and the pictures a second. *Less input lag* can cost speed on slow PCs and is off at first. Until you choose, the game runs as before. RecompLauncher has a VSync setting too.
