
#!/bin/bash
set -e

APP_NAME="encuesta"
VERSION="1.1"
PKG_DIR="${APP_NAME}_${VERSION}"

# Limpieza previa
rm -rf $PKG_DIR
mkdir -p $PKG_DIR/DEBIAN
mkdir -p $PKG_DIR/usr/local/bin
mkdir -p $PKG_DIR/usr/local/lib/$APP_NAME

# Copiar archivo encuesta.py
cp encuesta.py $PKG_DIR/usr/local/lib/$APP_NAME/

# Crear script ejecutable
cat <<EOF > $PKG_DIR/usr/local/bin/$APP_NAME
#!/bin/bash
python3 /usr/local/lib/$APP_NAME/encuesta.py
EOF
chmod +x $PKG_DIR/usr/local/bin/$APP_NAME

# Crear archivo de control
cat <<EOF > $PKG_DIR/DEBIAN/control
Package: $APP_NAME
Version: $VERSION
Section: base
Priority: optional
Architecture: all
Depends: python3, python3-flask
Maintainer: Gotohatji <gotohatji@example.com>
Description: Encuesta votable en Flask (Twitter, WhatsApp y Facebook)
EOF

# Construir el paquete
dpkg-deb --build $PKG_DIR

echo "✅ Listo: $PKG_DIR.deb"
