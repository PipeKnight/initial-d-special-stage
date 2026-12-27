**Draft. Version 0.1.4 is not released.** The newest release is [0.1.3](https://github.com/PipeKnight/initial-d-special-stage/releases/tag/v0.1.3).

Changes for players since 0.1.3:

- Many more controllers get their right button layout at once, from the list that the community keeps for over two thousand models and systems, for example
  8BitDo pads in D-input mode. A pad that is not on the list still joins at its first button with the usual layout.
- A controller that comes back, after an empty battery or a loose cable, belongs to the same player as before. A message says whose controller is gone or back,
  and F1, Change keys, Gamepad buttons, Controllers lets the players swap. The game does not
  pause by itself when a controller is gone; the keyboard works meanwhile, and Escape (Start) pauses.
- On Windows, no empty console window stays beside the game when RecompLauncher starts it. It can still flash for a moment.
- On Windows computers whose graphics chip has neither Direct3D 12 nor Vulkan, such as the Intel HD Graphics 4400 of 2013, a sister project crashed before the
  game began, and this one had the same fault. The processor now draws the picture there, and a message says what is missing. That is too slow to play.
- On a Mac, the setup can now prepare the graphics card, so the first start should be shorter. Not yet seen on a Mac.
