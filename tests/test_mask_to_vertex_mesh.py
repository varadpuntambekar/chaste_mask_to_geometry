import numpy as np
import pytest
from skimage.draw import line

from chaste_mask_to_geometry import mask_to_vertex_mesh


def _draw_seg(mask, start, end):
    rr, cc = line(start[0], start[1], end[0], end[1])
    mask[rr, cc] = True


def triangle_cell_mask():
    """One triangular cell whose corners are degree-3 junctions."""
    mask = np.zeros((40, 40), dtype=bool)
    a, b, c = (10, 20), (28, 8), (28, 32)
    _draw_seg(mask, a, b)
    _draw_seg(mask, b, c)
    _draw_seg(mask, c, a)
    _draw_seg(mask, a, (2, 20))
    _draw_seg(mask, b, (36, 2))
    _draw_seg(mask, c, (36, 38))
    return mask


def test_mask_to_vertex_mesh_writes_node_and_cell_files(tmp_path):
    prefix = tmp_path / "mesh"
    mask_to_vertex_mesh(triangle_cell_mask(), prefix)

    node_path = tmp_path / "mesh.node"
    cell_path = tmp_path / "mesh.cell"
    assert node_path.is_file()
    assert cell_path.is_file()

    node_header = node_path.read_text().splitlines()[0].split()
    cell_header = cell_path.read_text().splitlines()[0].split()
    n_nodes = int(node_header[0])
    n_cells = int(cell_header[0])
    assert n_nodes >= 3
    assert n_cells >= 1


def test_mask_to_vertex_mesh_rejects_non_2d_mask(tmp_path):
    with pytest.raises(ValueError, match="2D"):
        mask_to_vertex_mesh(np.ones((4, 4, 2), dtype=bool), tmp_path / "mesh")
