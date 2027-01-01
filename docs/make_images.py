"""Save each chart of examples/tour.ipynb as an image for the README and the documentation.

Needs the kaleido package. Run from anywhere: python docs/make_images.py
"""
from tour import IMAGES, ROOT, draw_charts

for name, fig, _ in draw_charts():
    path = IMAGES / f"{name}.png"
    fig.write_image(path, scale=2)
    print(path.relative_to(ROOT).as_posix())
