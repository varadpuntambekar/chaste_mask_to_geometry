# This will have functions to generate a .node and a .cell file from a perfect skeleton file.
# import the necessary libraries
import logging
from pathlib import Path

import numpy as np

from numpy.typing import ArrayLike
from skan import Skeleton, summarize
from skimage.morphology import skeletonize
from ..utils.vertex_helpers import  get_all_directed_paths, path_key, walk_one_face, build_cell_rings
from ..utils.mesh_writer_helpers import plot_remapped_paths, build_node_remap, remap_rings, write_node_file, write_cell_file_remapped

logger = logging.getLogger(__name__)

def mask_to_vertex_mesh(
    mask: ArrayLike,
    output_prefix: str | Path,
    *,
    draw_graph: bool = False,
) -> None:
    """Convert a 2D binary mask of cell walls into Chaste vertex-mesh files.

    The mask is skeletonized, junctions are walked into closed cells, and two
    files are written next to ``output_prefix``:

    * ``{output_prefix}.node`` — vertex coordinates and boundary flags
    * ``{output_prefix}.cell`` — one node ring per cell

    The mask should be a gap-free 2D array: True / 1 on walls, False / 0
    elsewhere. Interior holes in the walls will break the walk.

    Parameters
    ----------
    mask : array-like of bool or {0, 1}, shape (N, M)
        Membrane mask. ``1`` / ``True`` on walls, ``0`` / ``False``
        elsewhere. Walls must be connected with no gaps.
    output_prefix : str or path-like
        Path without extension. Writes ``{output_prefix}.node`` and
        ``{output_prefix}.cell``.
    draw_graph : bool, optional
        If True, show a matplotlib plot of the remapped cells.
        Default is False.

    Returns
    -------
    None
        The function does not return a mesh object. Results are written
        to disk as ``.node`` and ``.cell`` files for Chaste.

    Raises
    ------
    ValueError
        If ``mask`` is not a 2D array.

    Notes
    -----
    Progress is reported with the standard library ``logging`` module
    (logger ``chaste_mask_to_geometry.geometry.vertex_mesh``). The
    package is silent by default. To see progress::

        import logging
        logging.basicConfig(level=logging.INFO)
    """
    binary_image = np.asarray(mask)
    if binary_image.ndim != 2:
        raise ValueError("mask must be a 2D array of boolean or 0/1 values")
    binary_image = binary_image.astype(bool)
    
    # 2. Convert the mask object to a skeleton object.
    binary_skeleton = skeletonize(binary_image)
    
    skan_skeleton = Skeleton(binary_skeleton)
    
    # Displaying branch data for the user to see.
    branch_data = summarize(skan_skeleton)
    
    # 3. Do the walking
    # Get a list of all the emergent paths from the skeleton
    directed_paths = get_all_directed_paths(skan_skeleton)

    logger.info("Found %s directed paths in the mask", len(directed_paths))
    
    used_dir = set()
# List of raw faces
    raw_faces = []

# Iterate through the directed paths
    for start in directed_paths:
        k = path_key(start)
        if k in used_dir:
            continue
        face = walk_one_face(start, directed_paths, skan_skeleton, max_steps=50)
        if face is None:
            continue

    # For every path in the face - add that to the used path directory (used_dir)
        for path in face:
            used_dir.add(path_key(path))
        # Append the face to the list of raw faces
        raw_faces.append(face)


# same cell found from several start walls → keep one
    seen = set()
    all_cell_faces = []
    for face in raw_faces:
        key = frozenset(frozenset(path) for path in face)
        if key in seen:
            continue
        seen.add(key)
        all_cell_faces.append(face)

    logger.info(
        "Found %s closed walks, %s unique cells",
        len(raw_faces),
        len(all_cell_faces),
    )
    if all_cell_faces:
        logger.debug("Example of a cell: %s", all_cell_faces[0])
        
    # 4. Remap the cell faces from skan ids to new ids (skan ids are there for all the nodes - new ids only have important nodes)
    cell_rings = build_cell_rings(all_cell_faces)
    old_to_new, boundary_flags, node_counts = build_node_remap(cell_rings)
    remapped_rings = remap_rings(cell_rings, old_to_new)

    n_boundary = sum(list(boundary_flags.values()))
    n_interior = len(boundary_flags) - n_boundary
    
    logger.debug(
        "Example remapped ring: %s",
        remapped_rings[0] if remapped_rings else None,
    )
    
    
    # 5. Draw the graph of the mesh
    prefix = str(output_prefix)
    write_node_file(old_to_new, boundary_flags, skan_skeleton, out_path=prefix + ".node")
    write_cell_file_remapped(remapped_rings, out_path=prefix + ".cell")
    if draw_graph:
        from ..utils.mesh_writer_helpers import plot_remapped_paths
        plot_remapped_paths(remapped_rings, old_to_new, skan_skeleton)
        
    return None    
