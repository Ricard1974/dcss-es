# 🎮 Guía de Instalación - DCSS en Español

Esta guía te ayudará a instalar y jugar Dungeon Crawl Stone Soup en español desde cero.

---

## 📋 Requisitos Previos

### Sistema Operativo
- **Linux** (recomendado): Ubuntu 20.04+, Debian 11+, o cualquier distribución moderna
- **WSL2** (Windows): Windows 10/11 con WSL2 instalado
- **macOS**: No probado oficialmente, pero debería funcionar

### Herramientas Necesarias
```bash
# En Ubuntu/Debian
sudo apt update
sudo apt install -y git build-essential python3 python3-pip

# Verificar versiones
git --version      # Debe ser 2.x o superior
python3 --version  # Debe ser 3.8 o superior
g++ --version      # Debe ser 9.x o superior
```

### Espacio en Disco
- **~500 MB** para el código fuente y compilación
- **~100 MB** para el juego compilado

---

## 🚀 Instalación Paso a Paso

### 1. Clonar el Repositorio

```bash
# Crear directorio de proyectos (si no existe)
mkdir -p ~/proyectos
cd ~/proyectos

# Clonar el repositorio de traducción
git clone https://github.com/Ricard1974/dcss-es.git
cd dcss-es
```

### 2. Compilar el Juego

El proyecto incluye un script automatizado que:
- Descarga el código fuente de DCSS v0.34.1
- Aplica los parches de traducción
- Compila el binario
- Copia los archivos de traducción

```bash
# Ejecutar el script de compilación
bash scripts/build_con_traducciones.sh
```

**⏱️ Tiempo estimado**: 10-20 minutos (depende de tu CPU)

**📝 Nota**: El script creará un directorio temporal en `/tmp/dcss-build-*/` con el código fuente compilado.

### 3. Verificar la Compilación

Después de compilar, verifica que todo esté correcto:

```bash
# Ejecutar el verificador
python3 scripts/verify.py
```

**Resultado esperado**:
```
🎉 0 ERRORES
✅ TODO CORRECTO - No declarar 'listo' hasta que errores=0
```

Si hay errores, revisa la sección de [Solución de Problemas](#solución-de-problemas).

### 4. Configurar el Idioma

Crea o edita el archivo de configuración de DCSS:

```bash
# Crear directorio de configuración (si no existe)
mkdir -p ~/.crawl

# Configurar idioma español
echo "language = es" >> ~/.crawl/init.txt

# Verificar que se configuró correctamente
cat ~/.crawl/init.txt
```

**⚠️ Importante**: NO uses la variable de entorno `LANGUAGE=es`. DCSS usa la opción `language` del archivo de configuración.

### 5. Ejecutar el Juego

```bash
# Navegar al directorio del binario compilado
cd /tmp/dcss-build-*/crawl-ref/source

# Ejecutar el juego
./crawl
```

**💡 Tip**: Puedes crear un alias para facilitar el acceso:

```bash
# Añadir al ~/.bashrc o ~/.zshrc
echo 'alias crawl-es="/tmp/dcss-build-*/crawl-ref/source/crawl"' >> ~/.bashrc
source ~/.bashrc

# Ahora puedes ejecutar simplemente:
crawl-es
```

---

## 🎯 Primera Partida

### Crear Personaje

1. **Nombre**: Introduce un nombre para tu personaje (o deja aleatorio)
2. **Especie**: Elige entre las razas disponibles (Humano, Elfo, Enano, etc.)
3. **Clase**: Elige tu clase (Guerrero, Mago, Ladrón, etc.)
4. **Religión**: Opcionalmente, elige un dios para adorar

### Controles Básicos

| Tecla | Acción |
|-------|--------|
| `?` | Ayuda (muestra todos los comandos) |
| `.` | Esperar un turno |
| `o` | Autoexplorar |
| `i` | Inventario |
| `m` | Habilidades |
| `@` | Estado del personaje |
| `^` | Religión |
| `>` | Bajar escaleras |
| `<` | Subir escaleras |
| `Q` | Salir del juego |

### Verificar que Funciona

Deberías ver:
- ✅ Menús en español
- ✅ Mensajes del juego en español
- ✅ Descripciones de objetos en español
- ✅ Nombres de monstruos en inglés (es normal, no se traducen)

---

## 🔧 Solución de Problemas

### Error: "No se encuentra el binario"

**Problema**: El script de compilación no generó el binario.

**Solución**:
```bash
# Verificar que el binario existe
ls -lh /tmp/dcss-build-*/crawl-ref/source/crawl

# Si no existe, recompilar
cd ~/proyectos/dcss-es
bash scripts/build_con_traducciones.sh
```

### Error: "verify.py muestra errores"

**Problema**: Los archivos de traducción no están sincronizados.

**Solución**:
```bash
cd ~/proyectos/dcss-es

# Sincronizar archivos
cp translations/ui/es/*.txt dat/ui/es/

# Volver a verificar
python3 scripts/verify.py
```

### Error: "El juego se muestra en inglés"

**Problema**: El idioma no está configurado correctamente.

**Solución**:
```bash
# Verificar configuración
cat ~/.crawl/init.txt

# Si no tiene "language = es", añadirlo
echo "language = es" >> ~/.crawl/init.txt

# Reiniciar el juego
```

### Error: "No se puede compilar - faltan dependencias"

**Problema**: Faltan herramientas de compilación.

**Solución**:
```bash
# Ubuntu/Debian
sudo apt install -y build-essential git python3

# Fedora
sudo dnf install -y gcc gcc-c++ make git python3

# Arch
sudo pacman -S base-devel git python
```

### Error: "Permission denied" al ejecutar el binario

**Problema**: El binario no tiene permisos de ejecución.

**Solución**:
```bash
chmod +x /tmp/dcss-build-*/crawl-ref/source/crawl
```

---

## 📊 Estado del Proyecto

### Cobertura de Traducción

| Componente | Cobertura | Estado |
|------------|-----------|--------|
| UI menús/estático | 100% | ✅ Completo |
| Format strings combate | 95% | ✅ 33 son debug interno |
| Strings importantes | 100% | ✅ Recién añadidos |
| Descripciones | 100% | ✅ Completo |
| Base de datos | 100% | ✅ Completo |
| **Total** | **99%** | ✅ **0 errores** |

### ¿Qué está traducido?

- ✅ Todos los menús y opciones
- ✅ Mensajes de combate (95%)
- ✅ Descripciones de monstruos, objetos, hechizos
- ✅ Diálogos de dioses y NPCs
- ✅ Ayuda y manuales
- ✅ Nombres de especies y clases

### ¿Qué NO está traducido?

- ❌ Nombres de monstruos (se muestran en inglés por convención del juego)
- ❌ 72 strings de debug/interno (no visibles para jugadores normales)

---

## 🔄 Actualizaciones

Para actualizar a la última versión:

```bash
cd ~/proyectos/dcss-es

# Descargar últimos cambios
git pull

# Recompilar
bash scripts/build_con_traducciones.sh

# Verificar
python3 scripts/verify.py
```

---

## 📚 Recursos Adicionales

### Documentación del Proyecto
- [README.md](README.md) - Descripción general del proyecto
- [HANDOFF.md](HANDOFF.md) - Guía técnica para desarrolladores
- [CHANGELOG.md](CHANGELOG.md) - Historial de cambios

### Comunidad DCSS
- [Wiki oficial](https://crawl.develz.org/wiki/)
- [Foro de la comunidad](https://crawl.develz.org/tavern/)
- [Repositorio upstream](https://github.com/crawl/crawl)

### Reportar Problemas
Si encuentras errores de traducción o bugs:
1. Abre un [issue en GitHub](https://github.com/Ricard1974/dcss-es/issues)
2. Describe el problema con detalle
3. Incluye capturas de pantalla si es posible

---

## 🎉 ¡A Jugar!

Ahora estás listo para disfrutar de Dungeon Crawl Stone Soup en español. 

**Consejos para principiantes**:
1. Empieza con un Humano Guerrero o Humano Cazador
2. Explora con cuidado, no te apresures
3. Usa la ayuda (`?`) frecuentemente
4. Guarda el juego a menudo (`S`)
5. ¡Diviértete!

---

**Última actualización**: Julio 2026  
**Versión del juego**: DCSS v0.34.1  
**Versión de la traducción**: 1.2.0
