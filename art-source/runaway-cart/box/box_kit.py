"""Helpers for the pictures around The Runaway Cart (`box/`): `things_kit.py` with a few more
colours and its own folder. The cabinet keeps to ramps that the home palette variant leaves
alone (sage, azure, gold, cream, amber), since the export recolours with that variant."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import kit  # noqa: E402
from kit import IDX, canvas, dot, layer, outline, over, px  # noqa: E402,F401
from things_kit import rows  # noqa: E402,F401

ROOT = kit.ROOT
MORE = {
    "!": ("cream", 0),  # walnut, dark to light: ! U j h
    "<": ("sage", 0), "-": ("sage", 1), "=": ("sage", 2), "~": ("sage", 3), "^": ("sage", 4),
    "(": ("azure", 0), ")": ("azure", 1), "[": ("azure", 2), "]": ("azure", 3), "{": ("azure", 4),
    "$": ("amber", 3),
}
IDX.update({c: px.INDEX_OF[v] for c, v in MORE.items()})


def path(name):
    return os.path.join(HERE, name + ".png")


def read(name):
    return px.read_indexed(path(name))


def save(pics):
    for name, a in pics.items():
        if os.path.exists(path(name)) and "--force" not in sys.argv:
            print("kept", name)
        else:
            px.write_indexed(a, path(name))
