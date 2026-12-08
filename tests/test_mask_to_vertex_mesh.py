import numpy as np
import pytest
from skimage.draw import line

from chaste_mask_to_geometry import mask_to_vertex_mesh


def _draw_seg(mask, start, end):
    # Draw a line segment between two points on a mask
    rr, cc = line(start[0], start[1], end[0], end[1])
    # Set the pixels on the line to True
    mask[rr, cc] = True


def triangle_cell_mask():
    """One triangular cell whose corners are degree-3 junctions."""
    # Create a mask of size 40x40
    mask = np.zeros((40, 40), dtype=bool)
    # Define the corners of the triangle
    a, b, c = (10, 20), (28, 8), (28, 32)
    # Draw the triangle - draw segment draws a triangle using the skimage.draw line function
    _draw_seg(mask, a, b)
    _draw_seg(mask, b, c)
    _draw_seg(mask, c, a)
    # Draw the diagonal of the triangle
    _draw_seg(mask, a, (2, 20))
    _draw_seg(mask, b, (36, 2))
    _draw_seg(mask, c, (36, 38))
    return mask


def gapped_triangle_mask():
    """Triangle with a hole in the base wall so the cell cannot close."""
    # Create a mask of size 40x40
    mask = triangle_cell_mask()
    # Create a hole in the base wall by setting the pixels to False
    mask[28, 16:24] = False
    return mask


def test_triangle_mask_writes_one_three_vertex_cell(tmp_path):
    # NOTE - This is a test for the test
    # Test that the triangle mask writes one three vertex cell
    # Create a temporary path for the mesh
    prefix = tmp_path / "mesh"
    # Because the function doesn't return anything we need to run the function to create the files
    mask_to_vertex_mesh(triangle_cell_mask(), prefix)

    # Read the node and cell files
    node_lines = (tmp_path / "mesh.node").read_text().splitlines()
    cell_lines = (tmp_path / "mesh.cell").read_text().splitlines()

    # Test that the node file has the correct number of nodes and vertices - first line is the header
    assert node_lines[0].split() == ["3", "2", "0", "1"]
    assert len(node_lines) == 4

    # Test that the cell file has the correct number of cells and vertices - first line is the header
    cell_header = cell_lines[0].split()
    assert cell_header[0] == "1"
    assert len(cell_lines) == 2

    # Test that the cell file has the correct number of vertices and vertex ids
    cell_row = cell_lines[1].split()
    n_vertices = int(cell_row[1])
    vertex_ids = cell_row[2 : 2 + n_vertices]
    assert n_vertices == 3
    assert len(vertex_ids) == 3
    assert len(set(vertex_ids)) == 3

    # Test that the gapped wall produces zero cells


def test_gapped_wall_produces_zero_cells(tmp_path):
    # Create a temporary path for the mesh
    prefix = tmp_path / "gapped"
    # Because the function doesn't return anything we need to run the function to create the files
    mask_to_vertex_mesh(gapped_triangle_mask(), prefix)

    # Read the cell file
    cell_header = (tmp_path / "gapped.cell").read_text().splitlines()[0].split()
    # Test that the gapped wall produces zero cells - first line is the header
    assert cell_header[0] == "0"


def test_mask_to_vertex_mesh_rejects_non_2d_mask(tmp_path):
    # Test that the function rejects a non-2d mask
    with pytest.raises(ValueError, match="2D"):
        mask_to_vertex_mesh(np.ones((4, 4, 2), dtype=bool), tmp_path / "mesh")
