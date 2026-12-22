# claudlet-zwerg

Ein abstrakter Clawd-Zwerg als Figur für [Claudlet](https://github.com/YeeDochi/Claudlet),
das Desktop-Maskottchen, das live auf Claude Code reagiert.

![Der Zwerg in allen Posen](vorschau.png)

- Arbeitet Claude, hämmert er am Amboss.
- Ist etwas fertig, hebt er den Krug: „Glück auf!“
- Braucht Claude eine Freigabe, fragt er „Darf ich?“
- Arbeiten Subagenten mit, stehen zwei Mini-Zwerge neben ihm.
- Läuft Claude unbeaufsichtigt, brennt seine Grubenlampe.
- Läuft nach Claudes Antwort noch eine Hintergrundaufgabe, bedient er die Esse (braucht den Patch unten).
- Mit `ZWERG_MUETZE=blau` in der Umgebung trägt er eine blaue Mütze, etwa für Sitzungen auf einem Server.

## Installation

Claudlet muss installiert sein. Getestet mit Version 2.7.0 unter KDE Plasma 6 (Wayland).

```bash
git clone https://github.com/itsSivvis/claudlet-zwerg.git ~/code/claudlet-zwerg
mkdir -p ~/.config/claudlet/creatures
ln -s ~/code/claudlet-zwerg ~/.config/claudlet/creatures/zwerg
```

Danach in `claudlet-config ui` die Figur `zwerg` auswählen.

## Hintergrundaufgaben anzeigen

Claudlet 2.7.0 zeigt normale Hintergrundbefehle nicht an. `claudlet-hintergrund.patch`
ergänzt dafür den Zustand `work_background`:

```bash
cd ~/code/claudlet
git apply ~/code/claudlet-zwerg/claudlet-hintergrund.patch
uv tool install --reinstall-package claudlet ~/code/claudlet
```

## Vorschau rendern

`vorschau.py` zeichnet alle Zustände in ein Bild. Es braucht das Python, in dem
Claudlet installiert ist, zum Beispiel bei einer Installation mit `uv tool`:

```bash
"$(uv tool dir)/claudlet/bin/python" vorschau.py vorschau.png
```

## Hinweis

Inoffizielles Fanprojekt, nicht mit Anthropic verbunden. Clawd und Claude gehören Anthropic.

## Lizenz

[MIT](LICENSE)
