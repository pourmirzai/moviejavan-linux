#!/usr/bin/env bash
# Build the moviejavan .deb package.
#
# The package installs:
#   /opt/moviejavan/            the Python package (WebKitGTK shell)
#   /usr/bin/moviejavan         launcher script
#   /usr/share/applications/    desktop entry
#   /usr/share/icons/hicolor/   application icons
#
# Debian packaging tooling (dpkg-deb) is required; nothing else.
set -euo pipefail

root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$root"

command -v dpkg-deb >/dev/null 2>&1 || {
    echo 'dpkg-deb is required; install the "dpkg" package first.' >&2
    exit 127
}
python3 -m unittest discover -s tests >/dev/null

version=$(python3 - <<'PY'
import re
from pathlib import Path
match = re.search(r'^__version__ = "([^"]+)"', Path("moviejavan/__init__.py").read_text(encoding="utf-8"), re.MULTILINE)
print(match.group(1) if match else "0.0.0")
PY
)
staged="dist/moviejavan_${version}_all"
rm -rf "$staged"
mkdir -p \
    "$staged/DEBIAN" \
    "$staged/opt/moviejavan" \
    "$staged/usr/bin" \
    "$staged/usr/share/applications" \
    "$staged/usr/share/icons/hicolor"

cp -a moviejavan "$staged/opt/moviejavan/"
find "$staged/opt/moviejavan" -name '__pycache__' -type d -exec rm -rf {} + 2>/dev/null || true
find packaging/icons/hicolor -type f -name 'moviejavan.png' | while read -r icon; do
    size_dir=$(basename "$(dirname "$(dirname "$icon")")")
    install -D -m 0644 "$icon" "$staged/usr/share/icons/hicolor/$size_dir/apps/moviejavan.png"
done

cat > "$staged/usr/bin/moviejavan" <<'LAUNCHER'
#!/bin/sh
# Launcher for the MovieJavan web shell.
export PYTHONPATH=/opt/moviejavan
exec python3 -m moviejavan "$@"
LAUNCHER
chmod 0755 "$staged/usr/bin/moviejavan"

cat > "$staged/usr/share/applications/moviejavan.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=MovieJavan
Name[fa]=مووی جوان
GenericName=MovieJavan streaming client
GenericName[fa]=کارگیر پخش مووی جوان
Comment=Watch MovieJavan in a native window
Comment[fa]=تماشای مووی جوان در پنجرهٔ بومی لینوکس
Exec=moviejavan
Icon=moviejavan
Terminal=false
Categories=Network;AudioVideo;Video;Player;
StartupWMClass=moviejavan
Actions=new-window;

[Desktop Action new-window]
Name=Open MovieJavan
Name[fa]=بازکردن مووی جوان
Exec=moviejavan
DESKTOP

cat > "$staged/DEBIAN/control" <<CONTROL
Package: moviejavan
Version: ${version}
Section: video
Priority: optional
Architecture: all
Depends: python3 (>= 3.10), python3-gi, gir1.2-gtk-3.0, gir1.2-webkit2-4.1
Recommends: vlc
Suggests: mpv
Installed-Size: $(du -sk "$staged/opt/moviejavan" | cut -f1)
Maintainer: pourmirzai <pourmirzai@users.noreply.github.com>
Homepage: https://github.com/pourmirzai/moviejavan-linux
Description: Native Linux shell for the MovieJavan web application
 The real MovieJavan /playstore web app rendered in WebKitGTK.
 Login persists in a local WebKit profile. type=vlc links hand off
 to VLC (or another installed player) and type=idm links download
 to ~/Downloads/MovieJavan.
CONTROL

cat > "$staged/DEBIAN/postinst" <<'POSTINST'
#!/bin/sh
set -e
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database /usr/share/applications || true
fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -f -t /usr/share/icons/hicolor || true
fi
POSTINST
chmod 0755 "$staged/DEBIAN/postinst"

cat > "$staged/DEBIAN/prerm" <<'PRERM'
#!/bin/sh
set -e
# The WebKit profile keeps the user's login; it is intentionally preserved.
exit 0
PRERM
chmod 0755 "$staged/DEBIAN/prerm"

mkdir -p dist
dpkg-deb --root-owner-group --build "$staged" "dist/moviejavan_${version}_all.deb"
rm -rf "$staged"
ls -lh "dist/moviejavan_${version}_all.deb"
