# chaste_mask_to_geometry

Convert a 2D binary mask of cell membranes into Chaste vertex-mesh input files (`.node` and `.cell`).

The only public function is `mask_to_vertex_mesh`.

## Chaste

[Chaste](https://chaste.github.io/) (**C**ancer, **H**eart **a**nd **S**oft **T**issue **E**nvironment) is a general purpose simulation package aimed at multi-scale, computationally demanding problems arising in biology and physiology. Current functionality includes tissue and cell level electrophysiology, discrete tissue modelling, and soft tissue modelling.

This package prepares geometry for **vertex-based** (cell-based) Chaste simulations.

## Problem

In vertex simulations, a subtype of Chaste simulation, cells occupy a mesh-like structure. Existing setup typically assumes a uniform mesh of regular polygons such as pentagons or hexagons.

Cells in real tissue do not look like that. They vary in shape and size. Starting a simulation from a regular lattice therefore discards the geometry of the tissue you actually imaged.

## What this package does

`chaste_mask_to_geometry` takes a binary image, or **mask**, of cell membranes (preferably derived from a microscopy image of a tissue) and writes the file format that Chaste uses for a vertex mesh.

The mask is treated as the ground truth of the membrane network. It must be accurate and **must not contain gaps** in the walls. That is the same assumption vertex-based meshes make: every cell is a closed polygon bounded by continuous edges.

The function does not segment raw microscopy images. You supply a finished 2D mask: `1` / `True` on membranes, `0` / `False` elsewhere.

## How it works

1. **Skeletonize.** The binary mask is thinned to a one-pixel-wide network of cell membranes.
2. **Graph.** That network is turned into a graph: junctions become nodes and membrane segments become edges.
3. **Left-hand walk.** The algorithm starts along an edge and, at each junction, turns left onto the next edge. It continues until it returns to the starting edge and the loop closes. Each closed walk is one cell.
4. **Write mesh files.** Junction coordinates are written to a `.node` file and each cell's ordered vertex ring to a `.cell` file, ready to import into a Chaste vertex simulation.

Gaps, spurs, or broken membranes in the mask will prevent loops from closing, so those cells will be missing from the output.

## Installation

```bash
pip install chaste_mask_to_geometry
```

## Usage

Import the single public function and pass a 2D binary mask, an output file prefix, and optionally whether to plot a rough view of the mesh:

```python
from chaste_mask_to_geometry import mask_to_vertex_mesh

mask_to_vertex_mesh(mask, "tissue", draw_graph=False)
```

| Argument | Type | Description |
| --- | --- | --- |
| `mask` | 2D array of bool or 0/1 | Membrane mask. `1` on walls, `0` elsewhere. Must be gap-free. |
| `output_prefix` | `str` or path | Name (and optional directory) for the output files, without an extension. |
| `draw_graph` | `bool`, default `False` | If `True`, show a matplotlib plot of the reconstructed cells. |

The function **does not return a mesh object**. It writes two files next to `output_prefix`:

- `out/tissue.node` — vertices (`id`, `x`, `y`, boundary flag)
- `out/tissue.cell` — cells (`id`, vertex count, vertex ids, boundary flag)

Those files can then be imported into a Chaste vertex simulation.

Progress messages use Python's `logging` module. The library does not print to stdout. To see them:

```python
import logging
logging.basicConfig(level=logging.INFO)
```

Use `logging.DEBUG` for dumps of example cells and remapped rings.

## License

MIT. See the `LICENSE` file in this repository.

## Documentation

HTML docs are generated from this README and from the `mask_to_vertex_mesh` docstring.

```bash
pip install -e ".[docs]"
cd docs
make html          # write docs/build/html
make livehtml      # rebuild on save, serve at http://127.0.0.1:8000
```

Treat warnings as errors (the same check used in tests and Read the Docs):

```bash
sphinx-build -W -b html docs/source docs/build/html
```

Isolated environment:

```bash
pip install tox
tox -e docs
```

