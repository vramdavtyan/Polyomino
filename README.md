# Polyominoes

### Counting, Generating, and Visualizing Plane and Solid Polyominoes

A comprehensive Python implementation of polyomino enumeration, classification, and visualization, based on the foundational work of **Solomon W. Golomb**. This project explores the transition from simple inductive growth (BFS/DFS) to the highly optimized **Redelmeier's Algorithm**, extending into topological analysis and 3D polycubes.

## 🚀 Features

- **Advanced Enumeration**:
  - Implementation of **Redelmeier’s Algorithm** ($O(4.06^n)$) for efficient counting.
  - Comparison between **BFS**, **DFS**, and Redelmeier strategies.
  - Enumeration of **Fixed**, **One-sided**, and **Free** polyominoes.
- **Topological & Geometric Analysis**:
  - **Hole Detection**: Flood-fill algorithm to identify multiply-connected shapes (appearing at $n \ge 7$).
  - **Symmetry Classification**: Automated detection of symmetry orders ($D_4$ group in 2D, $O_h$ in 3D).
  - **Chirality**: Identification of "handed" shapes (shapes distinct from their reflections).
- **Visualization**:
  - **Interactive State-Space Trees**: Built with Plotly to visualize the "genealogy" of shape discovery.
  - **Automated Atlases**: Color-coded galleries of thousands of shapes using Matplotlib and Seaborn.
  - **3D Polycubes**: Interactive 3D visualization of solid polyominoes.
- **Combinatorial Puzzles**:
  - **Backtracking Tiling Solver**: Includes the mathematical parity proof of why the $4 \times 5$ Tetromino puzzle is impossible.

## 🛠️ Installation

1. **Clone the repository:**

   ```bash
   git clone https://github.com/vramdavtyan/Polyomino.git
   cd Polyomino
   ```

2. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

## 📂 Project Structure

- `Shape2D.py`: Core geometry engine for 2D polyominoes (transformations, canonicalization).
- `Shape3D.py`: Extension for 3D polycubes and Plotly rendering.
- `Generate.py`: The algorithmic "engine" (BFS, DFS, Redelmeier 2D/3D).
- `Draw.py`: Static plotting utilities and the color-coded Atlas gallery.
- `Animation.py`: Interactive Plotly tree visualizations.
- `Tiling.py`: Backtracking solver for rectangular tiling puzzles.
- `notebook.ipynb`: The primary narrative notebook.

## 📊 Results

The engine successfully matches the **OEIS** (Online Encyclopedia of Integer Sequences) standard counts up to $n=12$.

| Index | n   | Name       | Free  | With Holes | Without Holes | One-Sided | Fixed  |
| ----- | --- | ---------- | ----- | ---------- | ------------- | --------- | ------ |
| 0     | 1   | Monomino   | 1     | 0          | 1             | 1         | 1      |
| 1     | 2   | Domino     | 1     | 0          | 1             | 1         | 2      |
| 2     | 3   | Tromino    | 2     | 0          | 2             | 2         | 6      |
| 3     | 4   | Tetromino  | 5     | 0          | 5             | 7         | 19     |
| 4     | 5   | Pentomino  | 12    | 0          | 12            | 18        | 63     |
| 5     | 6   | Hexomino   | 35    | 0          | 35            | 60        | 216    |
| 6     | 7   | Heptomino  | 108   | 1          | 107           | 196       | 760    |
| 7     | 8   | Octomino   | 369   | 6          | 363           | 704       | 2725   |
| 8     | 9   | Nonomino   | 1285  | 37         | 1248          | 2500      | 9910   |
| 9     | 10  | Decomino   | 4655  | 195        | 4460          | 9189      | 36446  |
| 10    | 11  | Undecomino | 17073 | 979        | 16094         | 33896     | 135268 |
| 11    | 12  | Dodecomino | 63600 | 4663       | 58937         | 126759    | 505861 |

## 📖 Usage

Launch the Jupyter Notebook to explore the chapters:

```bash
jupyter notebook notebook.ipynb
```

## 📝 Mathematical Context

This project implements the **Dihedral Group $D_4$** for 2D symmetry and the **Octahedral Symmetry Group** for 3D. The Redelmeier implementation utilizes a **Forbidden Set** to maintain a unique search path, ensuring that every fixed polyomino is visited exactly once without the overhead of hash-table lookups.

---
