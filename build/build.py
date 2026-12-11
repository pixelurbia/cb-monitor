#!/usr/bin/env python3
"""Generate the CB Monitor KDE theme files from one set of colour tokens.

Run from anywhere:  python3 build/build.py
Output goes to cb-monitor/theme/, laid out exactly like ~/.local/share
(so install.sh can copy it straight across).

Generates:
  color-schemes/CBMonitor.colors, CBMonitorNight.colors
  plasma/desktoptheme/cb-monitor/        (SVGs follow the active colour scheme)
  aurorae/themes/CBMonitor/, CBMonitorNight/
"""
import os
import shutil

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "theme")
VERSION = "0.2.0"

# ---------------------------------------------------------------- tokens
DAY = dict(
    screen="#eef0ec", screen_alt="#e2e5e0", view="#f4f5f2", view_alt="#e8eae5",
    button="#e2e5e0", button_alt="#d9dcd7",
    ink="#121314", ink2="#4a4d50", rule="#9a9d9f",
    housing="#16181b", on_housing="#eef0ec", alert="#c4283a",
    # Selection is a mid-tone, readable with BOTH the normal and the "selected" text colour:
    # some views (Dolphin's Places sidebar) draw selected rows with normal text.
    sel_bg="#c2c5c7", sel_fg="#121314", sel_alt="#b6b9bc", sel_dim="#4a4d50",
)
NIGHT = dict(
    screen="#16181b", screen_alt="#1d2023", view="#0f1011", view_alt="#16181b",
    button="#22252a", button_alt="#2a2d31",
    ink="#e6e8e4", ink2="#9a9d9f", rule="#5b5f63",
    housing="#0b0c0d", on_housing="#e6e8e4", alert="#ff5a6a",
    sel_bg="#45494d", sel_fg="#e6e8e4", sel_alt="#3a3e42", sel_dim="#c7cac5",
)


def rgb(h):
    h = h.lstrip("#")
    return ",".join(str(int(h[i:i + 2], 16)) for i in (0, 2, 4))


def write(path, text):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w") as f:
        f.write(text)


# ---------------------------------------------------------------- KDE colour scheme
def color_group(name, bg, alt, fg, inactive, t, active=None, link=None, visited=None,
                negative=None, neutral=None, positive=None):
    return (
        f"[{name}]\n"
        f"BackgroundAlternate={rgb(alt)}\n"
        f"BackgroundNormal={rgb(bg)}\n"
        f"DecorationFocus={rgb(t['ink'])}\n"
        f"DecorationHover={rgb(t['ink2'])}\n"
        f"ForegroundActive={rgb(active or fg)}\n"
        f"ForegroundInactive={rgb(inactive)}\n"
        f"ForegroundLink={rgb(link or fg)}\n"
        f"ForegroundNegative={rgb(negative or t['alert'])}\n"
        f"ForegroundNeutral={rgb(neutral or t['ink2'])}\n"
        f"ForegroundNormal={rgb(fg)}\n"
        f"ForegroundPositive={rgb(positive or fg)}\n"
        f"ForegroundVisited={rgb(visited or t['ink2'])}\n\n"
    )


def colors_file(scheme_id, name, t):
    s = (
        "[ColorEffects:Disabled]\n"
        f"Color={rgb(t['screen'])}\nColorAmount=0\nColorEffect=0\n"
        "ContrastAmount=0.55\nContrastEffect=1\nIntensityAmount=0.1\nIntensityEffect=2\n\n"
        "[ColorEffects:Inactive]\n"
        "ChangeSelectionColor=false\n"
        f"Color={rgb(t['screen'])}\nColorAmount=0\nColorEffect=0\n"
        "ContrastAmount=0\nContrastEffect=0\nEnable=false\nIntensityAmount=0\nIntensityEffect=0\n\n"
    )
    s += color_group("Colors:Button", t["button"], t["button_alt"], t["ink"], t["ink2"], t)
    s += color_group("Colors:Complementary", t["housing"], t["housing"], t["on_housing"], t["rule"], t)
    s += color_group("Colors:Header", t["screen_alt"], t["screen_alt"], t["ink"], t["ink2"], t)
    s += color_group("Colors:Header][Inactive", t["screen"], t["screen"], t["ink"], t["ink2"], t)
    s += color_group("Colors:Selection", t["sel_bg"], t["sel_alt"], t["sel_fg"], t["sel_dim"], t,
                     link=t["sel_fg"], visited=t["sel_dim"], neutral=t["sel_dim"], positive=t["sel_fg"])
    s += color_group("Colors:Tooltip", t["screen"], t["screen_alt"], t["ink"], t["ink2"], t)
    s += color_group("Colors:View", t["view"], t["view_alt"], t["ink"], t["ink2"], t)
    s += color_group("Colors:Window", t["screen"], t["screen_alt"], t["ink"], t["ink2"], t)
    s += f"[General]\nColorScheme={scheme_id}\nName={name}\nshadeSortColumn=false\n\n"
    s += "[KDE]\ncontrast=4\n\n"
    s += (
        "[WM]\n"
        f"activeBackground={rgb(t['ink'])}\nactiveBlend={rgb(t['ink'])}\nactiveForeground={rgb(t['screen'])}\n"
        f"inactiveBackground={rgb(t['screen'])}\ninactiveBlend={rgb(t['screen'])}\ninactiveForeground={rgb(t['ink2'])}\n"
    )
    return s


# ---------------------------------------------------------------- SVG helpers (Plasma style)
STYLE = (
    '<defs><style id="current-color-scheme" type="text/css">'
    ".ColorScheme-Text{color:#121314;}"
    ".ColorScheme-Background{color:#eef0ec;}"
    ".ColorScheme-NegativeText{color:#c4283a;}"
    "</style></defs>"
)
INK = 'class="ColorScheme-Text" fill="currentColor"'
SCREEN = 'class="ColorScheme-Background" fill="currentColor"'
CLEAR = 'fill="#000000" fill-opacity="0"'


def frame(prefix, ox, oy, c, fill, borders, line=INK, extra_opacity=None):
    """A 9-slice Plasma frame. c = corner size; borders = dict side->width.

    fill: attribute string for the background (SCREEN/CLEAR/...).
    Each element is a <g id=...> whose bounding box is a c x c cell.
    """
    p = (prefix + "-") if prefix else ""
    op = f' fill-opacity="{extra_opacity}"' if extra_opacity else ""
    out = []
    cells = {
        "topleft": (0, 0), "top": (1, 0), "topright": (2, 0),
        "left": (0, 1), "center": (1, 1), "right": (2, 1),
        "bottomleft": (0, 2), "bottom": (1, 2), "bottomright": (2, 2),
    }
    for name, (cx, cy) in cells.items():
        x, y = ox + cx * c, oy + cy * c
        parts = [f'<rect x="{x}" y="{y}" width="{c}" height="{c}" {fill}/>']
        if name != "center":
            t, r, b, l = (borders.get(k, 0) for k in ("top", "right", "bottom", "left"))
            if "top" in name and t:
                parts.append(f'<rect x="{x}" y="{y}" width="{c}" height="{t}" {line}{op}/>')
            if "bottom" in name and b:
                parts.append(f'<rect x="{x}" y="{y + c - b}" width="{c}" height="{b}" {line}{op}/>')
            if name.endswith("left") and l:
                parts.append(f'<rect x="{x}" y="{y}" width="{l}" height="{c}" {line}{op}/>')
            if name.endswith("right") and r:
                parts.append(f'<rect x="{x + c - r}" y="{y}" width="{r}" height="{c}" {line}{op}/>')
        out.append(f'<g id="{p}{name}">' + "".join(parts) + "</g>")
    return "".join(out)


def rounded_frame(prefix, ox, oy, c, r, inset, fill, stroke, w=1.0, hints=None):
    """A 9-slice frame drawn as one rounded rectangle split into cells.

    c = cell size, r = corner radius, inset = transparent gap around the shape
    (gives tiles a gap between neighbours). fill / stroke are attribute strings
    (stroke may be None). Corners are built once and mirrored with transforms,
    so no clip paths are needed (Qt SVG doesn't support them).
    hints: optional content margins written as <prefix>-hint-*-margin elements.
    """
    p = (prefix + "-") if prefix else ""
    h = w / 2.0
    i = inset
    cells = {"topleft": (0, 0), "top": (1, 0), "topright": (2, 0), "left": (0, 1),
             "center": (1, 1), "right": (2, 1), "bottomleft": (0, 2), "bottom": (1, 2),
             "bottomright": (2, 2)}
    corner_fill = f"M{i},{c} L{i},{i + r} A{r},{r} 0 0 1 {i + r},{i} L{c},{i} L{c},{c} Z"
    rs = r - h
    corner_line = f"M{i + h},{c} L{i + h},{i + r} A{rs},{rs} 0 0 1 {i + r},{i + h} L{c},{i + h}"
    out = []
    for name, (cx, cy) in cells.items():
        x, y = ox + cx * c, oy + cy * c
        parts = [f'<rect x="{x}" y="{y}" width="{c}" height="{c}" {CLEAR}/>']
        if name == "center":
            parts.append(f'<rect x="{x}" y="{y}" width="{c}" height="{c}" {fill}/>')
        elif name in ("topleft", "topright", "bottomleft", "bottomright"):
            sx = -1 if name.endswith("right") else 1
            sy = -1 if name.startswith("bottom") else 1
            tx = x + (c if sx < 0 else 0)
            ty = y + (c if sy < 0 else 0)
            g = f'<g transform="matrix({sx} 0 0 {sy} {tx} {ty})"><path d="{corner_fill}" {fill}/>'
            if stroke:
                g += f'<path d="{corner_line}" fill="none" stroke-width="{w}" {stroke}/>'
            parts.append(g + "</g>")
        else:
            # Straight edge: fill from the inset inwards, rule along the inset.
            if name == "top":
                parts.append(f'<rect x="{x}" y="{y + i}" width="{c}" height="{c - i}" {fill}/>')
                ln = (x, y + i, c, w)
            elif name == "bottom":
                parts.append(f'<rect x="{x}" y="{y}" width="{c}" height="{c - i}" {fill}/>')
                ln = (x, y + c - i - w, c, w)
            elif name == "left":
                parts.append(f'<rect x="{x + i}" y="{y}" width="{c - i}" height="{c}" {fill}/>')
                ln = (x + i, y, w, c)
            else:
                parts.append(f'<rect x="{x}" y="{y}" width="{c - i}" height="{c}" {fill}/>')
                ln = (x + c - i - w, y, w, c)
            if stroke:
                fs = stroke.replace("stroke=", "fill=").replace("stroke-opacity", "fill-opacity")
                parts.append(f'<rect x="{ln[0]}" y="{ln[1]}" width="{ln[2]}" height="{ln[3]}" {fs}/>')
        out.append(f'<g id="{p}{name}">' + "".join(parts) + "</g>")
    if hints:
        hx = ox + 3 * c + 2
        for k, (side, m) in enumerate(hints.items()):
            wd, ht = (m, 1) if side in ("left", "right") else (1, m)
            out.append(f'<rect id="{p}hint-{side}-margin" x="{hx + k * 12}" y="{oy}" '
                       f'width="{wd}" height="{ht}" {CLEAR}/>')
    return "".join(out)


def svg(width, height, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">{STYLE}{body}</svg>\n'
    )


def plasma_style():
    base = "plasma/desktoptheme/cb-monitor/"
    write(base + "metadata.json", """{
    "KPlugin": {
        "Authors": [{"Name": "CB Monitor theme"}],
        "Category": "",
        "Description": "Monochrome Plasma Style: square frames and 1px ink rules. Follows the active colour scheme.",
        "EnabledByDefault": true,
        "Id": "cb-monitor",
        "License": "MIT",
        "Name": "CB Monitor",
        "Version": "%s",
        "Website": ""
    },
    "X-Plasma-API": "5.0"
}
""" % VERSION)
    write(base + "plasmarc", "[BlurBehindEffect]\nenabled=true\n\n[ContrastEffect]\nenabled=false\n")

    all1 = dict(top=1, right=1, bottom=1, left=1)
    # Popups (tray, launcher, calendar, notifications) and desktop widgets: square, 1px ink frame.
    for f in ("dialogs/background.svg", "widgets/background.svg"):
        write(base + f, svg(18, 18, frame("", 0, 0, 6, SCREEN, all1)))
    write(base + "widgets/tooltip.svg", svg(12, 12, frame("", 0, 0, 4, SCREEN, all1)))

    # Panel: a rounded, floating dock. Screen-white, no outline, 14px corners.
    # (Directional north/south/... variants were dropped so every edge uses this one.)
    rule = 'class="ColorScheme-Text" stroke="currentColor" stroke-opacity="0.28"'
    m6 = dict(top=6, bottom=6, left=8, right=8)
    write(base + "widgets/panel-background.svg",
          svg(120, 60, rounded_frame("", 0, 0, 16, 14, 0, SCREEN, None, hints=m6)))

    # Taskbar tiles: rounded squares with a 3px gap between neighbours.
    #   no prefix = pinned app, not running   normal = running   focus = active window
    def ink(o):
        return f'class="ColorScheme-Text" stroke="currentColor" stroke-opacity="{o}"'

    def tint(o):
        return f'class="ColorScheme-Text" fill="currentColor" fill-opacity="{o}"'

    alert = 'class="ColorScheme-NegativeText" stroke="currentColor" stroke-opacity="1"'
    # No outlines: state is shown by how dark the tile's grey fill is.
    alert = 'class="ColorScheme-NegativeText" fill="currentColor" fill-opacity="0.22"'
    tiles = [
        ("", tint(0.05)),           # pinned, not running
        ("normal", tint(0.09)),     # running
        ("hover", tint(0.14)),
        ("focus", tint(0.19)),      # active window
        ("minimized", tint(0.05)),
        ("attention", alert),
    ]
    body = "".join(rounded_frame(pfx, k * 40, 0, 12, 8, 3, f, None)
                   for k, (pfx, f) in enumerate(tiles))
    write(base + "widgets/tasks.svg", svg(len(tiles) * 40, 40, body))

    # List highlights (launcher, tray lists, notifications).
    body = frame("normal", 0, 0, 3, CLEAR, {})
    body += frame("hover", 10, 0, 3, CLEAR, all1)
    body += frame("selected", 20, 0, 3, CLEAR, dict(top=2, right=2, bottom=2, left=2))
    body += frame("selected+hover", 30, 0, 3, CLEAR, dict(top=2, right=2, bottom=2, left=2))
    write(base + "widgets/viewitem.svg", svg(40, 10, body))


# ---------------------------------------------------------------- Aurorae window decoration
def aurorae(theme_id, name, t):
    base = f"aurorae/themes/{theme_id}/"
    ink, screen, ink2 = t["ink"], t["screen"], t["ink2"]
    write(base + "metadata.desktop", (
        "[Desktop Entry]\n"
        f"Name={name}\n"
        "Comment=Square title strip that inverts when the window is active\n"
        f"X-KDE-PluginInfo-Name={theme_id}\n"
        "X-KDE-PluginInfo-Author=CB Monitor theme\n"
        f"X-KDE-PluginInfo-Version={VERSION}\n"
        "X-KDE-PluginInfo-License=MIT\n"
    ))
    write(base + f"{theme_id}rc", (
        "[General]\n"
        f"ActiveTextColor={rgb(screen)},255\n"
        f"InactiveTextColor={rgb(ink2)},255\n"
        "TitleAlignment=Left\nTitleVerticalAlignment=Center\nAnimation=0\n"
        "UseTextShadow=false\nShadow=false\n"
        "LeftButtons=M\nRightButtons=IAX\n\n"
        "[Layout]\n"
        "BorderLeft=1\nBorderRight=1\nBorderBottom=1\n"
        "TitleEdgeTop=1\nTitleEdgeBottom=1\nTitleEdgeLeft=0\nTitleEdgeRight=0\n"
        "TitleEdgeTopMaximized=0\nTitleEdgeBottomMaximized=0\nTitleEdgeLeftMaximized=0\nTitleEdgeRightMaximized=0\n"
        "TitleBorderLeft=10\nTitleBorderRight=10\nTitleHeight=30\n"
        "ButtonWidth=30\nButtonHeight=30\nButtonSpacing=0\nButtonMarginTop=0\nExplicitButtonSpacer=0\n"
        "PaddingTop=0\nPaddingBottom=0\nPaddingLeft=0\nPaddingRight=0\n"
    ))

    def deco(prefix, ox, top_fill, top_line, title_line):
        # top row = 1 (edge) + 30 (title) + 1 (edge) = 32 px; sides and bottom 1 px.
        def r(x, y, w, h, c):
            return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
        g = []
        T = 32
        # top-left / top / top-right
        for nm, x in (("topleft", ox), ("top", ox + 1), ("topright", ox + 2)):
            parts = r(x, 0, 1, T, top_fill) + r(x, 0, 1, 1, top_line) + r(x, T - 1, 1, 1, title_line)
            if nm != "top":
                parts += r(x, 0, 1, T, ink)
            g.append(f'<g id="{prefix}-{nm}">{parts}</g>')
        g.append(f'<g id="{prefix}-left">{r(ox, T, 1, 1, ink)}</g>')
        g.append(f'<g id="{prefix}-center">{r(ox + 1, T, 1, 1, screen)}</g>')
        g.append(f'<g id="{prefix}-right">{r(ox + 2, T, 1, 1, ink)}</g>')
        for nm, x in (("bottomleft", ox), ("bottom", ox + 1), ("bottomright", ox + 2)):
            g.append(f'<g id="{prefix}-{nm}">{r(x, T + 1, 1, 1, ink)}</g>')
        return "".join(g)

    body = deco("decoration", 0, ink, ink, ink)                     # active: solid ink strip
    body += deco("decoration-inactive", 4, screen, ink, ink)        # inactive: screen strip, ink rules
    body += f'<g id="decoration-maximized-center"><rect x="8" y="0" width="4" height="30" fill="{ink}"/></g>'
    body += f'<g id="decoration-maximized-inactive-center"><rect x="13" y="0" width="4" height="30" fill="{screen}"/></g>'
    write(base + "decoration.svg",
          f'<svg xmlns="http://www.w3.org/2000/svg" width="20" height="34" viewBox="0 0 20 34">{body}</svg>\n')

    glyphs = {
        "close": '<path d="M{a} {a} L{b} {b} M{b} {a} L{a} {b}" stroke="{c}" stroke-width="1.5" fill="none"/>',
        "minimize": '<path d="M{a} {b} H{b}" stroke="{c}" stroke-width="1.5" fill="none"/>',
        "maximize": '<rect x="{a}" y="{a}" width="{w}" height="{w}" stroke="{c}" stroke-width="1.5" fill="none"/>',
        "restore": '<rect x="{a2}" y="{a}" width="{w2}" height="{w2}" stroke="{c}" stroke-width="1.5" fill="none"/>'
                   '<path d="M{a} {a3} V{b} H{b3}" stroke="{c}" stroke-width="1.5" fill="none"/>',
    }
    # (state id, background, glyph colour, separator colour)
    states = [
        ("active", ink, screen, screen),
        ("hover", screen, ink, ink),
        ("pressed", ink2, screen, screen),
        ("deactivated", ink, ink2, ink2),
        ("inactive", screen, ink2, ink),
        ("hover-inactive", ink, screen, ink),
        ("pressed-inactive", ink2, screen, ink),
        ("deactivated-inactive", screen, t["rule"], ink),
    ]
    for button, glyph in glyphs.items():
        parts = []
        for i, (sid, bg, gc, sep) in enumerate(states):
            ox = i * 32
            a, b = ox + 10, ox + 20
            g = glyph.format(a=a, b=b, w=10, c=gc, a2=ox + 12, w2=8, a3=13, b3=ox + 17)
            # glyph y coordinates must not be shifted by ox: rebuild with vertical values fixed
            g = g.replace(f'y="{a}"', 'y="10"').replace(f'y="{ox + 12}"', 'y="12"')
            g = (g.replace(f"M{a} {a} L{b} {b} M{b} {a} L{a} {b}", f"M{a} 10 L{b} 20 M{b} 10 L{a} 20")
                  .replace(f"M{a} {b} H{b}", f"M{a} 20 H{b}")
                  .replace(f"M{a} 13 V{b} H{ox + 17}", f"M{a} 13 V20 H{ox + 17}"))
            parts.append(
                f'<g id="{sid}-center">'
                f'<rect x="{ox}" y="0" width="30" height="30" fill="{bg}"/>'
                f'<rect x="{ox}" y="0" width="1" height="30" fill="{sep}" fill-opacity="0.5"/>'
                f"{g}</g>"
            )
        write(base + f"{button}.svg",
              f'<svg xmlns="http://www.w3.org/2000/svg" width="{len(states) * 32}" height="30" '
              f'viewBox="0 0 {len(states) * 32} 30">' + "".join(parts) + "</svg>\n")


def look_and_feel(pkg_id, name, scheme, aurorae_id, t):
    """Global Theme: applies colours, Plasma Style, window decoration and splash in one step.
    Leaves icons, cursor and widget style alone."""
    base = f"plasma/look-and-feel/{pkg_id}/"
    write(base + "metadata.json", """{
    "KPackageStructure": "Plasma/LookAndFeel",
    "KPlugin": {
        "Authors": [{"Name": "CB Monitor theme"}],
        "Category": "",
        "Description": "Monochrome monitor look modelled on black-and-white anime cockpit screens.",
        "Id": "%s",
        "License": "MIT",
        "Name": "%s",
        "Version": "%s",
        "Website": ""
    },
    "X-Plasma-APIVersion": "2"
}
""" % (pkg_id, name, VERSION))
    write(base + "contents/defaults", (
        "[kdeglobals][General]\n"
        f"ColorScheme={scheme}\n\n"
        "[plasmarc][Theme]\n"
        "name=cb-monitor\n\n"
        "[kwinrc][org.kde.kdecoration2]\n"
        "library=org.kde.kwin.aurorae\n"
        f"theme=__aurorae__svg__{aurorae_id}\n\n"
        "[KSplash]\n"
        "Engine=KSplashQML\n"
        f"Theme={pkg_id}\n"
    ))
    with open(os.path.join(ROOT, "build", "splash", "Splash.qml")) as f:
        qml = f.read()
    for key, val in (("@SCREEN@", t["screen"]), ("@INK@", t["ink"]), ("@INK2@", t["ink2"]),
                     ("@RULE@", t["rule"]), ("@BEZEL@", "#5b5f63")):
        qml = qml.replace(key, val)
    write(base + "contents/splash/Splash.qml", qml)


# ---------------------------------------------------------------- Dock launcher tile
def launcher_icon(t):
    """The dark app-grid tile used as the Application Launcher's icon."""
    ink, scr = t["ink"], t["screen"]
    cells = "".join(f'<rect x="{x}" y="{y}" width="8" height="8" rx="2" fill="none" '
                    f'stroke="{scr}" stroke-width="2"/>'
                    for x in (14.5, 25.5) for y in (14.5, 25.5))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48">'
            f'<rect x="3" y="3" width="42" height="42" rx="8" fill="{ink}"/>{cells}</svg>\n')


def main():
    for sub in ("color-schemes", "plasma/desktoptheme/cb-monitor", "aurorae/themes/CBMonitor",
                "aurorae/themes/CBMonitorNight", "plasma/look-and-feel", "cb-monitor"):
        shutil.rmtree(os.path.join(OUT, sub), ignore_errors=True)
    look_and_feel("org.cbmonitor.day.desktop", "CB Monitor", "CBMonitor", "CBMonitor", DAY)
    look_and_feel("org.cbmonitor.night.desktop", "CB Monitor Night", "CBMonitorNight", "CBMonitorNight", NIGHT)
    write("color-schemes/CBMonitor.colors", colors_file("CBMonitor", "CB Monitor", DAY))
    write("color-schemes/CBMonitorNight.colors", colors_file("CBMonitorNight", "CB Monitor Night", NIGHT))
    plasma_style()
    aurorae("CBMonitor", "CB Monitor", DAY)
    aurorae("CBMonitorNight", "CB Monitor Night", NIGHT)
    write("cb-monitor/launcher-day.svg", launcher_icon(DAY))
    write("cb-monitor/launcher-night.svg", launcher_icon(NIGHT))
    print("built into", OUT)


if __name__ == "__main__":
    main()
