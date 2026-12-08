"""IR3: the 39 forage pickup icons redrawn by the icon drawing rules (note 115). Role maps in
`maps_forage.py`, helper `art-source/icons-materials/redraw/iconmap.py`. Writes
art-source/icons-forage/forage-<name>.png only with --write; always renders a 3x review of the
new icons into art-source/build/review/.

    python3 art-source/icons-forage/redraw/draw_forage.py [--write]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "icons-materials", "redraw"))
from iconmap import run  # noqa: E402
from maps_forage import ICONS  # noqa: E402

run(ICONS, os.path.dirname(HERE), "ir3-forage-new-3x.png")
