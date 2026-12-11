#!/usr/bin/env python3
"""Add or remove CB Monitor's window-opacity rules in ~/.config/kwinrulesrc.

    kwin-glass.py on [active% [inactive%]]   default 100 / 88
    kwin-glass.py off

Two rules, kept apart from your own rules (which are never touched):
  cb-monitor-opaque  first in the order: games, Steam and video players stay 100% opaque
  cb-monitor-glass   last in the order: every other normal window / dialog is see-through
KWin uses the first rule that sets a property, so your own opacity rules still win.
After writing, tell KWin to reload:  dbus-send ... org.kde.KWin /KWin reconfigure
"""
import os
import sys

PATH = os.path.expanduser("~/.config/kwinrulesrc")
OPAQUE, GLASS = "cb-monitor-opaque", "cb-monitor-glass"
# window classes that must never be see-through (regex on the window class)
OPAQUE_CLASSES = ("^(steam_app_[0-9]+|steam_proton|steam|gamescope|steamwebhelper|lutris|heroic|"
                  "net.lutris.Lutris|retroarch|mpv|vlc|haruna|org.kde.haruna|celluloid|"
                  "com.obsproject.Studio|obs)$")


def read():
    """-> (list of [name, lines]) keeping every group exactly as written."""
    groups, cur = [], None
    if os.path.exists(PATH):
        for line in open(PATH).read().splitlines():
            if line.startswith("[") and line.rstrip().endswith("]"):
                cur = [line.strip()[1:-1], []]
                groups.append(cur)
            elif cur is not None:
                cur[1].append(line)
    return groups


def write(groups):
    out = []
    for name, lines in groups:
        while lines and not lines[-1].strip():
            lines.pop()
        out.append(f"[{name}]")
        out.extend(lines)
        out.append("")
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    tmp = PATH + ".cb-tmp"
    with open(tmp, "w") as f:
        f.write("\n".join(out))
    os.replace(tmp, PATH)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("on", "off"):
        sys.exit(__doc__)
    active = int(sys.argv[2]) if len(sys.argv) > 2 else 100
    inactive = int(sys.argv[3]) if len(sys.argv) > 3 else 88

    groups = [g for g in read() if g[0] not in (OPAQUE, GLASS)]
    general = next((g for g in groups if g[0] == "General"), None)
    if general is None:
        general = ["General", []]
        groups.append(general)
    order = []
    for line in general[1]:
        if line.startswith("Order="):
            order = [x for x in line[6:].split(",") if x and x not in (OPAQUE, GLASS)]
    general[1] = [l for l in general[1] if not l.startswith(("Order=", "count=", "rules="))]

    if mode == "on":
        groups.insert(0, [OPAQUE, [
            "Description=CB Monitor: keep games and video players opaque",
            "opacityactive=100", "opacityactiverule=2",
            "opacityinactive=100", "opacityinactiverule=2",
            f"wmclass={OPAQUE_CLASSES}", "wmclasscomplete=false", "wmclassmatch=3",
        ]])
        groups.insert(1, [GLASS, [
            "Description=CB Monitor: slightly see-through windows",
            f"opacityactive={active}", "opacityactiverule=2",
            f"opacityinactive={inactive}", "opacityinactiverule=2",
            "types=289",            # normal windows, dialogs, utility windows
        ]])
        order = [OPAQUE] + order + [GLASS]
    general[1].insert(0, "Order=" + ",".join(order))
    write(groups)
    print(f"glass {mode}" + (f" ({active}% focused, {inactive}% unfocused)" if mode == "on" else ""))


if __name__ == "__main__":
    main()
