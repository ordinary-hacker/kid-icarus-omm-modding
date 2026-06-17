# Sprites

All sprites of the game are stored in bank 2, which is purely raw `2bpp` graphics data.

For modding sprites, you can the [sprite editor](../tools/sprite-editor/).

The process is simple:
1. Extract bank 2 from the ROM
2. Convert from *2bpp* into *PNG*.
3. Edit the *PNG* with any tool while being careful of not editing file size, dimensions, or color palette. I *really* recommend [Aseprite](https://www.aseprite.org/). Note that the *PNG* contains **8x8** tiles.
4. Convert from *PNG* back into *2bpp*.
5. Replace the bank 2 inside the ROM with the edited one.
6. Done!
