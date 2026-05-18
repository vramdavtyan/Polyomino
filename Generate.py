#### #### #### ####
#### Generate.py ####
#### #### #### ####

from Shape2D import Shape
import time
from functools import wraps
from Draw import colors
import pandas as pd


def runtime(func):
    @wraps(func)
    def wrapper(*args, **kwargs):

        start = time.perf_counter()
        result = func(*args, **kwargs)
        end = time.perf_counter()

        print(f"{func.__name__} executed in {end - start:.6f} seconds")

        return result

    return wrapper


#### #### #### #### #### #### #### ####
# BFS
#### #### #### #### #### #### #### ####


@runtime
def generateBFS(n):

    states = [
        {
            "node_id": 0,
            "shape": ((0, 0),),
            "depth": 1,
            "parent_id": None,
            "pruned": False,
        }
    ]

    # Start with monomino
    results = {1: [Shape([(0, 0)])]}

    # Maps canonical shape -> FIRST node_id where it appeared
    shape_to_node_id = {((0, 0),): 0}

    # Generate level-by-level
    for size in range(1, n):

        next_shapes = []

        # Duplicate detection INSIDE THIS LEVEL
        seen = set()

        for shape in results[size]:

            parent_shape = tuple(shape.canonical().cells)

            for grown in shape.grow():

                canon = grown.canonical()

                key = tuple(canon.cells)

                node_id = len(states)

                # NEW SHAPE
                if key not in seen:

                    seen.add(key)

                    next_shapes.append(canon)

                    # IMPORTANT:
                    # Only save FIRST occurrence
                    shape_to_node_id[key] = node_id

                    states.append(
                        {
                            "node_id": node_id,
                            "shape": key,
                            "depth": size + 1,
                            "parent_id": shape_to_node_id[parent_shape],
                            "pruned": False,
                        }
                    )

                # DUPLICATE / PRUNED
                else:

                    states.append(
                        {
                            "node_id": node_id,
                            "shape": key,
                            "depth": size + 1,
                            "parent_id": shape_to_node_id[parent_shape],
                            "pruned": True,
                        }
                    )

        results[size + 1] = next_shapes

    return results, states


#### #### #### #### #### #### #### ####
# DFS
#### #### #### #### #### #### #### ####


@runtime
def generateDFS(n):

    states = [
        {
            "node_id": 0,
            "shape": ((0, 0),),
            "depth": 1,
            "parent_id": None,
            "pruned": False,
        }
    ]

    results = {i: [] for i in range(1, n + 1)}

    seen_by_size = {i: set() for i in range(1, n + 1)}

    # root already discovered
    root_key = ((0, 0),)

    seen_by_size[1].add(root_key)

    results[1].append(Shape([(0, 0)]))

    def dfs(shape, parent_id=None):

        canon = shape.canonical()

        key = tuple(canon.cells)

        size = len(canon.cells)

        node_id = len(states)

        # DUPLICATE / PRUNED
        if key in seen_by_size[size]:

            states.append(
                {
                    "node_id": node_id,
                    "shape": key,
                    "depth": size,
                    "parent_id": parent_id,
                    "pruned": True,
                }
            )

            return

        # mark seen
        seen_by_size[size].add(key)

        # store result
        results[size].append(canon)

        # record traversal
        states.append(
            {
                "node_id": node_id,
                "shape": key,
                "depth": size,
                "parent_id": parent_id,
                "pruned": False,
            }
        )

        # stop recursion
        if size == n:
            return

        # recurse into children
        for grown in canon.grow():

            dfs(grown, node_id)

    # start recursion from children of monomino
    start = Shape([(0, 0)])

    for grown in start.grow():

        dfs(grown, 0)

    return results, states


# Example
# pBFS, statesBFS = generateBFS(4)
# pDFS, statesDFS = generateDFS(4)


def neighbors(cell):
    x, y = cell
    return [
        (x + 1, y),
        (x - 1, y),
        (x, y + 1),
        (x, y - 1),
    ]


@runtime
def Redelmeier(n):
    results = {i: [] for i in range(1, n + 1)}
    states = []
    node_counter = [0]

    def recurse(poly, untried, forbidden, parent_id):
        current_id = node_counter[0]
        node_counter[0] += 1
        size = len(poly)
        shape_key = tuple(sorted(list(poly)))

        states.append(
            {
                "node_id": current_id,
                "shape": shape_key,
                "depth": size,
                "parent_id": parent_id,
                "pruned": False,
            }
        )
        results[size].append(Shape(list(poly)))

        if size == n:
            return

        # Redelmeier's "Stack Discipline":
        # We process the 'untried' set (Reachable points)
        current_untried = list(untried)
        current_forbidden = set(forbidden)

        while current_untried:
            u = current_untried.pop(0)
            next_untried = list(current_untried)

            for nb in neighbors(u):
                # 1. BORDER State check:
                # No cells below x-axis, no cells left of origin on x-axis.
                if nb[1] < 0 or (nb[1] == 0 and nb[0] < 0):
                    continue

                # 2. FREE State check:
                # To be 'Reachable' and added to 'Untried', a cell must not be
                # Occupied (in poly), already Reachable (in untried), or Forbidden.
                if (
                    nb not in poly
                    and nb not in current_untried
                    and nb not in current_forbidden
                ):
                    next_untried.append(nb)

            # Recurse: The child inherits the Reachable (untried) set
            recurse(poly | {u}, next_untried, set(current_forbidden), current_id)

            # 3. FORBIDDEN State:
            # Once a point is exhausted, it is moved to forbidden for all siblings.
            current_forbidden.add(u)

    # Initial untried set contains only the Origin (0,0)
    # This ensures the bottom-left-most cell is always at (0,0)
    recurse({(0, 0)}, [(1, 0), (0, 1)], set(), None)

    return results, states


def fixedToFree(fixed_polyominoes):
    free_results = {}
    states = []

    # Map to keep track of canonical shapes and their assigned node_ids
    # key: tuple of cells, value: node_id
    shape_to_id = {}
    node_counter = 0

    # Sort sizes to ensure we process size 1, then 2, etc.
    for size in sorted(fixed_polyominoes.keys()):
        seen_in_size = set()
        free_results[size] = []

        for poly in fixed_polyominoes[size]:
            canon = poly.canonical()
            key = tuple(canon.cells)

            if key not in seen_in_size:
                seen_in_size.add(key)
                free_results[size].append(canon)

                # Assign a unique node_id
                current_id = node_counter
                node_counter += 1
                shape_to_id[key] = current_id

                # Find the parent_id (hierarchical link)
                parent_id = None
                if size > 1:
                    # To find the parent, we remove one cell and see
                    # which free polyomino of size n-1 it becomes.
                    parent_id = find_free_parent(canon, shape_to_id)

                states.append(
                    {
                        "node_id": current_id,
                        "shape": key,
                        "depth": size,
                        "parent_id": parent_id,
                        "pruned": False,
                    }
                )

    return free_results, states


def find_free_parent(poly, shape_to_id):
    """
    Helper to find which existing free polyomino of size n-1
    this shape was likely 'grown' from.
    """
    cells = list(poly.cells)
    for i in range(len(cells)):
        # Create a sub-shape by removing one cell
        sub_cells = cells[:i] + cells[i + 1 :]

        # We only care about valid (connected) sub-shapes
        # Note: Shape class needs to handle the creation here
        sub_poly_cells = Shape(sub_cells).canonical().cells
        sub_key = tuple(sub_poly_cells)

        if sub_key in shape_to_id:
            return shape_to_id[sub_key]

    return None


# for i in range(3):
# n = 5

# fixed, fixed_states = Redelmeier(n)

# free, free_states = fixedToFree(fixed)

# for i in range(1, n + 1):

#     print(f"n = {i} | Fixed: {len(fixed[i])} | Free: {len(free[i])}")


def classify_polyominoes(free_results):
    database = []
    for size, polys in free_results.items():
        for p in polys:
            order = p.symmetry_order()
            hole = p.has_holes()  # <--- Logic is here
            chiral = p.is_chiral()

            if hole:
                color, label = colors["red1"], "Hole"
            elif order == 8:
                color, label = colors["green1"], "Full Sym (D4)"
            elif order == 4:
                color, label = colors["blue1"], "High Sym"
            elif chiral:
                color, label = colors["yellow1"], "Chiral"
            else:
                color, label = colors["gray1"], "Standard"

            # ADD 'has_hole': hole to the dictionary below!
            database.append(
                {
                    "shape": p,
                    "size": size,
                    "type": label,
                    "color": color,
                    "has_hole": hole,  # <--- FIX: Add this line
                }
            )
    return database


###################
# 3D
###################
def neighbors3D(cell):
    x, y, z = cell
    return [
        (x + 1, y, z),
        (x - 1, y, z),
        (x, y + 1, z),
        (x, y - 1, z),
        (x, y, z + 1),
        (x, y, z - 1),
    ]


def Redelmeier3D(n):
    results = {i: [] for i in range(1, n + 1)}

    def recurse(poly, untried, forbidden):
        size = len(poly)
        results[size].append(list(poly))

        if size == n:
            return

        current_untried = list(untried)
        current_forbidden = set(forbidden)

        while current_untried:
            u = current_untried.pop(0)
            next_untried = list(current_untried)

            for nb in neighbors3D(u):
                # Origin Rule for 3D:
                # Origin must be the lexicographical minimum (z, then y, then x)
                if nb[2] < 0:
                    continue
                if nb[2] == 0 and nb[1] < 0:
                    continue
                if nb[2] == 0 and nb[1] == 0 and nb[0] < 0:
                    continue

                if (
                    nb not in poly
                    and nb not in current_untried
                    and nb not in current_forbidden
                ):
                    next_untried.append(nb)

            recurse(poly | {u}, next_untried, set(current_forbidden))
            current_forbidden.add(u)

    # Initial untried: valid neighbors of (0,0,0)
    # (1,0,0), (0,1,0), (0,0,1)
    recurse({(0, 0, 0)}, [(1, 0, 0), (0, 1, 0), (0, 0, 1)], set())
    return results


def get_3d_rotations(cells):
    """Generates all 24 rotational orientations of a 3D shape."""

    def rot_x(c):
        return (c[0], -c[2], c[1])

    def rot_y(c):
        return (c[2], c[1], -c[0])

    def rot_z(c):
        return (-c[1], c[0], c[2])

    orientations = set()
    curr = [tuple(c) for c in cells]

    for _ in range(4):  # 4 rotations around X
        for _ in range(4):  # 4 rotations around Y
            for _ in range(4):  # 4 rotations around Z
                # Normalize to (0,0,0)
                min_x = min(c[0] for c in curr)
                min_y = min(c[1] for c in curr)
                min_z = min(c[2] for c in curr)
                norm = tuple(
                    sorted([(c[0] - min_x, c[1] - min_y, c[2] - min_z) for c in curr])
                )
                orientations.add(norm)
                curr = [rot_z(c) for c in curr]
            curr = [rot_y(c) for c in curr]
        curr = [rot_x(c) for c in curr]
    return orientations


def fixedToFree3D(fixed_results):
    free_results = {}
    for size, polys in fixed_results.items():
        seen = set()
        free_results[size] = []
        for p in polys:
            # Canonical is the lexicographical minimum of all 24 rotations
            all_rots = get_3d_rotations(p)
            canon = min(all_rots)
            if canon not in seen:
                seen.add(canon)
                free_results[size].append(canon)
    return free_results


def classify_polycubes(free_3d_list):
    database = []
    for cells in free_3d_list:
        all_rots = get_3d_rotations(cells)
        unique_orientations = len(all_rots)

        # Symmetry Order in 3D (out of 24 total)
        order = 24 // unique_orientations

        # Classification for 3D
        if order == 24:
            color, label = "green", "Max Sym (Cube)"
        elif order >= 4:
            color, label = "blue", "High Sym"
        elif order >= 2:
            color, label = "yellow", "Partial Sym"
        else:
            color, label = "gray", "Asymmetric"

        database.append({"shape": cells, "order": order, "type": label, "color": color})
    return database


def generate_polyomino_report(max_n):
    names = [
        "",
        "Monomino",
        "Domino",
        "Tromino",
        "Tetromino",
        "Pentomino",
        "Hexomino",
        "Heptomino",
        "Octomino",
        "Nonomino",
        "Decomino",
        "Undecomino",
        "Dodecomino",
        "Tridecomino",
    ]

    report_data = []

    # 1. Run Redelmeier once for the max_n
    fixed_results, _ = Redelmeier(max_n)

    for n in range(1, max_n + 1):
        # 2. Get Free results for this size
        # (We do it size-by-size to save memory)
        current_fixed = {n: fixed_results[n]}
        free_results, _ = fixedToFree(current_fixed)

        # 3. Analyze Free Polyominoes (Holes)

        db = classify_polyominoes(free_results)
        count_free = len(db)
        # Make sure this matches the key 'has_hole' we just added!
        count_holes = sum(1 for item in db if item.get("has_hole", False))
        count_no_holes = count_free - count_holes

        # 4. Analyze One-Sided (Rotation only)
        # We take the fixed set and find how many are unique under rotation
        one_sided_seen = set()
        for p in fixed_results[n]:
            # Use the method we added to Shape2D
            key = tuple(p.canonical_one_sided().cells)
            one_sided_seen.add(key)
        count_one_sided = len(one_sided_seen)

        # 5. Fixed count
        count_fixed = len(fixed_results[n])

        report_data.append(
            {
                "n": n,
                "Name": names[n] if n < len(names) else f"{n}-omino",
                "Free": count_free,
                "With Holes": count_holes,
                "Without Holes": count_no_holes,
                "One-Sided": count_one_sided,
                "Fixed": count_fixed,
            }
        )

    return pd.DataFrame(report_data)
