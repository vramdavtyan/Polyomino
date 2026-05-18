#### #### #### ####
#### Tiling.py ####
#### #### #### ####
import numpy as np


class TilingSolver:
    def __init__(self, width, height, shapes):
        self.width = width
        self.height = height
        self.board = np.zeros((width, height), dtype=int)
        # Store pieces: list of list of (all 8 transformations)
        self.pieces = []
        for s in shapes:
            # We filter for unique transformations only
            variations = []
            seen = set()
            for v in s.allTransformations():
                norm = v.normalize()
                key = tuple(norm.cells)
                if key not in seen:
                    seen.add(key)
                    variations.append(norm)
            self.pieces.append(variations)
        self.used = [False] * len(self.pieces)

    def is_valid(self, shape, ox, oy):
        for x, y in shape.cells:
            nx, ny = ox + x, oy + y
            if not (0 <= nx < self.width and 0 <= ny < self.height):
                return False
            if self.board[nx, ny] != 0:
                return False
        return True

    def solve(self):
        # Find first empty hole
        curr_r, curr_c = -1, -1
        for r in range(self.width):
            for c in range(self.height):
                if self.board[r, c] == 0:
                    curr_r, curr_c = r, c
                    break
            if curr_r != -1:
                break

        # If no holes, we win!
        if curr_r == -1:
            return True

        # Try every unused piece
        for i in range(len(self.pieces)):
            if not self.used[i]:
                for variation in self.pieces[i]:
                    # Try to place the variation so that at least one of its cells hits the hole
                    for dx, dy in variation.cells:
                        ox, oy = curr_r - dx, curr_c - dy
                        if self.is_valid(variation, ox, oy):
                            # Place
                            for sx, sy in variation.cells:
                                self.board[ox + sx, oy + sy] = i + 1
                            self.used[i] = True

                            if self.solve():
                                return True

                            # Backtrack
                            self.used[i] = False
                            for sx, sy in variation.cells:
                                self.board[ox + sx, oy + sy] = 0
        return False
