"""IR2: the 27 crop harvest icons redrawn by the icon drawing rules (note 115). Role maps in
`maps_crops.py`, helper `art-source/icons-materials/redraw/iconmap.py`. Writes
art-source/crops/icon-<crop>.png only with --write; always renders a 3x review of the new
icons into art-source/build/review/.

    python3 art-source/crops/redraw/draw_crops.py [--write]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "icons-materials", "redraw"))
from iconmap import run  # noqa: E402
from maps_crops import ICONS  # noqa: E402

run(ICONS, os.path.dirname(HERE), "ir2-crops-new-3x.png")
