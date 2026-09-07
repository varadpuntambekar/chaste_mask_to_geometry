# This will have functions to generate a .node and a .cell file from a perfect skeleton file.
# import the necessary libraries
import numpy as np
import matplotlib.pyplot as plt
from skimage import morphology
from skimage import skeletonize
from skan import Skeleton, summarize

from utils.vertex_helpsrs import get_imp_nodes, get_emergent_paths_from_skeleton, flip_path, get_all_directed_paths, path_key, walk_one_face, build_cell_rings
from utils.mesh_writer_helpers import plot_remapped_paths, build_node_remap, remap_rings, write_node_file, write_cell_file_remapped

def mask_to_vertex_mesh(mask_file, output_file_name=None, draw_graph=False, filename_prefix=None):
    '''
    This is the main user_facing function that the users will be able to call.
    Based on my code - later on when we add Nathan's code as well we'll be able to do the image to skeleton conversion as well.
    This function assumes that the binary file that the user imports is the perfect binary image meaning there are no gaps/holes in the binary file.
    Args:
        mask_file: The mask file is a binary file that is 1 when a pixel is on (white) and 0 when off (black)
        Optional - name of the output files.
        Maybe some others that we'll figure out as we go on building this function
    Returns:
        The function doesn't return anything, it just writes the node and cell files to the output directory.
    '''
    
    # 1. Read the mask object.
    binary_image = mask_file
    
    # 2. Convert the mask object to a skeleton object.
    skeleton = Skeleton(binary_image)
    
    # Displaying branch data for the user to see.
    branch_data = summarize(skeleton)
    
    # 3. Do the walking
    # Get a list of all the emergent paths from the skeleton
    directed_paths = get_all_directed_paths(skeleton)

    print(f"In the uploaded binary image there are {len(directed_paths)} directed paths.")
    
    used_dir = set()
# List of raw faces
    raw_faces = []

# Iterate through the directed paths
    for start in directed_paths:
        k = path_key(start)
        if k in used_dir:
            continue
        face = walk_one_face(start, directed_paths, max_steps=50)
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

    print(f"In the uploaded binary image there are {len(raw_faces)} closed walks, {len(all_cell_faces)} unique cells")
    if all_cell_faces:
        print(f"Example of a cell: {all_cell_faces[0]}")
        
    # 4. Remap the cell faces from skan ids to new ids (skan ids are there for all the nodes - new ids only have important nodes)
    cell_rings = build_cell_rings(all_cell_faces)
    old_to_new, boundary_flags, node_counts = build_node_remap(cell_rings)
    remapped_rings = remap_rings(cell_rings, old_to_new)

    n_boundary = sum(list(boundary_flags.values()))
    n_interior = len(boundary_flags) - n_boundary
    
    print("example remapped ring:", remapped_rings[0] if remapped_rings else None)
    
    
    # 5. Draw the graph of the mesh
    write_node_file(old_to_new, boundary_flags, out_path=filename_prefix + ".node")
    write_cell_file_remapped(remapped_rings, out_path=filename_prefix + ".cell")
    if draw_graph:
        plot_remapped_paths(remapped_rings, old_to_new)
        
    return None    
