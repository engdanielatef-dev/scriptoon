#!/bin/sh
# Debian / Ubuntu / Mint package (needs dist/voice and models)
set -e
R=build/deb; L=$R/opt/scriptoon; rm -rf $R; mkdir -p $L $R/DEBIAN $R/usr/bin $R/usr/share/applications $R/usr/share/icons/hicolor/512x512/apps $R/usr/share/icons/hicolor/128x128/apps
cp -r app.py director.py heat.py icons.py looks.py make.py paths.py render.py slides.py assets examples fonts models licenses LICENSE NOTICE.md dist/voice $L/
I=io.github.engdanielatef_dev.Scriptoon
cp packaging/icon-512.png $R/usr/share/icons/hicolor/512x512/apps/$I.png; cp assets/logo.png $R/usr/share/icons/hicolor/128x128/apps/$I.png
printf '#!/bin/sh\nexec /usr/bin/python3 /opt/scriptoon/app.py "$@"\n' > $R/usr/bin/scriptoon; chmod 755 $R/usr/bin/scriptoon
cat > $R/usr/share/applications/$I.desktop <<E
[Desktop Entry]
Type=Application
Name=Scriptoon
Comment=Turn a script into an explainer video
Comment[ar]=حوّل السكريبت لفيديو شرح
Exec=scriptoon
Icon=$I
Terminal=false
Categories=AudioVideo;Video;Education;
E
cat > $R/DEBIAN/control <<E
Package: scriptoon
Version: 0.1
Architecture: amd64
Section: video
Priority: optional
Maintainer: engdanielatef-dev <358712147+engdanielatef-dev@users.noreply.github.com>
Installed-Size: $(du -sk $R | cut -f1)
Depends: python3, python3-gi, python3-gi-cairo, python3-cairo, gir1.2-gtk-4.0, gir1.2-adw-1 (>= 1.5), gir1.2-pango-1.0, ffmpeg
Description: Turn a script into an explainer video
 Paste an English script, pick a style, and get a narrated video. Works offline.
E
chmod -R u+rwX,go+rX,go-w $R; mkdir -p dist; dpkg-deb --root-owner-group -Zxz -z1 --build $R dist/Scriptoon-Linux.deb
