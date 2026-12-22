"""Alle Zustände des Zwergs als ein Bild: python vorschau.py ziel.png"""
import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PyQt6.QtGui import QColor, QGuiApplication, QImage, QPainter

from claudlet.core import avatars, creature as C

app = QGuiApplication([])
z = avatars._load_dir(os.path.dirname(os.path.abspath(__file__)))()
U, COLS = 6, 8
W, H = z.grid[0] * U + 12, z.grid[1] * U + 24
shots = [(s, 60, {}) for s in z.states] + [
    ("work_computer", 72, {}), ("work_computer", 90, {}),
    ("autopilot", 60, {"autonomous": True}), ("walk", 63, {"facing": -1}),
    ("walk", 69, {}), ("idle", 60, {"happy": True}), ("idle", 10, {"energy": 0.1}),
    ("work_background", 90, {}), ("work_background", 110, {"facing": -1}),
    ("idle", 60, {"cap": "beret"}), ("work_computer", 60, {"facing": -1}),
]
rows = -(-len(shots) // COLS)
img = QImage(COLS * W, rows * H, QImage.Format.Format_ARGB32)
img.fill(QColor("#59708A"))
p = QPainter(img)
for i, (state, frame, kw) in enumerate(shots):
    x, y = (i % COLS) * W + 6, (i // COLS) * H + 18
    p.setPen(QColor("white"))
    p.drawText(x, y - 5, " ".join([state, *map(str, kw.values())]))
    p.fillRect(x, int(y + z.foot_row * U), W - 12, 1, QColor(255, 255, 255, 90))
    z.draw(p, x, y, U, state, frame, palette=C.PALETTES["default"], **kw)
p.end()
img.save(sys.argv[1])
