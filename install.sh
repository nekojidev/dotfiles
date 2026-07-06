#!/usr/bin/env bash
# Catppuccin Mocha rice installer for KDE Plasma 6 on Wayland
set -euo pipefail

DOTFILES="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; BLUE='\033[0;34m'
MAUVE='\033[0;35m'; NC='\033[0m'

info()    { echo -e "${BLUE}[info]${NC} $*"; }
success() { echo -e "${GREEN}[ok]${NC}   $*"; }
warn()    { echo -e "${YELLOW}[warn]${NC} $*"; }
error()   { echo -e "${RED}[err]${NC}  $*"; exit 1; }

# ── Sanity checks ────────────────────────────────────────────────────────────
[[ "$XDG_CURRENT_DESKTOP" == "KDE" ]] || warn "Not running KDE — some steps may fail"
[[ "$XDG_SESSION_TYPE"    == "wayland" ]] || warn "Not on Wayland — Conky step will differ"

command -v pacman &>/dev/null || error "pacman not found — Arch-based system required"
command -v yay    &>/dev/null || command -v paru &>/dev/null \
    || warn "No AUR helper found (yay/paru) — AUR packages will be skipped"

AUR=$(command -v yay 2>/dev/null || command -v paru 2>/dev/null || true)

# ── 1. System packages ───────────────────────────────────────────────────────
info "Installing system packages..."
sudo pacman -S --needed --noconfirm \
    papirus-icon-theme \
    kvantum \
    kvantum-qt5 \
    conky \
    noto-fonts

success "System packages installed"

# ── 2. AUR packages ──────────────────────────────────────────────────────────
if [[ -n "$AUR" ]]; then
    info "Installing AUR packages..."
    "$AUR" -S --needed --noconfirm \
        plasma6-applets-eventcalendar 2>/dev/null \
        || warn "plasma6-applets-eventcalendar skipped"
    success "AUR packages done"
else
    warn "Skipping AUR packages (no yay/paru)"
fi

# ── 3. Color scheme ──────────────────────────────────────────────────────────
info "Installing Catppuccin Mocha color scheme..."
mkdir -p "$HOME/.local/share/color-schemes"
cp "$DOTFILES/colors/CatppuccinMocha.colors" "$HOME/.local/share/color-schemes/"
plasma-apply-colorscheme CatppuccinMocha 2>/dev/null \
    && success "Color scheme applied" \
    || warn "plasma-apply-colorscheme failed — apply manually in System Settings"

# ── 4. Kvantum theme ─────────────────────────────────────────────────────────
info "Installing Kvantum theme..."
mkdir -p "$HOME/.config/Kvantum/catppuccin-mocha-mauve"
cp "$DOTFILES/config/kvantum/kvantum.kvconfig" "$HOME/.config/Kvantum/"
cp "$DOTFILES/config/kvantum/catppuccin-mocha-mauve/"* \
    "$HOME/.config/Kvantum/catppuccin-mocha-mauve/"
success "Kvantum theme installed (catppuccin-mocha-mauve)"
info "  → Finish in System Settings → Appearance → Application Style → kvantum-dark"

# ── 5. KDE global config (fonts + widget style) ──────────────────────────────
info "Applying KDE font & style config..."
if [[ -f "$HOME/.config/kdeglobals" ]]; then
    # Merge only our keys, don't overwrite user's full config
    kwriteconfig6 --file kdeglobals --group General \
        --key font          "Noto Sans,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
    kwriteconfig6 --file kdeglobals --group General \
        --key fixed         "Fira Code,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
    kwriteconfig6 --file kdeglobals --group General \
        --key menuFont      "Noto Sans,10,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
    kwriteconfig6 --file kdeglobals --group General \
        --key toolBarFont   "Noto Sans,9,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
    kwriteconfig6 --file kdeglobals --group KDE \
        --key widgetStyle   "kvantum-dark"
    kwriteconfig6 --file kdeglobals --group Icons \
        --key Theme         "Papirus-Dark"
    success "Fonts and widget style configured"
else
    cp "$DOTFILES/config/kde/kdeglobals" "$HOME/.config/"
    success "kdeglobals installed"
fi

# ── 6. KWin effects ──────────────────────────────────────────────────────────
info "Applying KWin config (blur, rounded corners, animations)..."
cp "$DOTFILES/config/kde/kwinrc" "$HOME/.config/kwinrc"
qdbus6 org.kde.KWin /KWin reconfigure 2>/dev/null && success "KWin reloaded" \
    || warn "KWin reload failed — log out and back in"

# ── 7. Wallpaper ─────────────────────────────────────────────────────────────
info "Setting wallpaper..."
mkdir -p "$HOME/Pictures/Wallpapers"
cp "$DOTFILES/wallpapers/catppuccin-ultra-aurora.png" "$HOME/Pictures/Wallpapers/"
plasma-apply-wallpaperimage "$HOME/Pictures/Wallpapers/catppuccin-ultra-aurora.png" \
    2>/dev/null && success "Wallpaper applied" \
    || warn "Apply wallpaper manually: right-click desktop → Configure Desktop"

# ── 8. Conky clock ───────────────────────────────────────────────────────────
info "Installing Conky clock config..."
mkdir -p "$HOME/.config/conky"
cp "$DOTFILES/config/conky/catppuccin-clock.conf" "$HOME/.config/conky/"
mkdir -p "$HOME/.config/autostart"
cp "$DOTFILES/config/autostart/conky-clock.desktop" "$HOME/.config/autostart/"
success "Conky clock installed (autostart enabled)"
info "  → Start now: conky -c ~/.config/conky/catppuccin-clock.conf -d"

# ── 9. Regenerate wallpaper (optional) ───────────────────────────────────────
if command -v python3 &>/dev/null && python3 -c "from PIL import Image" 2>/dev/null; then
    read -rp $'\n[optional] Regenerate wallpaper from source? (y/N) ' ans
    if [[ "$ans" =~ ^[Yy]$ ]]; then
        info "Generating wallpaper..."
        python3 "$DOTFILES/scripts/gen_wallpaper.py"
        plasma-apply-wallpaperimage "$HOME/Pictures/Wallpapers/catppuccin-ultra-aurora.png" \
            2>/dev/null
        success "Wallpaper regenerated"
    fi
else
    warn "python3-pillow not found — using pre-built wallpaper"
fi

# ── Done ──────────────────────────────────────────────────────────────────────
echo ""
echo -e "${MAUVE}╭─────────────────────────────────────────╮${NC}"
echo -e "${MAUVE}│${NC}   Catppuccin Mocha rice installed! 🌸   ${MAUVE}│${NC}"
echo -e "${MAUVE}╰─────────────────────────────────────────╯${NC}"
echo ""
echo -e "  Log out and back in (or run ${YELLOW}plasmashell --replace${NC}) to apply all changes."
echo ""
