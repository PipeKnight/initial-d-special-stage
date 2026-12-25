**Draft. Version 0.1.1 is not released.** The newest release is [0.1.0](https://github.com/PipeKnight/initial-d-special-stage/releases/tag/v0.1.0).

Changes for players since 0.1.0:

- The game starts on a computer without a usable sound driver or sound device, without sound, and keeps its speed.
- Linux with an NVIDIA card: some starts could run very slowly until the game was restarted. The game now notices this in more cases and works around it. I could not repeat the fault in this game itself.
- The setup now also prepares the graphics card, so the window stays black for less time at the first start: about 3 instead of 21 seconds on my busy test computer (Linux, NVIDIA). Other systems and cards are not tested.
- Linux: full screen shows the whole picture on a system without a window manager.
