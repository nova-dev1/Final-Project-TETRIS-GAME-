# shapes.py
# Defines tetromino shapes and the Tetromino class

from copy import deepcopy
import random

# Shape matrices (1 = filled block, 0 = empty space)
# Some shapes use 4x4 to make rotation easier (especially I-piece)
SHAPES = {
    "I": [
        [
            [0,0,0,0],
            [1,1,1,1],
            [0,0,0,0],
            [0,0,0,0]
        ]
    ],
    "O": [
        [
            [0,1,1,0],
            [0,1,1,0],
            [0,0,0,0],
            [0,0,0,0]
        ]
    ],
    "T": [
        [
            [0,1,0],
            [1,1,1],
            [0,0,0]
        ]
    ],
    "S": [
        [
            [0,1,1],
            [1,1,0],
            [0,0,0]
        ]
    ],
    "Z": [
        [
            [1,1,0],
            [0,1,1],
            [0,0,0]
        ]
    ],
    "J": [
        [
            [1,0,0],
            [1,1,1],
            [0,0,0]
        ]
    ],
    "L": [
        [
            [0,0,1],
            [1,1,1],
            [0,0,0]
        ]
    ],
}

# RGB colors for each shape
SHAPE_COLORS = {
    "I": (0, 240, 240),   # Cyan
    "O": (240, 240, 0),   # Yellow
    "T": (160, 0, 240),   # Purple
    "S": (0, 240, 0),     # Green
    "Z": (240, 0, 0),     # Red
    "J": (0, 0, 240),     # Blue
    "L": (240, 160, 0),   # Orange
}

def rotate_matrix_clockwise(matrix):
    """
    Rotate a matrix by 90 degrees clockwise and return the new matrix.
    """
    rows = len(matrix)
    cols = len(matrix[0])
    rotated = [[0 for _ in range(rows)] for _ in range(cols)]
    for i in range(rows):
        for j in range(cols):
            rotated[j][rows - 1 - i] = matrix[i][j]
    return rotated

class Tetromino:
    def __init__(self, shape_key=None, x=3, y=0):
        """
        shape_key: shape identifier ("I", "O", "T", ...)
        x, y: starting position (column, row)
        """
        if shape_key is None:
            shape_key = random.choice(list(SHAPES.keys()))
        self.key = shape_key
        self.matrix = deepcopy(SHAPES[self.key][0])
        self.x = x
        self.y = y
        self.color = SHAPE_COLORS[self.key]

    def rotate(self):
        """
        Rotate the shape 90 degrees clockwise.
        (Collision checks will be handled outside in the grid)
        """
        if self.key == "O":
            return  # O shape does not change when rotated
        self.matrix = rotate_matrix_clockwise(self.matrix)

    def move(self, dx, dy):
        """
        Move shape horizontally or vertically without collision checks.
        """
        self.x += dx
        self.y += dy

    def get_cells(self):
        """
        Return list of (x, y) coordinates of filled blocks in the shape.
        Used for collision detection and drawing.
        """
        cells = []
        for row in range(len(self.matrix)):
            for col in range(len(self.matrix[row])):
                if self.matrix[row][col]:
                    cells.append((self.x + col, self.y + row))
        return cells

    def clone_with_rotation(self):
        """
        Create a temporary rotated copy (used for checking rotation collision).
        """
        new_piece = deepcopy(self)
        new_piece.rotate()
        return new_piece

    def __repr__(self):
        return f"<Tetromino {self.key} pos=({self.x},{self.y})>"

def random_tetromino(start_x=3, start_y=0):
    """
    Create a new random tetromino at the given start position.
    """
    key = random.choice(list(SHAPES.keys()))
    return Tetromino(shape_key=key, x=start_x, y=start_y)

# Quick test if this file is run standalone
if __name__ == "__main__":
    t = Tetromino("T", x=3, y=0)
    print("Initial matrix:")
    for r in t.matrix:
        print(r)
    print("Cells:", t.get_cells())
    t.rotate()
    print("After rotate:")
    for r in t.matrix:
        print(r)
    print("Cells:", t.get_cells())