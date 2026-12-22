"""zwerg — ein abstrakter Clawd-Zwerg für claudlet.

Clawds Klotzkörper mit Schlitzaugen und vier Stummelbeinen, dazu Zipfelmütze,
Knollennase und Rauschebart. Statt am Laptop arbeitet er am Amboss, und wenn
Claude unbeaufsichtigt läuft, brennt die Grubenlampe an seiner Mütze.

Bewegungswerte kommen aus claudlets `state_rig`. Gezeichnet wird in denselben
Koordinaten wie beim eingebauten Wesen, nur mit HEAD zusätzlichen Zeilen oben
für Mütze und Sprechblase.
"""
import math
import os

from PyQt6.QtCore import QRect, QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QPainterPath, QPen

from claudlet.core import creature as C

HEAD = 7                 # zusätzliche Zeilen über dem 22x17-Raster
GRID_W, GRID_H = 22, 17 + HEAD
CX = 10.5
FLOOR = 15.8
BODY_BOTTOM = 13.0

EYE = QColor("#2A2018")
BEARD, BEARD_HI, BEARD_LO = QColor("#EFE6D2"), QColor("#FFFBF0"), QColor("#CDBF9F")
BOOT = QColor("#4A3426")
BRASS, BRASS_HI = QColor("#D9A93A"), QColor("#FFE08A")
IRON, IRON_HI, IRON_LO = QColor("#5A6070"), QColor("#8C94A6"), QColor("#3A3F4B")
WOOD = QColor("#8A5A34")
GLOW = QColor(255, 224, 138, 90)
WHITE, INK = QColor("#FFFFFF"), QColor("#2A2A30")

# Mützenfarben (Stoff, Licht, Krempe). Begleiter bekommen je eine andere.
HATS = {
    "gruen": ("#3F7D4E", "#63A873", "#2A5836"),
    "blau": ("#3566B0", "#6C9BE0", "#223F78"),
}
# ZWERG_MUETZE=blau kennzeichnet Zwerge, deren Sitzung woanders läuft
HAT = HATS.get(os.environ.get("ZWERG_MUETZE"), HATS["gruen"])
CAP_HATS = {
    "cap": ("#E0B030", "#F6D36B", "#A87C14"),
    "hardhat": ("#C8452F", "#E77A63", "#8C2A1A"),
    "beret": ("#8E3B6E", "#B8649A", "#60234A"),
    "tophat": ("#4A4F63", "#747B94", "#2F3342"),
    "propeller": ("#3E73C4", "#77A2E4", "#264C8A"),
    "beanie": ("#2C9A8A", "#62C4B6", "#1B6A5F"),
}

SPEECH = {
    "thinking": "Hmm …",
    "attention": "Darf ich?",
    "asking": "Was nun?",
    "celebrate": "Glück auf!",
    "error": "Potzblitz!",
    "angry": "Lass das!",
}

OWN_PROPS = ("laptop", "clones", "hat", "speech", "gear", "zzz", "note", "balls")


class Zwerg:
    name = "zwerg"
    grid = (GRID_W, GRID_H)
    states = C.STATES + ("work_background",)
    hats = C.HAT_KINDS
    palette = "#D97757"
    foot_row = FLOOR + HEAD
    crown_row = 3.0 + HEAD
    hearts = (8.0, 3.0 + HEAD, 1.6)
    nickname = "Clawdrin"
    persona = ("Gutmütig-brummiger Zwerg aus der Tiefe. Antwortet auf Deutsch, "
               "kurz und herzlich, gern mit Bildern aus Schmiede und Bergwerk.")
    background = """\
[Aussehen]
- Ein kleiner, klotziger Zwerg: orange wie Clawd, grüne Zipfelmütze mit Messingschnalle, langer heller Bart.
- Er schmiedet am Amboss, wenn gearbeitet wird. Läuft alles von allein, brennt seine Grubenlampe.

[Wesen]
- Fleißig, stur im besten Sinne und stolz auf saubere Arbeit.
- Feiert jeden fertigen Auftrag mit einem Krug und einem "Glück auf!"."""

    def set_lang(self, lang):
        C.set_lang(lang)

    def draw(self, p, ox, oy, u, state, frame, facing=1, autonomous=False,
             cap=None, energy=1.0, palette=None, happy=False, hovering=False,
             gaze=(0.0, 0.0), **kw):
        p.setPen(Qt.PenStyle.NoPen)
        oy += HEAD * u
        skin, skin_hi, skin_lo, _bang = C.palette_colors(palette)
        hat, hat_hi, hat_lo = (QColor(c) for c in CAP_HATS.get(cap, HAT))

        # Hintergrundaufgabe: ruhig an der Esse stehen und den Blasebalg treten
        smelting = state == "work_background"
        rig = C.state_rig("idle" if smelting else state, frame,
                          1.0 if smelting else energy, happy, autonomous, gaze)
        sx, sy = rig["sx"], rig["sy"]
        eyes = "happy" if happy else rig["eyes"]
        # nach oben begrenzt, damit die Mütze im Fenster bleibt; nach unten,
        # damit der Körper beim Hinsetzen nicht im Boden versinkt
        dy = C._snap_offset(max(-2.4, min(2.6, rig["bob"] + rig["baseline_lift"])), u)
        shear = math.tan(math.radians(rig["tilt"])) * 0.8

        def xof(col):
            return ox + (CX + (col - CX) * sx) * u

        def yof(row, shift):
            return oy + (FLOOR + (row - FLOOR) * sy + shift) * u

        def slab(c0, r0, c1, r1, color, shift):
            x0, x1 = C._r(xof(c0)), C._r(xof(c1))
            y0, y1 = C._r(yof(r0, shift)), C._r(yof(r1, shift))
            p.fillRect(QRect(x0, y0, max(1, x1 - x0), max(1, y1 - y0)), color)

        def px(col, row, w, h, color):
            """Block am Körper. Neigung ist Scherung: hohe Blöcke werden in
            Zeilen geteilt, die sich gemeinsame Kanten teilen."""
            if abs(shear) < 0.01:
                slab(col, row, col + w, row + h, color, dy)
                return
            r = row
            while r < row + h - 1e-6:
                nxt = min(row + h, math.floor(r + 1e-6) + 1.0)
                # eine Verschiebung je Rasterzeile, für alle Teile gleich
                d = C._r(shear * (FLOOR - math.floor(r + 1e-6) - 0.5) * u) / u
                slab(col + d, r, col + d + w, nxt, color, dy)
                r = nxt

        def ground(col, row, w, h, color):
            """Block, der fest auf dem Boden steht."""
            C._fill(p, ox + col * u, oy + row * u, w * u, h * u, color)

        prop = rig["prop"]
        forging = prop == "laptop"

        p.save()
        # im Sitzen legt sich der Bart auf den Boden, statt durch ihn zu hängen
        p.setClipRect(QRect(C._r(ox), C._r(oy - HEAD * u), C._r(GRID_W * u),
                            C._r((HEAD + FLOOR) * u)))
        if facing < 0:                      # nur der Körper wird gespiegelt
            p.translate(2 * (ox + CX * u), 0)
            p.scale(-1, 1)

        self._legs(ox, oy, u, p, rig, dy, skin_lo)

        # ---- Arme ----
        arm, swing = rig["arm"], rig["arm_swing"]
        beat = frame % 24                       # Hammertakt
        if forging:
            px(1.7, 8.6, 2.0, 2.2, skin_lo)
        elif smelting:
            px(1.7, 9.0, 2.0, 2.2, skin_lo)
        elif arm == "up":
            px(1.7, 5.8, 2.0, 2.6, skin_lo)
            px(17.3, 5.8, 2.0, 2.6, skin_lo)
        elif arm == "wave":
            px(1.7, 9.0, 2.0, 2.2, skin_lo)
            px(17.3, 5.8 + C._sin(frame, 16, 1.2), 2.0, 2.6, skin_lo)
        else:
            px(1.7, 9.0 + swing, 2.0, 2.2, skin_lo)
            px(17.3, 9.0 - swing, 2.0, 2.2, skin_lo)

        # ---- Körper ----
        px(3.5, 4.5, 14.0, BODY_BOTTOM - 4.5, skin)
        px(3.5, BODY_BOTTOM - 0.7, 14.0, 0.7, skin_lo)

        self._beard(px, frame, rig)
        self._eyes(px, eyes, gaze, facing)
        px(9.2, 7.9, 2.6, 1.7, skin_hi)         # Knollennase
        px(9.2, 9.1, 2.6, 0.5, skin_lo)

        self._hat(px, frame, rig, hat, hat_hi, hat_lo, autonomous)

        if forging:
            self._anvil(px, ground, beat, skin_lo)
        elif smelting:
            self._furnace(ground, frame, skin_lo)
        elif prop == "hat":                     # Skill: leuchtender Edelstein
            self._gem(px, frame)
        elif state == "celebrate":
            self._mug(px)
        p.restore()

        # ---- Requisiten bleiben ungespiegelt und aufrecht ----
        if prop == "clones":
            self._helpers(ground, frame)
        elif prop == "speech":
            self._bubble(p, ox, oy, u, state, frame)
        elif prop == "zzz":
            self._zzz(p, ox, oy, u, frame)
        elif prop == "note":
            for k in range(2):
                nb = C._sin(frame, 24, 0.7, phase=k * 0.5)
                ground(17.4 + k * 2.2, 2.6 + nb, 1.2, 1.1, BRASS)
                ground(18.2 + k * 2.2, 0.6 + nb, 0.4, 2.4, BRASS)
        elif prop == "balls":                   # jongliert mit Edelsteinen
            for k, col in enumerate(("#4FB6E0", "#E0586A", "#63C27A")):
                t = ((frame + k * 12) % 36) / 36.0
                ground(1.5 + 17.0 * t, 3.5 - 8.6 * math.sin(t * math.pi),
                       1.4, 1.4, QColor(col))
        elif prop and prop not in OWN_PROPS:
            C.draw_prop(p, ox, oy, u, prop, frame, state, dy, facing, palette)

    # ------------------------------------------------------------------ Teile

    def _legs(self, ox, oy, u, p, rig, dy, color):
        """Vier Clawd-Beine mit Stiefeln. Sinkt der Körper, werden sie kürzer
        statt im Boden zu verschwinden; hebt er ab, gehen sie mit."""
        base = FLOOR + min(0.0, dy)
        top = BODY_BOTTOM - 0.4 + dy
        for i, col in enumerate((4.3, 7.2, 11.6, 14.5)):
            lift = 0.0
            if rig["walking"]:
                phase = rig["legphase"] + (0.5 if i % 2 else 0.0)
                lift = max(0.0, math.sin(phase * 2 * math.pi)) * 1.0
            bottom = base - lift
            if bottom - top > 0.2:
                C._fill(p, ox + col * u, oy + top * u, 2.2 * u,
                        (bottom - top) * u, color)
            C._fill(p, ox + (col - 0.2) * u, oy + (bottom - 1.0) * u,
                    2.8 * u, 1.0 * u, BOOT)

    def _beard(self, px, frame, rig):
        """Stufenbart; die Spitze schwingt dem Körper leicht hinterher."""
        sway = C._sin(frame, 12 if rig["walking"] else 44,
                      0.5 if rig["walking"] else 0.25)
        px(3.5, 8.2, 1.5, 2.0, BEARD)           # Koteletten
        px(16.0, 8.2, 1.5, 2.0, BEARD)
        px(4.0, 9.8, 13.0, 1.6, BEARD)
        px(4.8, 11.4, 11.4, 1.2, BEARD)
        px(6.0 + sway * 0.4, 12.6, 9.0, 1.0, BEARD)
        px(7.4 + sway * 0.7, 13.6, 6.2, 0.8, BEARD)
        px(9.0 + sway, 14.4, 3.0, 0.7, BEARD_LO)
        for col, row, h in ((6.4, 11.2, 1.6), (10.2, 11.8, 2.0), (14.0, 11.2, 1.6)):
            px(col, row, 0.5, h, BEARD_LO)      # Strähnen
        px(6.6, 9.2, 3.4, 1.1, BEARD_HI)        # Schnauzer
        px(11.0, 9.2, 3.4, 1.1, BEARD_HI)

    def _hat(self, px, frame, rig, cloth, light, dark, autonomous):
        """Zipfelmütze: jede Stufe schmaler, die Spitze knickt um und wippt."""
        flop = C._sin(frame, 12 if rig["walking"] else 40, 0.45)
        px(4.2, 2.4, 12.6, 1.8, cloth)
        px(5.4, 0.8, 10.4, 1.6, cloth)
        px(6.9, -0.6, 7.8, 1.4, cloth)
        px(8.6 + flop * 0.4, -1.8, 5.4, 1.2, cloth)
        px(10.6 + flop * 0.7, -2.9, 4.4, 1.1, cloth)
        px(13.6 + flop, -2.6, 2.6, 1.3, dark)
        px(15.4 + flop, -1.7, 1.7, 1.7, BRASS)  # Bommel
        px(5.4, 0.8, 1.1, 3.0, light)
        px(6.9, -0.6, 1.0, 1.4, light)
        px(2.8, 3.9, 15.4, 1.5, dark)           # Krempe
        px(2.8, 3.9, 15.4, 0.4, cloth)
        if autonomous:                          # Grubenlampe
            if frame % 40 < 34:
                px(7.4, 1.4, 6.2, 5.0, GLOW)
            px(8.9, 2.4, 3.2, 3.0, IRON_LO)
            px(9.4, 2.9, 2.2, 2.0, BRASS_HI)
        else:
            px(9.2, 3.6, 2.6, 2.0, BRASS)       # Schnalle
            px(9.9, 4.2, 1.2, 0.8, dark)

    def _eyes(self, px, kind, gaze, facing):
        gx = gy = 0.0
        if kind in ("open", "focus", "up", "wide"):
            gx, gy = gaze[0] * facing * 0.6, gaze[1] * 0.3
        for side, col in ((-1, 6.2), (1, 13.6)):
            c, r = col + gx, 6.2 + gy
            if kind == "open":
                px(c, r, 1.2, 2.0, EYE)
            elif kind == "focus":
                px(c - 0.1, r + 0.7, 1.4, 1.1, EYE)
            elif kind == "up":
                px(c, r - 0.4, 1.2, 1.7, EYE)
            elif kind == "wide":
                px(c - 0.3, r - 0.3, 1.8, 2.4, EYE)
                px(c + 0.1, r, 0.6, 0.6, WHITE)
            elif kind in ("blink", "sleep"):
                w = 2.2 if kind == "sleep" else 1.4
                px(c + 0.6 - w / 2, r + 1.2, w, 0.5, EYE)
            elif kind == "x":
                for dx, dr in ((0, 0), (1.2, 0), (0.6, 0.6), (0, 1.2), (1.2, 1.2)):
                    px(c - 0.3 + dx, r + 0.1 + dr, 0.6, 0.6, EYE)
            elif kind == "happy":
                for dx, dr in ((-0.4, 0.7), (0.3, 0.1), (1.0, 0.7)):
                    px(c + dx, r + 0.4 + dr, 0.7, 0.6, EYE)
            elif kind == "squint":              # > <, zur Nase hin
                inner = 0.7 if side < 0 else -0.7
                for dr, dx in ((0.1, 0.0), (0.7, inner), (1.3, 0.0)):
                    px(c + dx, r + dr, 1.1, 0.6, EYE)

    def _anvil(self, px, ground, beat, hand):
        """Amboss vor dem Zwerg; der Hammer hebt langsam und fällt schnell."""
        ground(13.2, 12.4, 7.6, 1.3, IRON)
        ground(13.2, 12.4, 7.6, 0.4, IRON_HI)
        ground(12.2, 12.6, 1.0, 0.7, IRON)
        ground(15.4, 13.7, 3.2, 1.1, IRON_LO)
        ground(14.4, 14.8, 5.2, 1.0, IRON)
        ground(15.4, 11.8, 3.4, 0.6, QColor("#FF9A3C") if beat < 12
               else QColor("#E0662E"))          # glühendes Werkstück
        up = (beat - 4) / 16.0 if 4 <= beat < 20 else max(0.0, (24 - beat) / 4.0) \
            if beat >= 20 else 0.0
        lift = 4.6 * max(0.0, min(1.0, up))
        ground(13.6, 9.9 - lift, 4.0, 0.8, WOOD)
        ground(17.2, 9.3 - lift, 2.0, 2.5, IRON_LO)
        ground(17.2, 9.3 - lift, 2.0, 0.5, IRON_HI)
        ground(13.2, 9.3 - lift, 1.9, 1.9, hand)
        if beat < 5:                            # Funken beim Schlag
            for dx, dr in ((-2.4, -0.9), (-1.2, -2.0), (3.2, -1.9), (4.2, -0.7)):
                k = 0.6 + beat * 0.18
                ground(16.9 + dx * k, 11.4 + dr * k, 0.7, 0.7, BRASS_HI)

    def _furnace(self, ground, frame, hand):
        """Kleine Esse: der Blasebalg pumpt, die Glut atmet mit, Rauch steigt."""
        pump = 0.5 + C._sin(frame, 40, 0.5)     # 0 = zusammengedrückt
        ground(15.6, 9.4, 5.8, 6.4, IRON)
        ground(15.6, 9.4, 5.8, 0.6, IRON_HI)
        ground(17.9, 7.4, 2.4, 2.0, IRON_LO)    # Schornstein
        ground(17.5, 7.0, 3.2, 0.7, IRON)
        ground(16.6, 11.4, 3.8, 3.6, QColor("#2A1A18"))
        h = 1.4 + 1.5 * (1.0 - pump) + 0.3 * ((frame // 4) % 2)
        ground(16.9, 15.0 - h, 3.2, h, QColor("#E0662E"))
        ground(17.5, 15.0 - h * 0.7, 2.0, h * 0.7, QColor("#FF9A3C"))
        ground(18.0, 15.0 - h * 0.4, 1.0, h * 0.4, BRASS_HI)
        top = 12.6 - 1.4 * pump                 # Blasebalg
        ground(11.6, top, 4.0, 0.6, WOOD)
        ground(12.0, top + 0.6, 3.6, 14.4 - top, QColor("#6B3F2A"))
        ground(11.6, 15.0, 4.0, 0.8, WOOD)
        ground(12.6, top - 1.6, 1.9, 1.7, hand)
        for k in range(3):                      # Rauchwölkchen
            t = ((frame + k * 30) % 90) / 90.0
            size = 0.9 + 1.0 * t
            ground(18.6 + C._sin(frame, 60, 0.6, phase=k * 0.33),
                   6.0 - 9.5 * t, size, size,
                   QColor(225, 228, 235, int(190 * (1.0 - t))))

    def _gem(self, px, frame):
        b = C._sin(frame, 28, 0.4)
        if frame % 28 < 18:
            px(17.0, 4.6 + b, 4.6, 4.4, QColor(110, 210, 240, 70))
        px(18.2, 5.2 + b, 2.2, 0.8, QColor("#C9F2FF"))
        px(17.6, 6.0 + b, 3.4, 1.2, QColor("#4FB6E0"))
        px(18.5, 7.2 + b, 1.6, 0.9, QColor("#2C86B4"))

    def _mug(self, px):
        px(17.8, 3.6, 3.0, 3.0, WOOD)
        px(17.8, 4.6, 3.0, 0.5, BRASS)
        px(20.8, 4.2, 0.7, 1.7, WOOD)
        px(17.5, 2.8, 3.6, 1.0, BEARD_HI)

    def _helpers(self, ground, frame):
        """Zwei winzige Zwerge neben ihm, solange Subagenten arbeiten."""
        for k, kind in enumerate(("hardhat", "propeller")):
            b = C._sin(frame, 18, 0.4, phase=k * 0.5)
            x = 0.2 if k == 0 else 18.9
            cloth, _light, dark = (QColor(c) for c in CAP_HATS[kind])
            ground(x + 0.9, 9.8 + b, 1.0, 0.9, cloth)
            ground(x + 0.4, 10.7 + b, 2.0, 0.9, cloth)
            ground(x, 11.6 + b, 2.8, 0.5, dark)
            ground(x + 0.2, 12.1 + b, 2.4, 2.5, C.ORANGE)
            ground(x + 0.6, 12.4 + b, 0.4, 0.7, EYE)
            ground(x + 1.8, 12.4 + b, 0.4, 0.7, EYE)
            ground(x + 0.4, 13.3 + b, 2.0, 1.4, BEARD)
            ground(x + 0.3, 15.0, 0.8, 0.8, BOOT)
            ground(x + 1.7, 15.0, 0.8, 0.8, BOOT)

    def _zzz(self, p, ox, oy, u, frame):
        p.setPen(QPen(C.ZTXT))
        for i, (col, row, size) in enumerate(((17.6, 2.6, 1.2), (19.2, 0.4, 1.7))):
            f = QFont("Sans")
            f.setPointSizeF(size * u)
            f.setBold(True)
            p.setFont(f)
            drift = C._sin(frame, 50, 0.4, phase=i * 0.3)
            p.drawText(int(ox + col * u), int(oy + (row + drift) * u), "z")
        p.setPen(Qt.PenStyle.NoPen)

    def _bubble(self, p, ox, oy, u, state, frame):
        text = SPEECH.get(state)
        if not text:
            return
        n = len(text)
        shown = min(n, 1 + (frame % (n * 7 + 40)) // 7)
        f = QFont("Sans")
        f.setPixelSize(max(6, int(1.8 * u)))
        f.setBold(True)
        p.setFont(f)
        tw = p.fontMetrics().horizontalAdvance(text)
        pad, h = 0.7 * u, 2.7 * u
        x = ox + (GRID_W * u - tw) / 2.0
        y = oy - HEAD * u + 0.1 * u
        path = QPainterPath()
        path.addRoundedRect(QRectF(x - pad, y, tw + 2 * pad, h), 0.8 * u, 0.8 * u)
        p.fillPath(path, WHITE)
        p.fillRect(QRectF(ox + 7.0 * u, y + h - 1, 1.1 * u, 0.9 * u), WHITE)
        p.setPen(QPen(INK))
        p.drawText(QRectF(x, y, tw + pad, h),
                   Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                   text[:shown])
        p.setPen(Qt.PenStyle.NoPen)


AVATAR = Zwerg
