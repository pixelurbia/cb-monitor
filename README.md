# CB Monitor

A monochrome KDE Plasma 6 desktop modelled on the black-and-white Celestial Being screens in
*Mobile Suit Gundam 00*. Built and tested on Bazzite (Fedora Atomic, Wayland); it should work on any Plasma 6 desktop.
Everything installs into your home folder: no root, no layered packages.

Original artwork only; no Sunrise assets.

![Day wallpaper](docs/wallpaper-day.png)

**Companion project: [CB Island](https://github.com/pixelurbia/cb-island)**, a Dynamic-Island-style status
widget for the top of the screen (search, music, notifications, focus timer, calendar, quick controls,
clipboard, file shelf, system stats, AI usage and an Ask box). It's a separate repo and works on any Plasma 6
desktop; with this theme, `cb-theme island on` places it and fits it around the CB dock.

![CB Island](https://raw.githubusercontent.com/pixelurbia/cb-island/main/docs/island-calendar.png)

## What's in it

- **Theme:** day and night colour schemes, a Plasma style, window decorations, global themes with a
  boot-readout splash screen, a "scan-open" window animation, and the B612 Mono font.
- **Glass windows:** unfocused windows are slightly see-through; press **Ctrl+0** to keep one window solid.
- **Login screen backdrop (CB Lock-On):** an animated wallpaper for Plasma Login Manager: falling particles,
  a planet horizon, spinning reticle rings and lock-on brackets around the login box. See [Login screen](#login-screen).
- **Dock layout:** a floating centred dock (app-grid launcher + icon-only task manager) and a small tray
  pill at the bottom right.
- **Wallpaper:** a planet, an orbital ring and a GN-particle trail, in day and night versions at four sizes.
- **Terminal:** Konsole colour schemes and profiles, a welcome message and a fastfetch layout.
- **OpenCode theme** that follows the terminal's day/night.
- **`cb-theme`:** one command to switch between day, night and your own theme.
- **Works with [CB Island](https://github.com/pixelurbia/cb-island)** (separate install): `cb-theme island`
  puts it at the top centre and keeps it there when you switch themes or toggle the dock.

## Requirements

- KDE Plasma 6 (Wayland or X11)
- `python3` (preinstalled on Plasma distros)
- Optional: [CB Island](https://github.com/pixelurbia/cb-island) for the top-centre island widget

## Install

```bash
git clone https://github.com/pixelurbia/cb-monitor.git
cd cb-monitor

./install.sh            # install the theme files (doesn't switch anything yet)
cb-theme day            # switch to CB Monitor, white screens   (or: cb-theme night)
```

Optional, the island widget (its own repo):

```bash
git clone https://github.com/pixelurbia/cb-island.git
cd cb-island && ./install.sh && cd ..
cb-theme island on      # put the island at the top of the screen
```

`~/.local/bin` must be on your `PATH` for `cb-theme` (it is on most distros). Log out and back in once
if the splash screen or the window animation don't show straight away.

The first switch to CB Monitor saves your current setup to `~/.config/cb-monitor/default.env` and backs
up the config files it touches to `~/.config/cb-monitor/backup-<date>/`.

## `cb-theme`

```bash
cb-theme day              # CB Monitor, white screens
cb-theme night            # CB Monitor, dark screens
cb-theme default          # back to the theme you had before
cb-theme cycle            # default → day → night → default
cb-theme status
cb-theme dock on|off      # the CB dock layout, or your own panels back
cb-theme wallpaper on|off # the CB wallpaper, or your own back
cb-theme island on|off    # the CB Island at the top centre (works with or without the dock)
cb-theme island screen    # list monitors; 'screen 1' moves it to monitor 1, 'screen auto' = primary (default)
cb-theme icons hide|show  # hide desktop icons while CB is active (your ~/Desktop is untouched)
cb-theme glass on|off     # unfocused windows slightly see-through (default 100% / 88%)
cb-theme glass on 100 95  # custom focused % / unfocused %
```

There's also a **CB Monitor Theme** launcher entry: click it to cycle, or right-click for day / night /
default. Pin it to the panel for a one-click switch.

**Keep one window solid:** with glass on, press **Ctrl+0** in a window to keep it fully opaque
when it loses focus; press it again to undo. It lasts until the window closes. Change the key in
System Settings → Shortcuts → KWin → "CB Solid Window". Games, Steam and video players are always solid.
Ctrl+0 is a desktop-wide shortcut, so apps that use it to reset zoom (browsers, Dolphin, Konsole) no longer
get it; pick another key there if you need that.

## Login screen

![CB Lock-On](docs/login-lockon.png)

Plasma 6.6+ uses **Plasma Login Manager** (not SDDM). It draws its own login box, so a theme can only change the
**wallpaper** and the **colours/font** synced from your desktop. CB Lock-On is that wallpaper:

```bash
./login/install-login.sh        # asks for sudo to copy into the login screen's home (/var/lib/plasmalogin)
```

The script also selects it, with a drop-in at `/etc/plasmalogin.conf.d/cb-lockon.conf`. Optionally, in System Settings →
**Login Screen**, apply/sync your Plasma settings so the login box itself uses the CB colours and B612 Mono.
It also works as a desktop wallpaper. Remove with `./login/install-login.sh --remove`.

## Uninstall

```bash
cb-theme island off                   # if you use CB Island; then ./install.sh --remove in its folder
./install.sh --remove     # switches back to your theme and removes everything
```

## Where things go

| Part | Installs to | Built from |
|---|---|---|
| Colour schemes (day, night) | `~/.local/share/color-schemes/` | `build/build.py` |
| Plasma style: panel, popups, tooltips, taskbar, highlights | `~/.local/share/plasma/desktoptheme/cb-monitor/` | `build/build.py` |
| Window decoration (day, night) | `~/.local/share/aurorae/themes/` | `build/build.py` |
| Global themes + boot-readout splash | `~/.local/share/plasma/look-and-feel/org.cbmonitor.*` | `build/build.py`, `build/splash/Splash.qml` |
| Scan-open window animation | `~/.local/share/kwin/effects/cbscanopen/` | `theme/kwin/effects/` |
| Glass window rules + Ctrl+0 "solid window" script | `~/.config/kwinrulesrc` (two `cb-monitor-*` rules), `~/.local/share/kwin/scripts/cbsolid/` | `shell/kwin-glass.py`, `theme/kwin/scripts/` |
| Konsole schemes + profiles | `~/.local/share/konsole/` | `build/konsole.py` |
| Terminal welcome message, fastfetch layout | `~/.local/share/cb-monitor/`, linked from `~/.bashrc.d/` while active | `motd/`, `shell/` |
| Dock + tray pill (+ the CB Island panel, if installed) | applied by `cb-theme`; your panels are saved to `~/.config/cb-monitor/panel-backup/` | `shell/dock-layout.js` |
| OpenCode theme | `~/.config/opencode/themes/cb-monitor.json` | `build/opencode.py` |
| Wallpaper (day + night, 4 sizes) | `~/.local/share/wallpapers/CBMonitor` (your old one is remembered) | `build/wallpaper.py` |
| `cb-theme` command | `~/.local/bin/` | `bin/cb-theme` |
| B612 Mono font (OFL) | `~/.local/share/fonts/B612Mono/` | `fonts/` |
| CB Lock-On login backdrop | `~/.local/share/plasma/wallpapers/org.cbmonitor.lockon`, `/var/lib/plasmalogin/.local/share/` (sudo) | `login/` |

## Customising

Colours live in `build/build.py` (`DAY` / `NIGHT`) and `build/konsole.py`. Change them, re-run
`./install.sh`, then `cb-theme day` (or `night`).

CB Island's settings, files and troubleshooting are in [its README](https://github.com/pixelurbia/cb-island#readme).

## Licence

MIT (see [LICENSE](LICENSE)). B612 Mono is under the SIL Open Font License.
