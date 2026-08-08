#!/bin/bash
# Script para crear paquete portable de DCSS-es
# Uso: bash scripts/create_portable_package.sh

set -e

echo "╔══════════════════════════════════════════════════════════════════╗"
echo "║                                                                  ║"
echo "║   CREANDO PAQUETE PORTABLE - DCSS EN ESPAÑOL                    ║"
echo "║                                                                  ║"
echo "╚══════════════════════════════════════════════════════════════════╝"
echo ""

# Obtener directorio del script
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Encontrar el directorio de build más reciente
BUILD_DIR=$(ls -td /tmp/dcss-build-* 2>/dev/null | head -1)

if [ -z "$BUILD_DIR" ]; then
    echo "❌ Error: No se encuentra ningún directorio de build en /tmp/"
    echo ""
    echo "Primero debes compilar el juego:"
    echo "  bash scripts/build_con_traducciones.sh"
    exit 1
fi

echo "✅ Build encontrado: $BUILD_DIR"

# Verificar que el binario existe
if [ ! -f "$BUILD_DIR/crawl-ref/source/crawl" ]; then
    echo "❌ Error: No se encuentra el binario compilado"
    echo "Primero debes compilar el juego:"
    echo "  bash scripts/build_con_traducciones.sh"
    exit 1
fi

# Obtener versión del juego
GAME_VERSION="0.34.1"
PKG_VERSION="1.2.0"
PKG_NAME="dcss-es-portable-${GAME_VERSION}-v${PKG_VERSION}"
PKG_DIR="/tmp/$PKG_NAME"

echo "✅ Versión del juego: $GAME_VERSION"
echo "✅ Versión del paquete: $PKG_VERSION"
echo ""

# Limpiar directorio anterior si existe
if [ -d "$PKG_DIR" ]; then
    echo "🗑️  Limpiando directorio anterior..."
    find "$PKG_DIR" -type f -delete 2>/dev/null || true
    find "$PKG_DIR" -type d -empty -delete 2>/dev/null || true
fi

# Crear estructura del paquete
echo "📦 Creando estructura del paquete..."
mkdir -p "$PKG_DIR"/{bin,dat,settings}

# Copiar binario
echo "📋 Copiando binario..."
cp "$BUILD_DIR/crawl-ref/source/crawl" "$PKG_DIR/bin/"
chmod +x "$PKG_DIR/bin/crawl"

# Copiar archivos de datos
echo "📋 Copiando archivos de datos..."
cp -r "$BUILD_DIR/crawl-ref/source/dat/"* "$PKG_DIR/dat/"

# Copiar traducciones actualizadas
echo "📋 Copiando traducciones actualizadas..."
cp -r "$PROJECT_DIR/translations/ui/es/"* "$PKG_DIR/dat/ui/es/"
cp -r "$PROJECT_DIR/translations/descript/es/"* "$PKG_DIR/dat/descript/es/" 2>/dev/null || true
cp -r "$PROJECT_DIR/translations/database/es/"* "$PKG_DIR/dat/database/es/" 2>/dev/null || true

# Crear script de lanzamiento
echo "📝 Creando script de lanzamiento..."
cat > "$PKG_DIR/crawl" << 'EOF'
#!/bin/bash
# Script de lanzamiento para DCSS en Español (Portable)

# Obtener directorio donde está este script
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Configurar variables de entorno
export CRAWL_DIR="$SCRIPT_DIR"

# Crear directorio de configuración del usuario si no existe
mkdir -p "$HOME/.crawl"

# Copiar configuración por defecto si no existe
if [ ! -f "$HOME/.crawl/init.txt" ]; then
    cp "$SCRIPT_DIR/settings/init.txt" "$HOME/.crawl/init.txt"
    echo "✅ Configuración inicial creada en ~/.crawl/init.txt"
fi

# Verificar que el binario existe
if [ ! -f "$SCRIPT_DIR/bin/crawl" ]; then
    echo "❌ Error: No se encuentra el binario en $SCRIPT_DIR/bin/crawl"
    exit 1
fi

# Ejecutar el juego
echo "🎮 Iniciando Dungeon Crawl Stone Soup en Español..."
echo "📁 Directorio: $SCRIPT_DIR"
echo ""
exec "$SCRIPT_DIR/bin/crawl"
EOF
chmod +x "$PKG_DIR/crawl"

# Crear configuración preconfigurada
echo "📝 Creando configuración preconfigurada..."
cat > "$PKG_DIR/settings/init.txt" << 'EOF'
# Configuración de Dungeon Crawl Stone Soup - Español
# ================================================

# Idioma del juego
language = es

# Configuración recomendada para nuevos jugadores
# ================================================

# Mostrar ayuda al inicio
show_game_start_help = true

# Autoexplorar con 'o'
autoexplore_greed = true

# Mostrar mensajes importantes en color
message_colour = c:lightred:important

# Guardar automáticamente cada 10 turnos
autosave = true

# Mostrar HP/MP en la barra de título
title = game
EOF

# Copiar README e INSTALL
echo "📝 Copiando documentación..."
cp "$PROJECT_DIR/README.txt" "$PKG_DIR/" 2>/dev/null || echo "README.txt no encontrado, usando versión por defecto"
cp "$PROJECT_DIR/INSTALL.txt" "$PKG_DIR/" 2>/dev/null || echo "INSTALL.txt no encontrado, usando versión por defecto"

# Si no existen, crear versiones simples
if [ ! -f "$PKG_DIR/README.txt" ]; then
    cat > "$PKG_DIR/README.txt" << 'EOF'
DUNGEON CRAWL STONE SOUP - EDICIÓN EN ESPAÑOL
Versión: 0.34.1

Para jugar, ejecuta: ./crawl

Para más información, visita:
https://github.com/Ricard1974/dcss-es
EOF
fi

if [ ! -f "$PKG_DIR/INSTALL.txt" ]; then
    cat > "$PKG_DIR/INSTALL.txt" << 'EOF'
GUÍA DE INSTALACIÓN - DCSS EN ESPAÑOL (PORTABLE)

1. Descomprimir: tar -xzf dcss-es-portable-*.tar.gz
2. Entrar al directorio: cd dcss-es-portable
3. Ejecutar: ./crawl

Requisitos: Linux con liblua5.4, libsqlite3, libncursesw6
EOF
fi

# Calcular tamaño
echo ""
echo "📊 Tamaño del paquete:"
du -sh "$PKG_DIR"

# Crear tar.gz
echo ""
echo "📦 Creando archivo comprimido..."
cd /tmp
tar -czf "${PKG_NAME}.tar.gz" "$PKG_NAME/"

# Verificar
TAR_SIZE=$(ls -lh "/tmp/${PKG_NAME}.tar.gz" | awk '{print $5}')

echo ""
echo "╔══════════════════════════════════════════════════════════════════╗"
echo "║                                                                  ║"
echo "║   ✅ PAQUETE CREADO EXITOSAMENTE                                 ║"
echo "║                                                                  ║"
echo "╚══════════════════════════════════════════════════════════════════╝"
echo ""
echo "📦 Archivo: /tmp/${PKG_NAME}.tar.gz"
echo "📏 Tamaño: $TAR_SIZE"
echo ""
echo "📋 Para distribuir:"
echo "   1. Copia el archivo a donde quieras"
echo "   2. El usuario solo necesita:"
echo "      tar -xzf ${PKG_NAME}.tar.gz"
echo "      cd ${PKG_NAME}"
echo "      ./crawl"
echo ""
echo "🎮 ¡Listo para jugar!"
