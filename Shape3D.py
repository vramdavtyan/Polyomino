#### #### #### ####
#### Shape3D.py ####
#### #### #### ####

import plotly.graph_objects as go
import numpy as np


class Shape3D:
    def __init__(self, cells):
        self.cells = [tuple(c) for c in cells]
        self.size = len(self.cells)

    def normalize(self):
        min_x = min(c[0] for c in self.cells)
        min_y = min(c[1] for c in self.cells)
        min_z = min(c[2] for c in self.cells)
        return Shape3D([(x - min_x, y - min_y, z - min_z) for x, y, z in self.cells])

    def show(self, title="3D Polycube", color="#009774"):
        fig = go.Figure()

        # We generate the wireframe edges for every cube to get that "2D Edge" look
        edge_x, edge_y, edge_z = [], [], []

        for x, y, z in self.cells:
            # Solid Mesh for the cube body
            fig.add_trace(
                go.Mesh3d(
                    x=[x, x, x + 1, x + 1, x, x, x + 1, x + 1],
                    y=[y, y + 1, y + 1, y, y, y + 1, y + 1, y],
                    z=[z, z, z, z, z + 1, z + 1, z + 1, z + 1],
                    i=[7, 0, 0, 0, 4, 4, 6, 6, 4, 0, 3, 2],
                    j=[3, 4, 1, 2, 5, 6, 5, 2, 0, 1, 6, 3],
                    k=[0, 7, 2, 3, 6, 7, 1, 1, 5, 5, 7, 6],
                    color=color,
                    opacity=0.7,
                    flatshading=True,
                    showlegend=False,
                    hoverinfo="none",
                )
            )

            # Wireframe lines for the cube edges
            # Defining the 12 edges of a unit cube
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
                edge_x.extend([x + start[0], x + end[0], None])
                edge_y.extend([y + start[1], y + end[1], None])
                edge_z.extend([z + start[2], z + end[2], None])

        # Add the black wireframe as a single trace
        fig.add_trace(
            go.Scatter3d(
                x=edge_x,
                y=edge_y,
                z=edge_z,
                mode="lines",
                line=dict(color="white", width=4),
                showlegend=False,
                hoverinfo="none",
            )
        )

        fig.update_layout(
            title=title,
            scene=dict(
                xaxis=dict(visible=False),
                yaxis=dict(visible=False),
                zaxis=dict(visible=False),
                aspectmode="data",
            ),
            margin=dict(l=0, r=0, b=0, t=40),
        )
        fig.show()
