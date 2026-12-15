# Autumn Woodland

An early VCMI mod for building autumn areas on adventure maps. It adds golden grass, a leaf-strewn road, autumn trees and bushes. A test map is included in `examples/`.

![A random map generated with the Autumn Woodland template](screenshots/autumn-woodland-random-map.png)

A map generated with the bundled `Autumn Woodland` random map template. Town, mines and other adventure objects in the screenshot are Heroes III content and are not part of this mod.

## Requirements

- VCMI 1.7.5 or newer
- Heroes III game data required by VCMI

## Installation

Copy the `autumn-woodland` directory into the VCMI user data `Mods` directory. Enable the mod in the VCMI launcher and restart the game and map editor if they are open.

To use the sample maps, copy the `.vmap` files from `examples/` into the VCMI user data `Maps` directory.

On macOS the user data directory is `~/Library/Application Support/vcmi/`.

## Map editor

- Terrain: **Autumn woodland**
- Road: **Leaf-strewn path**
- Obstacles: **Autumn trees** and **Autumn bushes**
- Decorative objects: **Fallen leaves**

The newer trees and bushes have separate 1x, 2x and 4x images. HD textures and an upscaling filter must be enabled to use the high-resolution variants.

## Tree collection

The `collection-*` templates are the 20 autumn tree variants made from ChatGPT-generated sprites: seven `collection-single-*` trees, three `collection-small-*` pairs, four `collection-medium-*` groups, two `collection-large-*` groups, and four `collection-mono-*` groups of one hue (yellow, copper, burgundy). Each has 1x, 2x and 4x images.

`examples/Autumn Tree Collection Review.vmap` places each template once for visual review. It has not yet been tested in the editor or in-game.

The older `single-*`, `pair-*`, `grove-*` and `test-*` templates were removed. Maps saved with them keep their embedded copies.

## Fallen leaves

Six passable decorative patches are available in golden, copper and mixed colors. The patches use visible, non-blocking cells and a background draw priority. They can be placed beneath trees. Roads are drawn before objects by VCMI 1.7.5, so a patch overlapping a road is rendered on top of the road; the transparency and gaps preserve some of the road. The review map places patches on a road and under trees for visual and passability testing.

## Current status

This is an early visual release. The included map has been loaded in VCMI 1.7.5 and 2x assets have been observed in the game log. Terrain transitions, road connections, leaf coverage, object passability and 4x rendering need further in-game testing.

Terrain tiles, road frames, bushes, leaves and trees are generated artwork and contain no Heroes III pixels.

## Validation

Run `python3 tools/validate.py` to check the mod configuration, referenced image dimensions and the test map archive.

## License

Copyright (c) 2026 dankinsoid. Licensed under [Creative Commons Attribution-ShareAlike 4.0 International](LICENSE), the same license as the VCMI project's own assets. Heroes III game data is not included and is not covered by this license.
