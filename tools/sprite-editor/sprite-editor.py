#!/usr/bin/python3

import argparse
from PIL import Image
import sys
import math

TILE_W = 8
TILE_H = 8
BYTES_PER_TILE = 16

PALETTE = [
    (255, 255, 255),
    (170, 170, 170),
    (85, 85, 85),
    (0, 0, 0),
]

def decode_tile(tile_data):
    pixels = []

    for y in range(8):
        lo = tile_data[y * 2]
        hi = tile_data[y * 2 + 1]

        row = []

        for x in range(8):
            bit = 7 - x

            color = (
                ((lo >> bit) & 1)
                | (((hi >> bit) & 1) << 1)
            )

            row.append(color)

        pixels.append(row)

    return pixels

def render(data, out_png):
    tiles = len(data) // BYTES_PER_TILE

    cols = 16
    rows = math.ceil(tiles / cols)

    img = Image.new(
        "RGB",
        (cols * 8, rows * 8)
    )

    for tile_index in range(tiles):

        tile = data[
            tile_index * 16:
            tile_index * 16 + 16
        ]

        px = decode_tile(tile)

        tx = tile_index % cols
        ty = tile_index // cols

        for y in range(8):
            for x in range(8):

                img.putpixel(
                    (
                        tx * 8 + x,
                        ty * 8 + y
                    ),
                    PALETTE[px[y][x]]
                )

    img.save(out_png)

def find_color_index(rgb):
    if rgb in PALETTE:
        return PALETTE.index(rgb)

    best_i = 0
    best_d = 10**9

    for i, c in enumerate(PALETTE):
        d = (rgb[0] - c[0])**2 + (rgb[1] - c[1])**2 + (rgb[2] - c[2])**2
        if d < best_d:
            best_d = d
            best_i = i

    return best_i

def encode_tile(tile_pixels):
    out = bytearray(16)

    for y in range(8):
        lo = 0
        hi = 0

        for x in range(8):
            color = tile_pixels[y][x]
            bit = 7 - x

            lo |= (color & 1) << bit
            hi |= ((color >> 1) & 1) << bit

        out[y * 2] = lo
        out[y * 2 + 1] = hi

    return out

def png_to_bank(png_file):
    img = Image.open(png_file).convert("RGB")

    w, h = img.size

    if w % 8 or h % 8:
        raise ValueError("Image must be multiple of 8x8")

    cols = w // 8
    rows = h // 8

    out = bytearray()

    for ty in range(rows):
        for tx in range(cols):

            tile = []

            for y in range(8):
                row = []
                for x in range(8):
                    px = img.getpixel((tx * 8 + x, ty * 8 + y))
                    row.append(find_color_index(px))
                tile.append(row)

            out += encode_tile(tile)

    return out

def main():
    parser = argparse.ArgumentParser(prog='sprite-editor.py', description='A tool for editing Kid Icarus OMM\'s sprites', epilog=':D')

    parser.add_argument('-e', '--extract', action='store_true', help='Extract the ROM\'s 2bpp graphic data into a PNG')
    parser.add_argument('-m', '--mod', action='store_true', help='Mod the ROM by replacing its 2bpp graphic data with the data from a PNG')
    parser.add_argument('-r', '--rom', help='Path to the ROM file')
    parser.add_argument('-p', '--png', help='Path to the PNG file')

    args = parser.parse_args()

    if args.extract and args.mod:
        print("Please only specify to extract or to mod, not the two!")
        parser.print_help()
        exit(1)

    if not args.extract and not args.mod:
        print("Please specify the action to realize!")
        parser.print_help()
        exit(1)

    if args.extract:
        # Extract bank 2 data
        with open(args.rom, "rb") as f:
            rom_data = f.read()

        start = 2 * 0x4000
        end = start + 0x4000

        bank2 = rom_data[start:end]

        # Process as 2bpp graphics data
        render(bank2, args.png)

        print(f"Success! PNG stored as {args.png}")
    elif args.mod:
        # Turn PNG back to 2bpp
        bank2_modded = png_to_bank(args.png)

        if len(bank2_modded) != 0x4000:
            raise ValueError("Modified bank must be exactly 0x4000 bytes")

        # Edit ROM data
        with open(args.rom, "rb") as f:
            rom_data = bytearray(f.read())

        start = 2 * 0x4000
        end = start + 0x4000

        rom_data[start:end] = bank2_modded

        with open("modded.gb", "wb") as f:
            f.write(rom_data)

if __name__ == "__main__":
    main()
