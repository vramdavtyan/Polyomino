#### #### #### ####
#### Animation.py ####
#### #### #### ####

from Draw import *
import plotly.graph_objects as go
from collections import defaultdict

# ---------------------------------------------------
# BUILD GRAPH DATA
# ---------------------------------------------------


def plotly_tree(states):

    nodes_data = {}
    edges = []

    for s in states:

        nodes_data[s["node_id"]] = {
            "shape": s["shape"],
            "depth": s["depth"],
            "pruned": s["pruned"],
        }

        if s["parent_id"] is not None:
            edges.append((s["parent_id"], s["node_id"]))

    # ---------------------------------------------------
    # CENTERED TREE LAYOUT
    # ---------------------------------------------------

    levels = defaultdict(list)

    for s in states:
        levels[s["depth"]].append(s["node_id"])

    pos = {}

    y_spacing = 4
    x_spacing = 3

    for depth, nodes in levels.items():

        count = len(nodes)

        total_width = (count - 1) * x_spacing
        start_x = -total_width / 2

        for i, node_id in enumerate(nodes):

            x = start_x + i * x_spacing
            y = -depth * y_spacing

            pos[node_id] = (x, y)

    # ---------------------------------------------------
    # DRAW POLYOMINO AS PLOTLY SHAPES
    # ---------------------------------------------------

    def polyomino_shapes(cells, center, color, size=0.35):

        cx, cy = center

        rects = []

        for x, y in cells:

            x0 = cx + x * size
            y0 = cy + y * size

            x1 = x0 + size
            y1 = y0 + size

            rects.append(
                dict(
                    type="rect",
                    x0=x0,
                    y0=y0,
                    x1=x1,
                    y1=y1,
                    line=dict(color="black", width=1),
                    fillcolor=color,
                    layer="above",
                )
            )

        return rects

    # ---------------------------------------------------
    # BUILD ANIMATION FRAMES
    # ---------------------------------------------------

    frames = []

    visible_nodes = set()
    visible_edges = set()

    for i, s in enumerate(states):

        node = s["node_id"]

        visible_nodes.add(node)

        if s["parent_id"] is not None:
            visible_edges.add((s["parent_id"], node))

        frame_shapes = []

        # -------------------------------------------
        # EDGES
        # -------------------------------------------

        edge_x = []
        edge_y = []

        for u, v in visible_edges:

            x0, y0 = pos[u]
            x1, y1 = pos[v]

            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])

        edge_trace = go.Scatter(
            x=edge_x,
            y=edge_y,
            mode="lines",
            line=dict(color="gray", width=2),
            hoverinfo="none",
        )

        # -------------------------------------------
        # POLYOMINO NODES
        # -------------------------------------------

        node_x = []
        node_y = []
        hover_text = []

        for n in visible_nodes:

            data = nodes_data[n]

            shape = data["shape"]

            x, y = pos[n]

            color = "tomato" if data["pruned"] else "cyan"

            frame_shapes.extend(polyomino_shapes(shape, (x, y), color))

            node_x.append(x)
            node_y.append(y)

            hover_text.append(f"""
                Node ID: {n}<br>
                Depth (n): {data['depth']}<br>
                Status: {'Pruned (Duplicate)' if data['pruned'] else 'Valid'}<br>
                Cells: {len(shape)}
                """)

        node_trace = go.Scatter(
            x=node_x,
            y=node_y,
            mode="markers",
            marker=dict(size=10, color="rgba(0,0,0,0)"),
            text=hover_text,
            hoverinfo="text",
        )

        # -------------------------------------------
        # CURRENT SHAPE PREVIEW
        # -------------------------------------------

        current = s

        # cx = max([p[0] for p in pos.values()]) + 8
        cx = pos[node][0] + 5
        cy = 0

        preview_shapes = polyomino_shapes(
            current["shape"], (cx, cy), "lightgreen", size=0.45
        )

        frame_shapes.extend(preview_shapes)

        # -------------------------------------------
        # FRAME
        # -------------------------------------------

        frames.append(
            go.Frame(
                data=[edge_trace, node_trace],
                layout=go.Layout(
                    shapes=frame_shapes,
                    title=f"Step {i} | Depth {current['depth']} | Pruned: {current['pruned']}",
                ),
                name=str(i),
            )
        )

    # ---------------------------------------------------
    # INITIAL FIGURE
    # ---------------------------------------------------

    fig = go.Figure(data=frames[0].data, frames=frames)

    fig.update_layout(
        width=1400,
        height=900,
        showlegend=False,
        xaxis=dict(visible=False, scaleanchor="y"),
        yaxis=dict(visible=False),
        plot_bgcolor="white",
        shapes=frames[0].layout.shapes,
        title=frames[0].layout.title.text,
        # ------------------------------------------------
        # ANIMATION BUTTONS
        # ------------------------------------------------
        updatemenus=[
            dict(
                type="buttons",
                showactive=False,
                buttons=[
                    dict(
                        label="Play",
                        method="animate",
                        args=[
                            None,
                            {
                                "frame": {"duration": 800, "redraw": True},
                                "fromcurrent": True,
                                "transition": {"duration": 0},
                            },
                        ],
                    ),
                    dict(
                        label="Pause",
                        method="animate",
                        args=[
                            [None],
                            {
                                "frame": {"duration": 0, "redraw": False},
                                "mode": "immediate",
                                "transition": {"duration": 0},
                            },
                        ],
                    ),
                ],
            )
        ],
        # ------------------------------------------------
        # SLIDER
        # ------------------------------------------------
        sliders=[
            dict(
                steps=[
                    dict(
                        method="animate",
                        args=[
                            [str(k)],
                            {
                                "frame": {"duration": 0, "redraw": True},
                                "mode": "immediate",
                            },
                        ],
                        label=str(k),
                    )
                    for k in range(len(frames))
                ],
                active=0,
            )
        ],
    )

    # ---------------------------------------------------
    # AUTO ZOOM
    # ---------------------------------------------------

    xs = [p[0] for p in pos.values()]
    ys = [p[1] for p in pos.values()]

    fig.update_xaxes(range=[min(xs) - 5, max(xs) + 15])

    fig.update_yaxes(range=[min(ys) - 5, max(ys) + 5])

    # fig.show()

    return fig


def animate_polyomino_discovery(shapes, colors):

    fig, ax = create_grid(8, 8)

    drawn_shapes = []

    def update(frame):

        if frame < len(shapes):

            shape = shapes[frame]

            draw_shape(ax, shape.cells, colors[frame % len(colors)])

            drawn_shapes.append(shape)

        return []

    anim = FuncAnimation(fig, update, frames=len(shapes), interval=800, blit=False)

    plt.close(fig)

    # IMPORTANT: generate GIF FIRST (no extra redraw logic added)
    # anim.save("shapes.gif", writer="pillow", fps=2)

    return HTML(anim.to_jshtml())
