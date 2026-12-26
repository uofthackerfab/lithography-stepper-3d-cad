# Print files of the stepper

Each file is in its print position. The [README](../README.md#printed-parts-of-the-stepper) shows a picture of each part.
[docs/parts.md](../docs/parts.md) has the quantities, the materials and the print settings.

| Folder | Content |
| --- | --- |
| [`v2/`](v2/) | Version 2: the current set. Use it for a new print. `uv run python -m cad.build` writes it. |
| [`v1/`](v1/) | Version 1: the first set. The stepper was built from these files. They do not change. |

- Nine of the 18 files are the same in the two versions. The [README](../README.md#versions-1-and-2-of-the-printed-parts) shows the other nine.
- Only one part of version 1 needs a new print: the tube clamp (`04_tube_clamp`).
- `uv run python -m cad.build --v1` builds version 1 again from the code and compares each file with its file in `v1/`.
- The print files of stage design B are in [`xyz_stage/stl/`](../xyz_stage/stl/).
