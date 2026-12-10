#!/usr/bin/env python3
"""Generate the CB Monitor wallpaper as a Plasma wallpaper package.

    python3 build/wallpaper.py

Output: theme/wallpapers/CBMonitor/ (copied to ~/.local/share/wallpapers by install.sh)
  contents/images/<W>x<H>.png        day   (light colour scheme)
  contents/images_dark/<W>x<H>.png   night (Plasma picks it for dark colour schemes)

Scene: a planet limb along the bottom, an orbital ring with three elevator towers,
a stream of GN particles crossing the sky to a tracked contact, and monitor HUD text.
Everything is drawn as SVG and rendered with rsvg-convert, using B612 Mono from fonts/.
"""
import json
import math
import os
import random
import shutil
import subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "theme", "wallpapers", "CBMonitor")
FONT_DIR = os.path.join(ROOT, "fonts", "B612Mono")
SIZES = [(5120, 1440), (3840, 2160), (2560, 1440), (1920, 1080)]

DAY = dict(bg="#eef0ec", bg2="#e2e5e0", planet="#e6e9e4", ink="#121314", alert="#c4283a", glow=0.0)
NIGHT = dict(bg="#16181b", bg2="#0f1011", planet="#1b1e21", ink="#e6e8e4", alert="#ff5a6a", glow=1.0)
FONT = "B612 Mono"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


def scene(W, H, t):
    s = H / 1440                      # text / stroke scale
    ink, a = t["ink"], t["alert"]
    rnd = random.Random(0x00)
    o = []
    add = o.append

    def text(x, y, txt, size, op=1.0, anchor="start", spacing=0.0, weight="normal", fill=None):
        add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size * s:.1f}" '
            f'font-weight="{weight}" letter-spacing="{spacing * s:.1f}" text-anchor="{anchor}" '
            f'fill="{fill or ink}" fill-opacity="{op}">{esc(txt)}</text>')

    # ---------------------------------------------------------------- background
    add(f'<defs>'
        f'<radialGradient id="vig" cx="50%" cy="38%" r="75%">'
        f'<stop offset="0" stop-color="{t["bg"]}"/><stop offset="1" stop-color="{t["bg2"]}"/></radialGradient>'
        f'<linearGradient id="atmo" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{ink}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{ink}" stop-opacity="{0.07 + 0.03 * t["glow"]}"/></linearGradient>'
        f'</defs>')
    add(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')

    # dot grid + major crosses
    g = 48 * s
    dots = []
    y = g / 2
    while y < H:
        x = g / 2
        while x < W:
            dots.append(f"M{x:.1f} {y:.1f}h.01")
            x += g
        y += g
    add(f'<path d="{"".join(dots)}" stroke="{ink}" stroke-opacity="0.13" stroke-width="{2.2 * s:.2f}" stroke-linecap="round"/>')
    G = g * 8
    cr = []
    y = g / 2
    while y < H:
        x = g / 2
        while x < W:
            cr.append(f"M{x - 7 * s:.1f} {y:.1f}h{14 * s:.1f}M{x:.1f} {y - 7 * s:.1f}v{14 * s:.1f}")
            x += G
        y += G
    add(f'<path d="{"".join(cr)}" stroke="{ink}" stroke-opacity="0.28" stroke-width="{1.2 * s:.2f}"/>')

    # ---------------------------------------------------------------- planet, with the orbital ring around it
    R = max(W, H * 2.2) * 1.15
    limb = H * 0.80                             # limb top sits 20% up from the bottom
    cx, cy = W * 0.5, limb + R
    ring_rx, ring_ry = W * 0.60, H * 0.10
    rcx, rcy = W * 0.5, limb
    # far half of the ring first, so the planet hides it where they overlap
    add(f'<path d="M{rcx - ring_rx:.1f} {rcy:.1f}A{ring_rx:.1f} {ring_ry:.1f} 0 0 1 {rcx + ring_rx:.1f} {rcy:.1f}" '
        f'fill="none" stroke="{ink}" stroke-opacity="0.22" stroke-width="{1.4 * s:.2f}" stroke-dasharray="{14 * s:.1f} {6 * s:.1f}"/>')
    for dr, op in [(70, 0.035), (40, 0.05), (18, 0.07)]:
        add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R + dr * s:.1f}" fill="{ink}" fill-opacity="{op * (0.6 + 0.4 * t["glow"]):.3f}"/>')
    add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R:.1f}" fill="{t["planet"]}"/>')
    add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R:.1f}" fill="url(#atmo)" stroke="{ink}" stroke-opacity="0.55" stroke-width="{1.6 * s:.2f}"/>')
    for k in range(1, 6):
        rr = R - k * k * 9 * s
        add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rr:.1f}" fill="none" stroke="{ink}" stroke-opacity="{0.10 - k * 0.012:.3f}" stroke-width="{s:.2f}" stroke-dasharray="{2 * s:.1f} {10 * s:.1f}"/>')
    # near half: solar panel modules over the planet face
    near = f"M{rcx - ring_rx:.1f} {rcy:.1f}A{ring_rx:.1f} {ring_ry:.1f} 0 0 0 {rcx + ring_rx:.1f} {rcy:.1f}"
    add(f'<path d="{near}" fill="none" stroke="{ink}" stroke-opacity="0.6" stroke-width="{5 * s:.2f}" stroke-dasharray="{26 * s:.1f} {5 * s:.1f}"/>')
    add(f'<path d="{near}" fill="none" stroke="{ink}" stroke-opacity="0.35" stroke-width="{s:.2f}" transform="translate(0 {9 * s:.1f})"/>')
    # three elevator towers: from the planet surface up through the ring into space
    limb_y = lambda x: cy - math.sqrt(max(R * R - (x - cx) ** 2, 0))
    for fx, label in [(0.18, "ELV-01"), (0.5, "ELV-02"), (0.82, "ELV-03")]:
        x = W * fx
        top = 64 * s + 150 * s
        y0 = limb_y(x)
        add(f'<path d="M{x:.1f} {y0:.1f}V{top:.1f}" stroke="{ink}" stroke-opacity="0.40" stroke-width="{2 * s:.2f}"/>')
        add(f'<path d="M{x + 5 * s:.1f} {y0:.1f}V{top + 60 * s:.1f}" stroke="{ink}" stroke-opacity="0.15" stroke-width="{s:.2f}"/>')
        for k in range(6):                      # station pods along the tower
            yy = top + (y0 - top) * (k + 1) / 7
            add(f'<rect x="{x - 4 * s:.1f}" y="{yy - 2 * s:.1f}" width="{8 * s:.1f}" height="{4 * s:.1f}" fill="{ink}" fill-opacity="0.45"/>')
        add(f'<rect x="{x - 9 * s:.1f}" y="{top - 9 * s:.1f}" width="{18 * s:.1f}" height="{18 * s:.1f}" fill="none" stroke="{ink}" stroke-opacity="0.6" stroke-width="{1.4 * s:.2f}"/>')
        text(x + 18 * s, top + 5 * s, label, 15, 0.55, spacing=2)

    # ---------------------------------------------------------------- GN particle stream
    # cubic bezier from lower-left sky to the contact on the upper right
    P0 = (W * -0.02, H * 0.66)
    P1 = (W * 0.25, H * 0.20)
    P2 = (W * 0.50, H * 0.62)
    P3 = (W * 0.66, H * 0.30)

    def bez(u):
        m = 1 - u
        return tuple(m ** 3 * P0[i] + 3 * m * m * u * P1[i] + 3 * m * u * u * P2[i] + u ** 3 * P3[i] for i in (0, 1))

    pts = [bez(i / 200) for i in range(201)]
    add(f'<path d="M{" L".join(f"{x:.1f} {y:.1f}" for x, y in pts)}" fill="none" stroke="{ink}" stroke-opacity="0.22" stroke-width="{1.2 * s:.2f}" stroke-dasharray="{3 * s:.1f} {9 * s:.1f}"/>')
    parts = []
    for _ in range(2600):
        u = rnd.random() ** 0.6                 # denser toward the head
        x, y = bez(u)
        spread = (1 - u) * 70 * s + 4 * s
        x += rnd.gauss(0, spread)
        y += rnd.gauss(0, spread * 0.8)
        r = (0.6 + rnd.random() * 1.8) * s * (0.6 + u)
        op = min(0.85, 0.08 + u * 0.55 * rnd.random() + 0.1)
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill-opacity="{op:.2f}"/>')
    add(f'<g fill="{ink}">{"".join(parts)}</g>')

    # contact + targeting reticle at the head of the stream
    hx, hy = P3
    add(f'<path d="M{hx:.1f} {hy - 10 * s:.1f}L{hx + 10 * s:.1f} {hy:.1f}L{hx:.1f} {hy + 10 * s:.1f}L{hx - 10 * s:.1f} {hy:.1f}Z" fill="{ink}"/>')
    b, L = 46 * s, 16 * s
    br = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            br.append(f"M{hx + sx * b:.1f} {hy + sy * (b - L):.1f}V{hy + sy * b:.1f}H{hx + sx * (b - L):.1f}")
    add(f'<path d="{"".join(br)}" fill="none" stroke="{ink}" stroke-width="{2 * s:.2f}"/>')
    add(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{78 * s:.1f}" fill="none" stroke="{ink}" stroke-opacity="0.3" stroke-width="{s:.2f}" stroke-dasharray="{4 * s:.1f} {6 * s:.1f}"/>')
    add(f'<circle cx="{hx + b + 10 * s:.1f}" cy="{hy - b:.1f}" r="{4 * s:.1f}" fill="{a}"/>')
    lx = hx + b + 22 * s
    add(f'<path d="M{hx + b:.1f} {hy - b:.1f}L{lx - 8 * s:.1f} {hy - b - 24 * s:.1f}H{lx + 250 * s:.1f}" fill="none" stroke="{ink}" stroke-opacity="0.5" stroke-width="{s:.2f}"/>')
    text(lx, hy - b - 32 * s, "CONTACT  TRK-00", 18, 0.9, spacing=3, weight="bold")
    text(lx, hy - b - 2 * s, "GN PARTICLE SIGNATURE", 14, 0.6, spacing=2)
    text(lx, hy - b + 20 * s, "VEL 8.21 KM/S  HDG 047", 14, 0.6, spacing=2)

    # ---------------------------------------------------------------- HUD frame + text
    m = 64 * s
    c = 28 * s
    frame = (f"M{m:.1f} {m + c:.1f}V{m:.1f}H{m + c:.1f}"
             f"M{W - m - c:.1f} {m:.1f}H{W - m:.1f}V{m + c:.1f}"
             f"M{m:.1f} {H - m - c:.1f}V{H - m:.1f}H{m + c:.1f}"
             f"M{W - m - c:.1f} {H - m:.1f}H{W - m:.1f}V{H - m - c:.1f}")
    add(f'<path d="{frame}" fill="none" stroke="{ink}" stroke-opacity="0.7" stroke-width="{2 * s:.2f}"/>')
    # edge scales
    ticks = []
    n = 0
    y = m + 80 * s
    while y < H - m - 80 * s:
        w = 14 * s if n % 5 == 0 else 6 * s
        ticks.append(f"M{m:.1f} {y:.1f}h{w:.1f}M{W - m:.1f} {y:.1f}h{-w:.1f}")
        y += 18 * s
        n += 1
    add(f'<path d="{"".join(ticks)}" stroke="{ink}" stroke-opacity="0.35" stroke-width="{s:.2f}"/>')

    tx, ty = m + 40 * s, m + 46 * s
    text(tx, ty, "CELESTIAL BEING", 34, 0.92, spacing=12, weight="bold")
    add(f'<rect x="{tx:.1f}" y="{ty + 16 * s:.1f}" width="{46 * s:.1f}" height="{4 * s:.1f}" fill="{a}"/>')
    text(tx + 60 * s, ty + 22 * s, "TACTICAL MONITOR // CB-MON 0.2", 15, 0.6, spacing=3)

    rx = W - m - 40 * s
    text(rx, ty - 6 * s, "VEDA LINK", 15, 0.6, anchor="end", spacing=3)
    text(rx, ty + 22 * s, "NOMINAL", 26, 0.9, anchor="end", spacing=8, weight="bold")
    text(rx, ty + 48 * s, "ORBIT L3 · ALT 35 786 KM", 14, 0.5, anchor="end", spacing=2)

    by = H - m - 22 * s
    text(tx, by, "SOLAR RING SECTOR 7 — 3 ELEVATORS ONLINE", 14, 0.5, spacing=2)
    text(tx, by - 24 * s, "GN FIELD  98.2%", 16, 0.75, spacing=3, weight="bold")
    text(rx, by, "AD 2312", 14, 0.5, anchor="end", spacing=4)

    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            + "".join(o) + "</svg>")


def render(svg_text, png, env):
    svg = png[:-4] + ".svg"
    with open(svg, "w") as f:
        f.write(svg_text)
    subprocess.run(["rsvg-convert", "-o", png, svg], check=True, env=env)
    os.remove(svg)


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    # fontconfig that sees the bundled B612 Mono, so rendering doesn't need it installed
    fc_dir = os.path.join(ROOT, "build", ".fc")
    os.makedirs(fc_dir, exist_ok=True)
    conf = os.path.join(fc_dir, "fonts.conf")
    with open(conf, "w") as f:
        f.write(f'<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig>'
                f'<include ignore_missing="yes">/etc/fonts/fonts.conf</include>'
                f'<dir>{FONT_DIR}</dir><cachedir>{fc_dir}/cache</cachedir></fontconfig>')
    env = dict(os.environ, FONTCONFIG_FILE=conf)

    for sub, t in (("images", DAY), ("images_dark", NIGHT)):
        d = os.path.join(OUT, "contents", sub)
        os.makedirs(d)
        for W, H in SIZES:
            render(scene(W, H, t), os.path.join(d, f"{W}x{H}.png"), env)
    shutil.copy(os.path.join(OUT, "contents", "images", "1920x1080.png"),
                os.path.join(OUT, "contents", "screenshot.png"))
    with open(os.path.join(OUT, "metadata.json"), "w") as f:
        json.dump({"KPlugin": {"Id": "CBMonitor", "Name": "CB Monitor",
                               "Description": "Celestial Being tactical monitor, day and night",
                               "License": "CC-BY-SA-4.0",
                               "Authors": [{"Name": "CB Monitor"}]}}, f, indent=2)
    print("wallpaper ->", OUT)


if __name__ == "__main__":
    main()
