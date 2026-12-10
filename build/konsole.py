#!/usr/bin/env python3
"""Generate the CB Monitor Konsole colour schemes and check text contrast.

Usage: python3 build/konsole.py   (run from the cb-monitor folder)
Writes konsole/CB-Monitor.colorscheme and konsole/CB-Monitor-Night.colorscheme.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "konsole")

# Slots: Background, Foreground, then Color0..7 (black, red, green, yellow, blue, magenta, cyan, white).
# Each slot is (normal, intense, faint). Monochrome by design: hues collapse to a grey ramp,
# red stays red because it marks errors.
SCHEMES = {
    "CB-Monitor": {
        "description": "CB Monitor",
        "Background": ("#eef0ec", "#ffffff", "#e2e5e0"),
        "Foreground": ("#121314", "#000000", "#4a4d50"),
        "Color0": ("#121314", "#646769", "#4a4d50"),   # black / bright black (comments, dim text)
        "Color1": ("#c4283a", "#a01c2c", "#c4283a"),   # red: errors only
        "Color2": ("#2b2e30", "#121314", "#646769"),   # green  -> near-ink
        "Color3": ("#5b5f63", "#3a3e42", "#7a7e81"),   # yellow -> mid grey
        "Color4": ("#9a9d9f", "#8d9093", "#b6b9b7"),   # blue   -> light grey (user choice; below 4.5:1 on white)
        "Color5": ("#4a4d50", "#2b2e30", "#6b6f72"),   # magenta
        "Color6": ("#646769", "#4a4d50", "#7a7e81"),   # cyan
        "Color7": ("#c7cac5", "#ffffff", "#d2d5d0"),   # white: used as a background by TUIs
    },
    "CB-Monitor-Night": {
        "description": "CB Monitor Night",
        "Background": ("#0f1011", "#000000", "#16181b"),
        "Foreground": ("#e6e8e4", "#ffffff", "#9a9d9f"),
        "Color0": ("#2a2d31", "#8d9093", "#5b5f63"),
        "Color1": ("#ff5a6a", "#ff7a87", "#c4283a"),
        "Color2": ("#d2d5d0", "#ffffff", "#9a9d9f"),
        "Color3": ("#a5a8aa", "#c7cac5", "#7a7e81"),
        "Color4": ("#c7cac5", "#eef0ec", "#8d9093"),
        "Color5": ("#b6b9b7", "#d2d5d0", "#8d9093"),
        "Color6": ("#9a9d9f", "#b6b9b7", "#7a7e81"),
        "Color7": ("#e6e8e4", "#ffffff", "#a5a8aa"),
    },
}

# Slots that carry readable text on the background, and the contrast each must reach.
TEXT_SLOTS = ["Foreground", "Color1", "Color2", "Color3", "Color4", "Color5", "Color6"]
MIN_CONTRAST = 4.5


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lum(h):
    def ch(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def section(name, color):
    r, g, b = rgb(color)
    return f"[{name}]\nColor={r},{g},{b}\n"


def build(name, s):
    parts = []
    for slot in ["Background", "Foreground"] + [f"Color{i}" for i in range(8)]:
        normal, intense, faint = s[slot]
        parts.append(section(slot, normal))
        parts.append(section(slot + "Faint", faint))
        parts.append(section(slot + "Intense", intense))
    parts.append(
        "[General]\n"
        "Anchor=0.5,0.5\n"
        "Blur=false\n"
        "ColorRandomization=false\n"
        f"Description={s['description']}\n"
        "FillStyle=Tile\n"
        "Opacity=1\n"
        "Wallpaper=\n"
        "WallpaperFlipType=NoFlip\n"
        "WallpaperOpacity=1\n"
    )
    return "\n".join(parts)


def main():
    os.makedirs(OUT, exist_ok=True)
    failures = 0
    for name, s in SCHEMES.items():
        bg = s["Background"][0]
        print(f"{name} (on {bg})")
        for slot in TEXT_SLOTS:
            for kind, color in zip(("normal", "intense"), s[slot][:2]):
                c = contrast(color, bg)
                flag = "" if c >= MIN_CONTRAST else "  <-- below 4.5"
                failures += c < MIN_CONTRAST
                print(f"  {slot:<10} {kind:<7} {color}  {c:5.2f}:1{flag}")
        c0 = contrast(s["Color0"][1], bg)
        print(f"  Color0     intense {s['Color0'][1]}  {c0:5.2f}:1  (comments / dim text)")
        with open(os.path.join(OUT, name + ".colorscheme"), "w") as f:
            f.write(build(name, s))
    print("contrast failures:", failures)


if __name__ == "__main__":
    main()
