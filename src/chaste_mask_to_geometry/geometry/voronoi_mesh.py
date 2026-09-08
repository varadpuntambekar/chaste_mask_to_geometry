"""Build a Voronoi vertex mesh from a cell-membrane mask.

This module is a placeholder and is **not implemented** in the current
release. The intended public function is :func:`mask_to_voronoi_mesh`.
It is not exported from :mod:`chaste_mask_to_geometry`.

Unlike :func:`~chaste_mask_to_geometry.mask_to_vertex_mesh`, the planned
implementation tessellates from a node map only (junction coordinates),
rather than walking skeleton edges into cell rings.
"""

from pathlib import Path

from numpy.typing import ArrayLike

_NOT_IMPLEMENTED = "planned for a future release"


def mask_to_voronoi_mesh(
    mask: ArrayLike,
    output_prefix: str | Path,
    *,
    draw_graph: bool = False,
) -> None:
    """Convert a 2D binary mask into a Chaste Voronoi vertex mesh.

    Planned behaviour: skeletonize the mask, collect important nodes,
    compute a Voronoi tessellation of those points, and write
    ``.node`` and ``.cell`` files for a Chaste vertex simulation.

    Parameters
    ----------
    mask : array-like of bool or {0, 1}, shape (N, M)
        Membrane mask. ``1`` / ``True`` on walls, ``0`` / ``False``
        elsewhere. Walls must be connected with no gaps.
    output_prefix : str or path-like
        Path without extension. Will write ``{output_prefix}.node`` and
        ``{output_prefix}.cell``.
    draw_graph : bool, optional
        If True, show a matplotlib plot of the Voronoi cells.
        Default is False.

    Returns
    -------
    None
        Results will be written to disk. No mesh object is returned.

    Raises
    ------
    NotImplementedError
        Always; this function is planned for a future release.
    """
    raise NotImplementedError(_NOT_IMPLEMENTED)
