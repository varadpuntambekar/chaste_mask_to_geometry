"""Plotting helpers for skeleton and mesh visualisations.

This module is a placeholder and is **not implemented** in the current
release. The intended public functions are :func:`plot_skeleton_graph`
and :func:`plot_vertex_mesh`. They are not exported from
:mod:`chaste_mask_to_geometry`.

``mask_to_vertex_mesh(..., draw_graph=True)`` currently plots via
:mod:`chaste_mask_to_geometry.utils.mesh_writer_helpers`. This module
will become the dedicated visualisation entry point in a later release.
"""

from numpy.typing import ArrayLike

_NOT_IMPLEMENTED = "planned for a future release"


def plot_skeleton_graph(mask: ArrayLike, *, ax=None):
    """Plot the skeleton graph extracted from a 2D membrane mask.

    Planned behaviour: skeletonize ``mask`` and draw junctions and
    branches, optionally onto a matplotlib axes.

    Parameters
    ----------
    mask : array-like of bool or {0, 1}, shape (N, M)
        Membrane mask. ``1`` / ``True`` on walls, ``0`` / ``False``
        elsewhere.
    ax : matplotlib.axes.Axes or None, optional
        Axes to draw on. If None, a new figure is created.

    Returns
    -------
    matplotlib.axes.Axes
        The axes the graph was drawn on.

    Raises
    ------
    NotImplementedError
        Always; this function is planned for a future release.
    """
    raise NotImplementedError(_NOT_IMPLEMENTED)


def plot_vertex_mesh(node_path, cell_path, *, ax=None):
    """Plot a Chaste vertex mesh from ``.node`` and ``.cell`` files.

    NOTE: A lighter version of this has been implemented and can be found in the mesh_writer_helpers module.
    The current implementation uses the ligher version to show the users a plot of the mapped cells. This function is not available to the users to use as is
    But a flag for this function is provided in the overarching function to allow for this functionality.
    Parameters
    ----------
    node_path : str or path-like
        Path to a ``.node`` file.
    cell_path : str or path-like
        Path to a ``.cell`` file.
    ax : matplotlib.axes.Axes or None, optional
        Axes to draw on. If None, a new figure is created.

    Returns
    -------
    matplotlib.axes.Axes
        The axes the mesh was drawn on.

    Raises
    ------
    NotImplementedError
        Always; this function is planned for a future release.
    """
    raise NotImplementedError(_NOT_IMPLEMENTED)
