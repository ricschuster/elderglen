"""IR1: the forage goods icons redrawn by the icon drawing rules (note 115). Role maps in
`maps_forage.py`; helper shared with the materials set. Writes
art-source/icons-forage-goods/<key>.png only with --write.

    python3 art-source/icons-forage-goods/redraw/draw_forage.py [--write]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "icons-materials", "redraw"))
from iconmap import run  # noqa: E402
from maps_forage import ICONS  # noqa: E402

run(ICONS, os.path.dirname(HERE), "ir1-forage-new-3x.png")
