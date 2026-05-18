import nbformat
from nbconvert import HTMLExporter
import plotly.io as pio
import json

# 1. Load the notebook
notebook_path = "notebook.ipynb"
with open(notebook_path, "r", encoding="utf-8") as f:
    nb = nbformat.read(f, as_version=4)

# 2. Fix the metadata error (The KeyError: 'state' fix)
if "widgets" in nb.metadata:
    del nb.metadata["widgets"]

# 3. Get the base HTML (Text and Matplotlib plots)
html_exporter = HTMLExporter(template_name="lab")
body, resources = html_exporter.from_notebook_node(nb)

# 4. FIND AND FIX PLOTLY ANIMATIONS
# We look for the Plotly JSON in the notebook and convert it to "Real" HTML
print("Stitching animations into HTML...")

# We will search for the Plotly placeholders that nbconvert creates
# and replace them with the 'Devastator' style HTML snippets.
for cell in nb.cells:
    if cell.cell_type == "code":
        for output in cell.get("outputs", []):
            if "data" in output and "application/vnd.plotly.v1+json" in output["data"]:
                # 1. Get the raw figure data
                fig_data = output["data"]["application/vnd.plotly.v1+json"]
                fig = pio.from_json(json.dumps(fig_data))

                # 2. Convert to Interactive HTML Snippet (supports animations)
                # We use the 'Devastator' logic here
                interactive_snippet = pio.to_html(
                    fig,
                    full_html=False,
                    include_plotlyjs=False,  # We'll add the library once at top
                    auto_play=True,  # Ensures animations start
                )

                # 3. This is the trick:
                # We append these snippets to the bottom of the HTML
                # or you can print them to see if they are generating.
                # To keep it simple, we will wrap the snippets in a
                # specific div that the browser will render.
                body = body.replace(
                    "</body>",
                    f'<div style="margin:20px;">{interactive_snippet}</div>\n</body>',
                )

# 5. Add the Plotly engine to the top
plotly_script = '<script src="https://cdn.plot.ly/plotly-latest.min.js"></script>'
body = body.replace("</head>", f"{plotly_script}\n</head>")

# 6. Save the final file
output_file = "Polyomino_Final_Interactive.html"
with open(output_file, "w", encoding="utf-8") as f:
    f.write(body)

print(f"Success! Created {output_file}")
