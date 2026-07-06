# dotfiles — Catppuccin Mocha · KDE Plasma 6

Personal rice for KDE Plasma 6 on Wayland using the [Catppuccin Mocha](https://github.com/catppuccin/catppuccin) color palette — dark background with purple and blue accents.

---

## Screenshot

<!-- TODO: add screenshot -->
> `spectacle -f -o screenshot.png`

---

## Stack

| Component | Value |
|-----------|-------|
| OS | Arch Linux (zen kernel) |
| DE | KDE Plasma 6.7 |
| Session | Wayland |
| Color scheme | Catppuccin Mocha |
| Qt style | Kvantum (`catppuccin-mocha-mauve`) |
| Icons | Papirus-Dark |
| UI font | Noto Sans 10 |
| Mono font | Fira Code 10 |
| Wallpaper | Generated via `scripts/gen_wallpaper.py` |
| Clock overlay | Conky (native Wayland) |

---

## Structure

```
dotfiles/
├── install.sh                          # One-shot installer
├── colors/
│   └── CatppuccinMocha.colors          # KDE color scheme
├── config/
│   ├── autostart/
│   │   └── conky-clock.desktop         # Conky autostart entry
│   ├── conky/
│   │   └── catppuccin-clock.conf       # Desktop clock overlay
│   ├── kde/
│   │   ├── kdeglobals                  # Fonts, widget style, icons
│   │   └── kwinrc                      # Window effects (blur, rounded corners)
│   └── kvantum/
│       ├── kvantum.kvconfig            # Active Kvantum theme
│       └── catppuccin-mocha-mauve/     # Theme files (SVG + kvconfig)
├── scripts/
│   └── gen_wallpaper.py                # Aurora wallpaper generator (Python/Pillow)
└── wallpapers/
    └── catppuccin-ultra-aurora.png     # Pre-built wallpaper 1920×1080
```

---

## Installation

### Dependencies

```bash
# Official repos
sudo pacman -S papirus-icon-theme kvantum kvantum-qt5 conky noto-fonts

# AUR — optional: Google Calendar widget
yay -S plasma6-applets-eventcalendar
```

### Automatic

```bash
git clone https://github.com/YOUR_USERNAME/dotfiles.git ~/dotfiles
cd ~/dotfiles
./install.sh
```

The script will:
1. Install required packages via `pacman`
2. Apply the Catppuccin Mocha color scheme
3. Install and activate the Kvantum theme
4. Configure fonts and widget style via `kwriteconfig6`
5. Copy KWin config and reload it
6. Set the wallpaper
7. Enable Conky autostart

After installation, log out and back in, or run:

```bash
plasmashell --replace &
```

### Manual (step by step)

<details>
<summary>Expand</summary>

**Color scheme**
```bash
cp colors/CatppuccinMocha.colors ~/.local/share/color-schemes/
plasma-apply-colorscheme CatppuccinMocha
```

**Kvantum**
```bash
cp -r config/kvantum/catppuccin-mocha-mauve ~/.config/Kvantum/
cp config/kvantum/kvantum.kvconfig ~/.config/Kvantum/
# Then: System Settings → Appearance → Application Style → kvantum-dark
```

**KWin effects**
```bash
cp config/kde/kwinrc ~/.config/kwinrc
qdbus6 org.kde.KWin /KWin reconfigure
```

**Fonts**
```bash
kwriteconfig6 --file kdeglobals --group General --key font "Noto Sans,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
kwriteconfig6 --file kdeglobals --group General --key fixed "Fira Code,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
```

**Icons**
```bash
kwriteconfig6 --file kdeglobals --group Icons --key Theme "Papirus-Dark"
```

**Wallpaper**
```bash
plasma-apply-wallpaperimage wallpapers/catppuccin-ultra-aurora.png
```

**Conky clock**
```bash
cp config/conky/catppuccin-clock.conf ~/.config/conky/
cp config/autostart/conky-clock.desktop ~/.config/autostart/
conky -c ~/.config/conky/catppuccin-clock.conf -d
```

</details>

---

## Wallpaper generation

The wallpaper is generated procedurally — multi-layer aurora curtains, a Milky Way band, a star field with diffraction spikes, and a vignette — all in Catppuccin Mocha colors.

```bash
# Requires: python-pillow
sudo pacman -S python-pillow
python3 scripts/gen_wallpaper.py
```

Output: `~/Pictures/Wallpapers/catppuccin-ultra-aurora.png`

To change the accent colors, edit the palette variables at the top of the script:

```python
MAUVE  = np.array([203, 166, 247], float)  # #cba6f7
BLUE   = np.array([137, 180, 250], float)  # #89b4fa
```

---

## Color palette

| Role | Name | Hex |
|------|------|-----|
| Window background | Base | `#1e1e2e` |
| Panel background | Mantle | `#181825` |
| Text | Text | `#cdd6f4` |
| Primary accent | Mauve | `#cba6f7` |
| Secondary accent | Blue | `#89b4fa` |
| Lavender | Lavender | `#b4befe` |
| Pink | Pink | `#f5c2e7` |
| Success | Green | `#a6e3a1` |
| Error | Red | `#f38ba8` |

Full palette: [catppuccin.com](https://catppuccin.com)

---

## KWin effects

Configured in `config/kde/kwinrc`:

| Effect | Status |
|--------|--------|
| Background blur | ✓ |
| Rounded window corners (10px) | ✓ |
| Sliding popups | ✓ |
| Glide (open/close animation) | ✓ |
| Wobbly windows | ✗ |

---

## Notes

- **Conky** runs in native Wayland mode (`out_to_wayland = true`). The XWayland mode (`out_to_x = true`) does not render as a desktop overlay under KDE Plasma 6.
- **Kvantum** styles Qt applications (Dolphin, Kate, Konsole, etc.). Restart apps after switching the style in System Settings.
- The desktop clock is a Plasma widget (applet id 28 in `plasma-org.kde.plasma.desktop-appletsrc`). The Conky config is kept as an alternative — use it instead if you prefer.
