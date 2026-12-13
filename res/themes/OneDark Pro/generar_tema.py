"""Genera el tema 'OneDark Pro' (320x480, vertical) para turing-smart-screen-python.

Uso: python generar_tema.py <carpeta res/themes> <cpu> <gpu> <ram_total> <interfaz> <usuario> <host>
"""
import sys
from pathlib import Path

import ruamel.yaml
from PIL import Image, ImageDraw, ImageFont

themes = Path(sys.argv[1])
CPU_NAME, GPU_NAME, RAM_TOTAL, IFACE, USER, HOST = sys.argv[2:8]
out = themes / "OneDark Pro"
out.mkdir(exist_ok=True)
fonts_dir = themes.parent / "fonts"

W, H = 320, 480
# Paleta One Dark
BG = (40, 44, 52)
BG_DARK = (33, 37, 43)
FG = (171, 178, 191)
GUTTER = (92, 99, 112)
RED = (224, 108, 117)
GREEN = (152, 195, 121)
BLUE = (97, 175, 239)
PURPLE = (198, 120, 221)
CYAN = (86, 182, 194)
# Colores de tu starship.toml
SS_USER = (0xE6, 0x47, 0x47)
SS_HOST = (0x3A, 0xB5, 0xD4)
SS_DIR = (0x89, 0xCA, 0x6E)
SS_WHITE = (255, 255, 255)

SIZE = 16
F_BOLD = "jetbrains-mono/JetBrainsMono-Bold.ttf"
F_REG = "jetbrains-mono/JetBrainsMono-Medium.ttf"
font_b = ImageFont.truetype(str(fonts_dir / F_BOLD), SIZE)
font_r = ImageFont.truetype(str(fonts_dir / F_REG), SIZE)

L = 8        # margen izquierdo
VX = 62      # columna de valores / inicio de barras
BAR_W = 186  # ancho de barra
PX = 256     # columna del porcentaje
RX = 166     # columna derecha (etiquetas)
RV = 220     # columna derecha (valores)
ROW = 23     # distancia entre filas
GAP = 10     # espacio arriba y abajo de cada separador

im = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(im)
stats = {}


def rgb(c):
    return "%d, %d, %d" % c


def label(x, y, text, color=GUTTER, bold=False):
    d.text((x, y), text, font=font_b if bold else font_r, fill=color, anchor="lt")
    return x + d.textlength(text, font=font_b if bold else font_r)


def title(y, name, detail, color):
    x = label(L, y, name + " ", color, bold=True)
    label(x, y, detail, FG, bold=True)


def sep(y_last_row, color):
    """Dibuja el separador GAP px debajo de la última fila y devuelve la Y de la siguiente sección."""
    line_y = y_last_row + SIZE + GAP
    d.line([(L, line_y), (W - L, line_y)], fill=color, width=2)
    return line_y + 2 + GAP


def bar_bg(y):
    d.rectangle([VX, y + 2, VX + BAR_W - 1, y + 2 + 12], fill=BG_DARK)


def text(x, y, color=FG, width=0, **extra):
    t = {"SHOW": True, "X": x, "Y": y, "FONT": F_REG, "FONT_SIZE": SIZE,
         "FONT_COLOR": rgb(color), "BACKGROUND_COLOR": rgb(BG)}
    if width:
        t["WIDTH"], t["HEIGHT"] = width, SIZE + 4
    t.update(extra)
    return t


def graph(y, color):
    return {"SHOW": True, "X": VX, "Y": y + 2, "WIDTH": BAR_W, "HEIGHT": 12,
            "MIN_VALUE": 0, "MAX_VALUE": 100, "BAR_COLOR": rgb(color),
            "BAR_OUTLINE": False, "BACKGROUND_COLOR": rgb(BG_DARK)}


# ---------- Encabezado: fecha y hora ----------
y = GAP
stats["DATE"] = {"INTERVAL": 1,
                 "DAY": {"TEXT": text(L, y, FG, 150, FORMAT="EEE d MMM")},
                 "HOUR": {"TEXT": text(W - L, y, BLUE, 0, FORMAT="HH:mm", ANCHOR="rt", FONT=F_BOLD)}}
y = sep(y, GUTTER)

# ---------- CPU (Intel: azul) ----------
title(y, "CPU", CPU_NAME, BLUE)
y += ROW
label(L, y, "Uso")
bar_bg(y)
cpu = {"PERCENTAGE": {"INTERVAL": 1, "GRAPH": graph(y, BLUE), "TEXT": text(PX, y, FG, 56, SHOW_UNIT=True)}}
y += ROW
label(L, y, "Temp")
label(RX, y, "Frec")
cpu["TEMPERATURE"] = {"INTERVAL": 2, "TEXT": text(VX, y, FG, 90, SHOW_UNIT=True)}
cpu["FREQUENCY"] = {"INTERVAL": 2, "TEXT": text(RV, y, FG, 94, SHOW_UNIT=True)}
y += ROW
label(L, y, "Carga")
cpu["LOAD"] = {"INTERVAL": 5,
               "ONE": {"TEXT": text(VX + 6, y, FG, 70, SHOW_UNIT=True)},
               "FIVE": {"TEXT": text(VX + 88, y, FG, 70, SHOW_UNIT=True)},
               "FIFTEEN": {"TEXT": text(VX + 170, y, FG, 70, SHOW_UNIT=True)}}
stats["CPU"] = cpu
y = sep(y, BLUE)

# ---------- GPU (NVIDIA: verde) ----------
title(y, "GPU", GPU_NAME, GREEN)
y += ROW
label(L, y, "Uso")
bar_bg(y)
gpu = {"INTERVAL": 1, "PERCENTAGE": {"GRAPH": graph(y, GREEN), "TEXT": text(PX, y, FG, 56, SHOW_UNIT=True)}}
y += ROW
label(L, y, "VRAM")
gpu["MEMORY_USED"] = {"TEXT": text(VX, y, FG, 80, SHOW_UNIT=True)}
label(VX + 84, y, "/")
gpu["MEMORY_TOTAL"] = {"TEXT": text(VX + 100, y, GUTTER, 90, SHOW_UNIT=True)}
y += ROW
label(L, y, "Temp")
label(RX, y, "VRAM")
gpu["TEMPERATURE"] = {"TEXT": text(VX, y, FG, 90, SHOW_UNIT=True)}
gpu["MEMORY_PERCENT"] = {"TEXT": text(RV, y, FG, 94, SHOW_UNIT=True)}
stats["GPU"] = gpu
y = sep(y, GREEN)

# ---------- RAM (morado) ----------
title(y, "RAM", RAM_TOTAL, PURPLE)
y += ROW
label(L, y, "Uso")
bar_bg(y)
mem = {"INTERVAL": 2,
       "VIRTUAL": {"GRAPH": graph(y, PURPLE), "PERCENT_TEXT": text(PX, y, FG, 56, SHOW_UNIT=True)}}
y += ROW
label(L, y, "Usada")
mem["VIRTUAL"]["USED"] = text(VX, y, FG, 90, SHOW_UNIT=True)
label(RX, y, "Libre")
mem["VIRTUAL"]["FREE"] = text(RV, y, FG, 94, SHOW_UNIT=True)
y += ROW
label(L, y, "Swap")
bar_bg(y)
mem["SWAP"] = {"GRAPH": graph(y, RED)}
stats["MEMORY"] = mem
y = sep(y, PURPLE)

# ---------- Red (cian) ----------
title(y, "RED", IFACE, CYAN)
y += ROW
label(L, y, "↓", GREEN, bold=True)
label(RX, y, "↑", BLUE, bold=True)
stats["NET"] = {"INTERVAL": 1,
                "ETH": {"DOWNLOAD": {"TEXT": text(L + 18, y, FG, 136)},
                        "UPLOAD": {"TEXT": text(RX + 18, y, FG, 130)}}}
y = sep(y, CYAN)

# ---------- Pie: réplica del prompt de Starship ----------
# Línea 1: [usuario@host] <carpeta> ~
x = label(L, y, "[" + USER, SS_USER, bold=True)
x = label(x, y, "@" + HOST, SS_HOST, bold=True)
x = label(x, y, "] ", SS_WHITE, bold=True)
# Icono de carpeta (Nerd Font en la terminal; aquí dibujado)
fx, fy = x + 1, y + 3
d.rectangle([fx, fy, fx + 5, fy + 2], fill=SS_DIR)
d.rectangle([fx, fy + 2, fx + 12, fy + 11], fill=SS_DIR)
x = label(fx + 17, y, "~", SS_DIR, bold=True)
# Línea 2: ➜ y cursor
y2 = y + ROW
x = label(L, y2, "➜ ", SS_DIR, bold=True)
label(x, y2, "▌", FG, bold=True)

bottom = y2 + SIZE
if bottom > H - 2:
    raise SystemExit("El diseño no cabe: termina en y=%d" % bottom)

im.save(out / "background.png")

theme = {
    "author": "benanxio (OneDark Pro)",
    "display": {"DISPLAY_SIZE": '3.5"', "DISPLAY_ORIENTATION": "portrait", "DISPLAY_RGB_LED": rgb(BLUE)},
    "static_images": {"BACKGROUND": {"PATH": "background.png", "X": 0, "Y": 0, "WIDTH": W, "HEIGHT": H}},
    "STATS": stats,
}
yaml = ruamel.yaml.YAML()
yaml.default_flow_style = False
with open(out / "theme.yaml", "w") as f:
    f.write("---\n")
    yaml.dump(theme, f)
print("Tema generado en", out, "- termina en y =", bottom)
