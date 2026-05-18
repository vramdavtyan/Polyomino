#### #### #### ####
#### Draw.py ####
#### #### #### ####
import math
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import seaborn as sns
from IPython.display import HTML
import plotly.graph_objects as go

# --- Custom palette ---
colors = {
    "green1": "#009774ff",
    "green2": "#007239ff",
    "orange1": "#d37b00ff",
    "orange2": "#ab6400ff",
    "yellow1": "#b5a301ff",
    "yellow2": "#938400ff",
    "red1": "#910016ff",
    "red2": "#ac001aff",
    "blue1": "#002f7cff",
    "blue2": "#003357ff",
    "gray1": "#a2a2a2ff",
    "gray2": "#686868ff",
}


def with_alpha(color, a):
    return matplotlib.colors.to_rgba(color, a)


# --- Custom Dark Green Seaborn Theme ---
# Base seaborn style
sns.set_theme(style="darkgrid")

# Custom colors
green_palette = [
    "#41b082c3",  # medium green
    "#331005b4",  # brown
    "#9dcd65b1",  # light green
    "#041D0FA9",  # deep forest green
    "#b8d9a3bb",  # pastel green
]


sns.set_palette(green_palette)

# Background and axes styling
plt.rcParams["figure.facecolor"] = "#021F2E"  # deep grey-green background
plt.rcParams["axes.facecolor"] = "#44694D21"  # very dark green for axes
plt.rcParams["savefig.facecolor"] = "#212121"

# Grid and ticks
plt.rcParams["grid.color"] = "#475f5dff"  # muted green-grey gridlines
plt.rcParams["axes.labelcolor"] = "lavender"
plt.rcParams["xtick.color"] = "white"
plt.rcParams["ytick.color"] = "white"
plt.rcParams["text.color"] = "lavender"


# --- Function to draw multiple cells ---
def draw_shape(ax, cells, color, rect_linewidth=0.1):
    for x, y in cells:
        rect = matplotlib.patches.Rectangle(
            (x + rect_linewidth, y + rect_linewidth),
            1 - 2 * rect_linewidth,
            1 - 2 * rect_linewidth,
            facecolor=with_alpha(color, 0.6),
            edgecolor=color,
            linewidth=4,
        )

        ax.text(
            x + 0.5,
            y + 0.5,
            f"{x},{y}",
            ha="center",
            va="center",
            color="azure",
            fontsize=8,
        )
        ax.add_patch(rect)


def create_grid(width, height):
    # scale figure size with grid size
    fig = plt.figure(figsize=(width, height))
    ax = fig.add_subplot()

    plt.xlim([-width, width])
    plt.ylim([-height, height])

    plt.grid(linewidth=1)

    ax.set_axisbelow(True)

    ax.set_aspect("equal")

    for x in range(-width, width + 1):

        if x == 0:
            continue

        if x > 0:
            y_offset = 0.3
        else:
            y_offset = -0.3

        ax.text(
            x,
            y_offset,
            str(x),
            ha="center",
            va="center",
            fontsize=10,
            color="white",
        )

    for y in range(-height, height + 1):

        if y == 0:
            continue

        if y < 0:
            x_offset = 0.3
        else:
            x_offset = -0.3

        ax.text(
            x_offset,
            y,
            str(y),
            ha="center",
            va="center",
            fontsize=10,
            color="white",
        )

    ax.spines["left"].set_position("zero")
    ax.spines["bottom"].set_position("zero")

    ax.spines["right"].set_color("none")
    ax.spines["top"].set_color("none")

    ax.set_xticks(range(-width, width + 1))
    ax.tick_params(axis="x", length=0)

    ax.set_yticks(range(-height, height + 1))
    ax.tick_params(axis="y", length=0)

    ax.set_xticklabels([])
    ax.set_yticklabels([])

    ax.tick_params(axis="both", which="both", labelsize=10)

    ax.axline((0, 0), slope=1).set_color("#475f5dff")
    ax.axline((0, 0), slope=-1).set_color("#475f5dff")

    return fig, ax


def draw_growth(p, grown_shapes):
    n = len(grown_shapes)
    if n == 0:
        return

    cols = math.ceil(math.sqrt(n))
    rows = math.ceil(n / cols)

    # Use squeeze=False to prevent errors when n=1
    fig, axes = plt.subplots(rows, cols, figsize=(cols * 4, rows * 4), squeeze=False)
    axes = axes.flatten()

    # We keep exact width calculation
    min_x, max_x, min_y, max_y = p.getBounds()
    width = max(max_x - min_x, max_y - min_y) + 2

    for i in range(n):
        ax = axes[i]

        # FIX: Normalize the child shape so its cells are shifted into the [0, width] box
        display_shape = grown_shapes[i].normalize()

        ax.set_xlim([0, width])
        ax.set_ylim([0, width])
        ax.set_aspect("equal")

        # Integer grid lines
        ax.set_xticks(range(0, int(width) + 1))
        ax.set_yticks(range(0, int(width) + 1))
        ax.grid(True, linestyle=":", alpha=0.6)

        # Draw the normalized shape
        draw_shape(ax, display_shape.cells, "#41b082")
        ax.set_title(f"Variant {i+1}", color="white")

    # Hide empty plots
    for j in range(n, len(axes)):
        axes[j].axis("off")

    plt.tight_layout()
    plt.show()


def draw_gallery(items, title="Polyomino Atlas"):
    n_items = len(items)
    if n_items == 0:
        return

    # --- DYNAMIC SCALING LOGIC ---
    if n_items <= 4:
        cols = n_items
        cell_size = 4
    elif n_items <= 16:
        cols = 4
        cell_size = 3
    elif n_items <= 100:
        cols = 10
        cell_size = 1.8
    else:
        cols = 15  # Max columns for very large sets
        cell_size = 1.3

    rows = math.ceil(n_items / cols)

    # Calculate figsize based on number of cells
    fig, axes = plt.subplots(
        rows, cols, figsize=(cols * cell_size, rows * cell_size), squeeze=False
    )
    axes = axes.flatten()

    # Normalize the grid scale: Ensures n=3 and n=8 are comparable in the same atlas
    max_dim = max([max(item["shape"].width, item["shape"].height) for item in items])
    width = max_dim + 1

    for i, item in enumerate(items):
        ax = axes[i]
        display_shape = item["shape"].normalize()

        ax.set_xlim([0, width])
        ax.set_ylim([0, width])
        ax.set_aspect("equal")

        # --- RESTORED GRID LOGIC ---
        ax.set_xticks(range(0, int(width) + 1))
        ax.set_yticks(range(0, int(width) + 1))

        ax.grid(True, linestyle=":", alpha=0.6, color=plt.rcParams["grid.color"])

        # For large galleries, we hide the numbers (labels) but keep the grid
        if n_items > 50:
            ax.set_xticklabels([])
            ax.set_yticklabels([])
        else:
            ax.tick_params(axis="both", which="major", labelsize=7, labelcolor="white")

        # Draw the normalized shape using its assigned color
        draw_shape(ax, display_shape.cells, item["color"])

        # Only show titles/labels for smaller sets to avoid clutter
        if n_items < 150:
            ax.set_title(
                f"n={item['size']}\n{item['type']}",
                color="white",
                fontsize=min(9, cell_size * 4),
            )

    # Hide empty plots
    for j in range(n_items, len(axes)):
        axes[j].axis("off")

    plt.suptitle(title, color="lavender", fontsize=max(14, cell_size * 6), y=1.02)
    plt.tight_layout()
    plt.show()


def draw_tiling_solution(board, title="Tiling Solution"):
    width, height = board.shape
    fig, ax = plt.subplots(figsize=(width, height))

    # Use existing colors
    puzzle_colors = list(colors.values())

    for x in range(width):
        for y in range(height):
            piece_id = board[x, y]
            if piece_id > 0:
                color = puzzle_colors[(piece_id - 1) % len(puzzle_colors)]
                rect = matplotlib.patches.Rectangle(
                    (x + 0.05, y + 0.05),
                    0.9,
                    0.9,
                    facecolor=with_alpha(color, 0.7),
                    edgecolor=color,
                    linewidth=2,
                )
                ax.add_patch(rect)
                ax.text(
                    x + 0.5,
                    y + 0.5,
                    str(piece_id),
                    ha="center",
                    va="center",
                    color="white",
                )

    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.set_xticks(range(width + 1))
    ax.set_yticks(range(height + 1))
    ax.grid(True, color="#475f5dff", linestyle="--")
    ax.set_aspect("equal")
    plt.title(title, color="white", fontsize=15)
    plt.show()


def draw_gallery_3d(items, title="3D Polycube Atlas"):
    n_items = len(items)
    if n_items == 0:
        return

    cols = 6  # Slightly wider for 3D
    spacing = max([len(item["shape"]) for item in items]) + 2

    fig = go.Figure()

    # To this:
    for i, item in enumerate(items):
        cells = item["shape"]  # Matches the key used in classify_polycubes
        row = i // cols
        col = i % cols

        offset_x = col * spacing
        offset_y = -row * spacing

        # Use the color from our classification
        color = item["color"]

        edge_x, edge_y, edge_z = [], [], []

        for x, y, z in cells:
            nx, ny, nz = x + offset_x, y + offset_y, z

            # Solid Mesh
            fig.add_trace(
                go.Mesh3d(
                    x=[nx, nx, nx + 1, nx + 1, nx, nx, nx + 1, nx + 1],
                    y=[ny, ny + 1, ny + 1, ny, ny, ny + 1, ny + 1, ny],
                    z=[nz, nz, nz, nz, nz + 1, nz + 1, nz + 1, nz + 1],
                    i=[7, 0, 0, 0, 4, 4, 6, 6, 4, 0, 3, 2],
                    j=[3, 4, 1, 2, 5, 6, 5, 2, 0, 1, 6, 3],
                    k=[0, 7, 2, 3, 6, 7, 1, 1, 5, 5, 7, 6],
                    color=color,
                    opacity=0.8,
                    flatshading=True,
                    hoverinfo="none",
                )
            )

            # Wireframe
            for start, end in [
                ((0, 0, 0), (1, 0, 0)),
                ((1, 0, 0), (1, 1, 0)),
                ((1, 1, 0), (0, 1, 0)),
                ((0, 1, 0), (0, 0, 0)),
                ((0, 0, 1), (1, 0, 1)),
                ((1, 0, 1), (1, 1, 1)),
                ((1, 1, 1), (0, 1, 1)),
                ((0, 1, 1), (0, 0, 1)),
                ((0, 0, 0), (0, 0, 1)),
                ((1, 0, 0), (1, 0, 1)),
                ((1, 1, 0), (1, 1, 1)),
                ((0, 1, 0), (0, 1, 1)),
            ]:
                edge_x.extend([nx + start[0], nx + end[0], None])
                edge_y.extend([ny + start[1], ny + end[1], None])
                edge_z.extend([nz + start[2], nz + end[2], None])

        fig.add_trace(
            go.Scatter3d(
                x=edge_x,
                y=edge_y,
                z=edge_z,
                mode="lines",
                line=dict(color="black", width=2),
                hoverinfo="none",
            )
        )

    fig.update_layout(
        title=title,
        scene=dict(
            xaxis_visible=False,
            yaxis_visible=False,
            zaxis_visible=False,
            aspectmode="data",
        ),
        showlegend=False,
        height=1000,
    )
    fig.show()
