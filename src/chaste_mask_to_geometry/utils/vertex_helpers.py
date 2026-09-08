# This will have internal functions that will help process the skeleton file into a final vertex file

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt


def get_imp_nodes(skeleton):
    '''
    Returns a list of all the imp nodes in the skeleton
    IMP nodes are the nodes that have a degree of 3
    checks if there are any other nodes in extreme vicinity like within 2-3 pixels and removes them from the list
    '''
    imp_nodes = [i for i, d in enumerate(skeleton.degrees) if i > 0 and d == 3] # degree must be 3 as boundary for the mesh is still internal for the skeletonized image.
    return imp_nodes

def get_node_coordinates(skeleton, node_id):
    '''
    Returns the coordinates of the node
    first y and then x i.e. row and column
    '''
    return skeleton.coordinates[node_id]

def get_emergent_paths_from_skeleton(node_id, skeleton):
    '''
    Identifies all the relevant skeleton.paths that emerge from a node
    We don't want paths that end at a non_imp node hence we only select for those paths that end at an imp node
    Paths must start from that node_id
    '''
    paths_emerging = []
    for i in range(skeleton.n_paths):
        new_path = [skeleton.path(i)[0], skeleton.path(i)[-1]]
        if new_path[0] == node_id:
                # Only add the path if it's not already in the list
                if new_path not in paths_emerging:       
                    paths_emerging.append(new_path)
            
    return paths_emerging
    

def get_emergent_paths_from_undirected_paths(node_id, undirected_paths):
    '''
    Args:
        node_id: node_id of the node
        undirected_paths: list of undirected paths
    Returns:
        list of emergent paths from the node_id
    '''
    paths_emerging = []
    for i in undirected_paths:
        if i[0] == node_id:
            paths_emerging.append(i)
    
    return paths_emerging

def flip_path(path):
    '''
    Args:
        path: list of 2 node_ids
    Returns:
        path: list of 2 node_ids in reverse order
    '''
    return path[::-1]


def get_all_directed_paths(skeleton):
    '''
    Args:
        skeleton: skeleton object
    Returns:
        all_directed_paths: list of all directed paths - one path is a list of 2 node_ids
    '''
    undirected_paths = []

    for i in get_imp_nodes(skeleton):
        for j in get_emergent_paths_from_skeleton(i, skeleton):
            undirected_paths.append(j)
    
    all_directed_paths = []
    for i in undirected_paths:
        all_directed_paths.append(i)
        all_directed_paths.append(flip_path(i))
    
    return all_directed_paths


def path_key(path):
    '''
    Args:
        path: list of 2 node_ids
    Returns:
        path_key: tuple of 2 node_ids
    '''
    return (int(path[0]), int(path[1]))


def paths_leaving(node_id, directed):
    '''
    Every directed wall that starts at this node (both orientations).
    
    Args:
        node_id: node_id of the node
        directed: list of directed paths
    Returns:
        out: list of directed paths that start at the node_id
    '''
    node_id = int(node_id)
    out = []
    seen = set() # Set to keep track of the paths that have been seen
    for path in directed:
        # Convert the path to a list of node_ids
        p = [int(path[0]), int(path[1])]
        # Check if the first node_id is the node_id
        if p[0] != node_id:
            continue
        # Get the path_key
        k = path_key(p)
        # If the path_key is not in the seen set, add it to the seen set and append the path to the out list
        if k not in seen:
            seen.add(k)
            out.append(p)
    return out


def turn_degrees(incoming, outgoing, skeleton):
    '''
    Signed turn from incoming wall to outgoing wall, in degrees.
    
    Args:
        incoming: list of 2 node_ids
        outgoing: list of 2 node_ids
        skeleton: skan Skeleton used to look up node coordinates
    Returns:
        out: float in degrees
    '''
    # Get the coordinates of the nodes
    p1 = get_node_coordinates(skeleton, incoming[0])
    p2 = get_node_coordinates(skeleton, incoming[1])
    p3 = get_node_coordinates(skeleton, outgoing[0])
    p4 = get_node_coordinates(skeleton, outgoing[1])
    # Calculate the vectors
    v1 = p2 - p1
    v2 = p4 - p3
    
    # Calculate the dot product
    dot = float(v1[0] * v2[0] + v1[1] * v2[1])
    # Calculate the cross product
    cross = float(v1[0] * v2[1] - v1[1] * v2[0])
    # Return the angle in degrees
    return np.degrees(np.arctan2(cross, dot))


def wrap_0_360(deg):
    '''
    Wraps the angle to the range 0 to 360 degrees
    '''
    # Get the angle in degrees
    d = float(deg) % 360.0
    # If the angle is less than 0, add 360 degrees to it
    if d < 0:
        d += 360.0
    return d


def next_left_path(incoming, leaving, skeleton):
    '''
    Next wall around the node in the +angle direction.
    Drops the reverse of the wall you just arrived on.
    
    Args:
        incoming: list of 2 node_ids
        leaving: list of directed paths that start at the node_id
        skeleton: skan Skeleton used to look up node coordinates
    Returns:
        best: list of 2 node_ids
    '''
    # Get the reverse of the incoming wall
    reverse = [incoming[1], incoming[0]]
    # Initialize the best path and the best angle
    best = None
    best_ang = 361.0 
    # Iterate through the leaving paths
    for path in leaving:
        # If the path is the reverse of the incoming wall, skip it
        if path == reverse:
            continue
        # If the first node_id of the path is not the node_id, skip it
        if path[0] != incoming[1]:
            continue
        # Calculate the angle between the incoming and the path
        ang = wrap_0_360(turn_degrees(incoming, path, skeleton))
        # If the angle is 0 or 360 degrees, skip it
        if ang < 1e-6 or ang > 360.0 - 1e-6:
            continue
        # If the angle is less than the best angle, update the best path and the best angle
        if ang < best_ang:
            best_ang = ang
            best = path
    return best


def walk_one_face(start_path, directed, skeleton, max_steps=50):
    '''
    Left-hand walk from a directed wall.
    Closes only if we are about to traverse start_path again.
    Does not mark anything used; caller does that if the walk closes.
    
    This function is to get one face from a particular starting path.
    
    Args:
        start_path: list of 2 node_ids
        directed: list of directed paths
        skeleton: skan Skeleton used to look up node coordinates
        max_steps: maximum number of steps to take
    Returns:
        loop: list of 2 node_ids
    '''
    # Initialise the starting paths
    start_path = [int(start_path[0]), int(start_path[1])]
    # Initialise the loop
    loop = [start_path]
    # Initialise the current path
    current = start_path
    # Iterate through the maximum number of steps
    for _ in range(max_steps):
        # Get the next node
        node = current[1]
        # Get the leaving paths
        leaving = paths_leaving(node, directed)
        # If the number of leaving paths is less than 2, return None because we can't walk any further
        if len(leaving) < 2:
            return None
        # Get the next left path - This is the key part of the code i.e. we pick the next best path based on the angle between the incoming and outgoing paths
        chosen = next_left_path(current, leaving, skeleton)
        if chosen is None:
            return None
        # If the chosen path is the start path, return the loop
        if path_key(chosen) == path_key(start_path):
            # If the loop has at least 3 paths, return the loop
            if len(loop) >= 3:
                return loop
            # If the loop has less than 3 paths, return None - because we need at least 3 paths to form a loop
            return None
        # If the chosen path is already in the loop, return None
        if path_key(chosen) in {path_key(p) for p in loop}:
            return None
        loop.append(chosen)
        current = chosen

    return None


def dedupe_faces_by_edge_set(faces):
    '''
    Remove duplicate faces found from different start paths.
    
    Args:
        faces: list of lists of lists of node_ids
    Returns:
        unique: list of lists of lists of node_ids with no duplicates
    '''
    seen = set()
    unique = []
    for face in faces:
        # undirected edge key for dedupe
        edge_key = frozenset(tuple(sorted((int(a), int(b)))) for a, b in face)
        if edge_key in seen:
            continue
        seen.add(edge_key)
        unique.append([[int(a), int(b)] for a, b in face])
    return unique


def face_to_node_ring(face):
    """Face is list of directed [start, end] paths in walk order -> node ring.
    
    Args:
        face: list of lists of node_ids example: Face 0 [[136, 262], [262, 604], [604, 625], [625, 377], [377, 196], [196, 136]]
    Returns:
        nodes: list of node_ids - This is the output format that is needed for the chaste .cell file.
    """
    if len(face) < 3:
        return None
    nodes = [int(p[0]) for p in face]
    # basic closure consistency check: end of each edge equals start of next
    for i in range(len(face)):
        a0, b0 = face[i]
        a1, b1 = face[(i + 1) % len(face)]
        # If the end of the current edge does not equal the start of the next edge, return None
        if int(b0) != int(a1):
            return None
    # reject repeated nodes (self-intersections / broken rings)
    if len(nodes) != len(set(nodes)):
        return None
    return nodes


def build_cell_rings(all_cell_faces):
    '''
    This function is to build the cell rings from the all_cell_faces.
    
    Args:
        all_cell_faces: list of lists of lists of node_ids
    Returns:
        rings: list of lists of node_ids
        Used for plotting the cell
    '''
    # Remove duplicate faces found from different start paths
    unique_faces = dedupe_faces_by_edge_set(all_cell_faces)
    rings = []
    # For every face in unique faces - convert to node ring
    for face in unique_faces:
        ring = face_to_node_ring(face)
        # If the ring is not None, append it to the list of rings
        if ring is not None:
            rings.append(ring)
    return rings