from tkinter import font as tkfont


APP_NAME = "Vending Machine"

BG = "#eef1f6"
CARD = "#ffffff"
INK = "#16202f"
MUTED = "#6c7a90"
LINE = "#dce3ee"
SOFT = "#f4f6fa"
ACCENT = "#2f6bff"
ACCENT_DARK = "#1f52cc"
SUCCESS = "#0e9f6e"
DANGER = "#d64545"
DANGER_DARK = "#b83333"
DISPLAY_BG = "#131c2d"
DISPLAY_TEXT = "#f2f6ff"
DISPLAY_MUTED = "#8296b8"
KEY_BG = "#2c3a52"
KEY_HOVER = "#3d4f6d"

FONT_FAMILY = "DejaVu Sans"
MONO_FAMILY = "DejaVu Sans Mono"

PRODUCT_COLUMNS = (
    ("code", "KODE", 80, "center"),
    ("name", "PRODUK", 250, "w"),
    ("price", "HARGA", 110, "e"),
    ("stock", "STOK", 70, "center"),
)

HISTORY_COLUMNS = (
    ("time", "WAKTU", 120, "w"),
    ("items", "PRODUK", 240, "w"),
    ("total", "TOTAL", 100, "e"),
    ("paid", "BAYAR", 100, "e"),
    ("change", "KEMBALIAN", 110, "e"),
)


def ui_font(size=11, weight="normal"):
    return (FONT_FAMILY, size, weight)


def mono_font(size=14, weight="normal"):
    return (MONO_FAMILY, size, weight)


def rupiah(amount):
    return "Rp " + f"{int(amount):,}".replace(",", ".")


def pick_fonts(root):
    global FONT_FAMILY, MONO_FAMILY
    families = set(tkfont.families(root))
    for name in ("Segoe UI", "Open Sans", "DejaVu Sans", "Arial"):
        if name in families:
            FONT_FAMILY = name
            break
    for name in ("Consolas", "JetBrains Mono", "DejaVu Sans Mono", "Courier New"):
        if name in families:
            MONO_FAMILY = name
            break
