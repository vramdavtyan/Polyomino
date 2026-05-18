#### #### #### ####
#### Shape2D.py ####
#### #### #### ####


class Shape:
    def __init__(self, cells):
        self.cells = [tuple(cell) for cell in cells]
        self.size = len(self.cells)

        min_x, max_x, min_y, max_y = self.getBounds()
        self.min_x = min_x
        self.max_x = max_x
        self.min_y = min_y
        self.max_y = max_y

        self.width = max_x - min_x + 1
        self.height = max_y - min_y + 1

    # Compare with another shape
    def __eq__(self, other):
        return self.canonical().cells == other.canonical().cells

    def __repr__(self):
        return repr(self.cells)

    # Puts a shape inside a square relative to diagonal line of axis
    # With the purpose to draw all 8 variations so they don't overlap when draw
    def shapeInSquare(self):

        result = []

        length = 1 + max(self.max_x - self.min_x, self.max_y - self.min_y)

        for i in range(len(self.cells)):

            x = self.cells[i][0]
            y = self.cells[i][1]

            new_x = x - self.min_x  # Applying the 90-degree rotation
            new_y = y + length - self.min_y

            result.append([new_x, new_y])

        return result

    # get the edges of the shape
    def getBounds(self):
        xs = [c[0] for c in self.cells]
        ys = [c[1] for c in self.cells]
        return min(xs), max(xs), min(ys), max(ys)

    #### #### #### #### #### #### #### ####
    # All transformations
    #### #### #### #### #### #### #### ####

    # Shift the shape to given position using min x, y coordinates
    def normalize(self, pos=[0, 0]):
        result = []

        delta_x = self.min_x - pos[0]
        delta_y = self.min_y - pos[1]

        for x, y in self.cells:
            new_x = x - delta_x
            new_y = y - delta_y
            result.append([new_x, new_y])

        result.sort()

        return Shape(result)

    # Rotate Counter Clockwise 90 degrees
    def rotate90(self):
        result = []

        for x, y in self.cells:
            new_x = -y - 1
            new_y = x
            result.append((new_x, new_y))

        return Shape(result)

    def rotate180(self):
        return self.rotate90().rotate90()

    def rotate270(self):
        return self.rotate90().rotate90().rotate90()

    def flipHorizontal(self):
        result = []

        for i in range(len(self.cells)):
            x = self.cells[i][0]
            y = self.cells[i][1]

            new_x = -1 * x - 1
            new_y = y

            result.append([new_x, new_y])

        return Shape(result)

    def flipVertical(self):
        return self.flipHorizontal().rotate180()

    def flipDiagonal(self):
        return self.flipVertical().flipHorizontal()

    def allRotations(self):
        r0 = self
        r1 = r0.rotate90()
        r2 = r1.rotate90()
        r3 = r2.rotate90()
        return [r0, r1, r2, r3]

    def allFlips(self):
        result = []
        shape = Shape(self.shapeInSquare())
        result.extend(
            [shape, shape.flipHorizontal(), shape.flipVertical(), shape.flipDiagonal()]
        )

        return result

    def allTransformations(self):
        res = []
        original_rots = self.allRotations()
        flipped_rots = self.flipHorizontal().allRotations()
        res.extend(original_rots)
        res.extend(flipped_rots)
        return res

    # Return canonical representation of the shape
    def canonical(self):
        versions = []
        for shape in self.allTransformations():
            normalized = shape.normalize()
            # Store as tuple for consistency
            versions.append(tuple(normalized.cells))

        return Shape(min(versions))

    def canonical_one_sided(self):
        # FIX: Normalize each rotation so the coordinates match at (0,0)
        versions = [tuple(s.normalize().cells) for s in self.allRotations()]
        return Shape(min(versions))

    def is_chiral(self):
        # A shape is chiral if its reflection cannot be rotated to match itself
        free = self.canonical()
        one_sided = self.canonical_one_sided()
        return free.cells != one_sided.cells

    def has_holes(self):
        # Create a bounding box slightly larger than the shape
        min_x, max_x, min_y, max_y = self.getBounds()
        # Flood fill from the outside. Anything not reached and not in the shape is a hole.
        filled = set()
        to_fill = []
        # Outer boundary points
        for x in range(min_x - 1, max_x + 2):
            to_fill.append((x, min_y - 1))
            to_fill.append((x, max_y + 1))
        for y in range(min_y - 1, max_y + 2):
            to_fill.append((min_x - 1, y))
            to_fill.append((max_x + 1, y))

        to_fill = list(set(to_fill))
        shape_set = set(self.cells)

        while to_fill:
            curr = to_fill.pop()
            if curr in filled or curr in shape_set:
                continue
            x, y = curr
            if min_x - 1 <= x <= max_x + 1 and min_y - 1 <= y <= max_y + 1:
                filled.add(curr)
                for nb in [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]:
                    to_fill.append(nb)

        # Check if any cell in the bounding box is neither filled nor in the shape
        for x in range(min_x, max_x + 1):
            for y in range(min_y, max_y + 1):
                if (x, y) not in shape_set and (x, y) not in filled:
                    return True
        return False

    def symmetry_order(self):
        # How many of the 8 symmetries are identical to the normalized original?
        normalized_cells = self.normalize().cells
        count = 0
        # We use allTransformations from your existing code
        for trans in self.allTransformations():
            if trans.normalize().cells == normalized_cells:
                count += 1
        return count

    #### #### #### #### #### #### #### ####
    # Neighbor Cells
    #### #### #### #### #### #### #### ####

    @staticmethod
    def adjacent(point):
        x, y = point

        return [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]

    # Return neighboring cells of shape's given point
    def neighbors(self, point):
        return [p for p in self.adjacent(point) if p in self.cells]

    # Return the edge of the neighbor shape
    def frontier(self):
        result = set()

        for cell in self.cells:
            for n in self.adjacent(cell):
                if n not in self.cells:
                    result.add(n)

        return Shape(result)

    #### #### #### #### #### #### #### ####
    # Generation of new Shape
    #### #### #### #### #### #### #### ####

    # grow by 1 on given shape
    def grow(self):

        seen = set()
        result = []

        frontier = self.frontier().cells

        for cell in frontier:

            new_cells = list(self.cells) + [cell]

            canon = Shape(new_cells).canonical()

            key = tuple(canon.cells)

            if key not in seen:
                seen.add(key)
                result.append(canon)

        return result
