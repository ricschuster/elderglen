"""IR1: the materials icons redrawn by the icon drawing rules (note 115). Role maps in
`maps_materials.py`; writes art-source/icons-materials/<key>.png only with --write.

    python3 art-source/icons-materials/redraw/draw_materials.py [--write]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from iconmap import run  # noqa: E402
from maps_materials import ICONS  # noqa: E402

run(ICONS, os.path.dirname(HERE), "ir1-materials-new-3x.png")
