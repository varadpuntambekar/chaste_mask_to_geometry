import logging
from pathlib import Path
import numpy as np

from collections import Counter
from .vertex_helpers import get_node_coordinates

logger = logging.getLogger(__name__)

    
    
def collect_node_counts(cell_rings):
    """How many times each skan node id appears across all rings."""
    counts = Counter()
    for ring in cell_rings:
        counts.update(int(n) for n in ring)
    return counts


def build_node_remap(cell_rings):
    """
    Dense remap: old skan id -> new id in 0..N-1
    Boundary: mentioned once -> 1, mentioned >1 -> 0
    """
    counts = collect_node_counts(cell_rings)
    old_ids = sorted(counts.keys())
    old_to_new = {old: i for i, old in enumerate(old_ids)}
    boundary = {old: (1 if counts[old] == 1 else 0) for old in old_ids}
    return old_to_new, boundary, counts


def remap_rings(cell_rings, old_to_new):
    return [[old_to_new[int(n)] for n in ring] for ring in cell_rings]


def write_node_file(old_to_new, boundary, skeleton, out_path="junction_only_embryo.node"):
    """
    Header: num_nodes  dim  num_attributes  boundary_markers
    Rows:   node_id  x  y  boundary_flag
    x = column, y = row (image / skan convention)
    """
    out_path = Path(out_path)
    # write in new-id order 0..N-1
    new_to_old = {new: old for old, new in old_to_new.items()}
    n_nodes = len(old_to_new)

    with out_path.open("w") as f:
        f.write(f"{n_nodes}\t2\t0\t1\n")
        for new_id in range(n_nodes):
            old = new_to_old[new_id]
            row, col = get_node_coordinates(skeleton, old)  # (y, x)
            f.write(
                f"{new_id}\t{float(col)}\t{float(row)}\t{boundary[old]}\n"
            )

    logger.info("Wrote %s with %s nodes", out_path, n_nodes)
    return out_path


def write_cell_file_remapped(remapped_rings, out_path="junction_only_embryo.cell"):
    """
    Header: num_cells  1
    Rows:   cell_id  n_nodes  v0 ... vN-1  is_boundary
    Cell boundary = 1 if any vertex is a boundary node (count==1 in original rings).
    """
    out_path = Path(out_path)
    # rebuild boundary from remapped rings: vertex appearing once overall
    counts = Counter(n for ring in remapped_rings for n in ring)
    with out_path.open("w") as f:
        f.write(f"{len(remapped_rings)}\t1\n")
        for cid, ring in enumerate(remapped_rings):
            cell_bdy = 1 if any(counts[n] == 1 for n in ring) else 0
            f.write(
                f"{cid}\t{len(ring)}\t"
                + "\t".join(map(str, ring))
                + f"\t{cell_bdy}\n"
            )
    logger.info("Wrote %s with %s cells", out_path, len(remapped_rings))
    return out_path


def plot_remapped_paths(remapped_rings, old_to_new, skeleton, linewidth=1.2, show_ids=True):
    import matplotlib.pyplot as plt
    new_to_old = {new: old for old, new in old_to_new.items()}
    fig, ax = plt.subplots(figsize=(8, 8))
    for cid, ring in enumerate(remapped_rings):
        pts = np.array(
            [get_node_coordinates(skeleton, new_to_old[n]) for n in ring], dtype=float
        )
        xs = np.r_[pts[:, 1], pts[0, 1]]
        ys = np.r_[pts[:, 0], pts[0, 0]]
        ax.plot(xs, ys, lw=linewidth)
        if show_ids:
            ax.text(xs[:-1].mean(), ys[:-1].mean(), str(cid), fontsize=7, ha="center")
    ax.set_aspect("equal", adjustable="box")
    ax.invert_yaxis()
    ax.set_title(f"{len(remapped_rings)} cells (remapped node ids 0..N-1)")
    ax.set_xlabel("x (column)")
    ax.set_ylabel("y (row)")
    plt.show()