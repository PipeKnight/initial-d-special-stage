# RecompLauncher features

[recomplauncher.json](../recomplauncher.json) claims the six features below, the last one from 1.0.0. The launcher's hub now rates four, and this game's card
showed three of them for 0.1.2 (26 December 2026). "Tested" means what
`tools/check_profile.py` did on Linux with the AppImage of the trial build of version 0.1.0: it runs the profile's own commands with a real disc image, without
the launcher and without a real screen. The launcher itself has not been tried.

| Feature | Where in the profile | Evidence |
| --- | --- | --- |
| Easy Setup | `inputs`, `start` | The profile fits the launcher's schema and lies at the top of the Windows and macOS ZIPs, the AppImage and the tarball; `tools/check_artifacts.py` compares each with the source. The game starts with the profile's command. |
| Settings in the launcher | `settings` | The game started with every choice: display mode, internal resolution, controller layout. VSync is new for 1.0.4 and was not started from the launcher yet. That a choice looks right on a screen is untested. |
| Save backups | `saves` | The game puts its memory card and `keys.ini` exactly where the profile says. A restored backup is untested; the card itself keeps story progress and ranks after a restart. |
| Setup step | `prepare` | It builds the game from the disc without a window, prints rising progress and ends with code 0. A later start uses the finished build. |
| Checks the player's copy | `inputs.check` | The profile names the serial `SLPM-65268` and the file `SLPM_652.68`. The setup refuses a wrong file with a `wrong-input game` line and describes the refused disc in its log. From 1.0.1 on it accepts versions 1.01 and 2.00 and changed boot programs. |
| Straight to Game | `start.opens` | From 1.0.0. After the setup, the start command opens the game and no window of mine: seen on Linux with the AppImage. The Windows EXE was tried under Wine with a stand-in for the game: its console flashes for about 0.1 seconds and is gone before the game's window opens. Not tried on a real Windows PC or a Mac. |
| Mods | - | Not claimed. The game has no mod support. |
