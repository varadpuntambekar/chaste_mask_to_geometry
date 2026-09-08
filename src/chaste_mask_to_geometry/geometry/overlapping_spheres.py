"""Build Chaste overlapping-spheres geometry from a cell-membrane mask.

This module is a placeholder and is **not implemented** in the current
release. The intended public function is :func:`mask_to_overlapping_spheres`.
It is not exported from :mod:`chaste_mask_to_geometry`.
"""

from pathlib import Path

from numpy.typing import ArrayLike

_NOT_IMPLEMENTED = "planned for a future release"


def mask_to_overlapping_spheres(
    mask: ArrayLike,
    output_prefix: str | Path,
    *,
    draw_graph: bool = False,
) -> None:
    """Convert a 2D binary mask into Chaste overlapping-spheres geometry.

    Planned behaviour: skeletonize the mask, create cells from the vertex mesh algorithm,
    from the cell rings - identify centroid of those rings and they beocome the centre of the spheres.
    
    Another approach could include simply identifying the cell centres from important junction nodes - or if feasible 
    treating important junction nodes as sphere centres themselves. Ultimately generating files that can be used by Chaste for an overlapping-spheres cell population.
    
    This function is not implemented yet.

    Parameters
    ----------
    mask : array-like of bool or {0, 1}, shape (N, M)
        Membrane mask. ``1`` / ``True`` on walls, ``0`` / ``False``
        elsewhere. Walls must be connected with no gaps.
    output_prefix : str or path-like
        Path without extension used for the written geometry files.
    draw_graph : bool, optional
        If True, show a matplotlib plot of the sphere centres.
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
