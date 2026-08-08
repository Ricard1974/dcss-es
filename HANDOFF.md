# HANDOFF.md — Guía para retomar el proyecto

**Estado actual**: ✅ Proyecto completado y estable (julio 2026)

---

## 🚫 QUÉ NO TOCAR

### Archivos que funcionan correctamente
- `translations/ui/es/*.txt` — 10 archivos, 100% traducidos, 0 errores
- `translations/descript/es/*.txt` — 23 archivos, 100% traducidos
- `translations/database/es/*.txt` — 23 archivos, 100% traducidos
- `scripts/build_con_traducciones.sh` — Compila correctamente con todos los parches
- `scripts/verify.py` — Verificación post-build, 0 errores
- `scripts/fix_message_mprf.py` — Hook en `do_message_print()` para format strings

### Sistema de traducción C++
- `translation.cc` — Infraestructura `tr()` + carga de archivos .txt
- `translation.cc` — Fix del filtro: `line.substr(0,2) == "%%"` (NO `line[0] == '%'`)
- `message.cc` — Hook en `_mpr()` para strings estáticos
- `message.cc` — Hook en `do_message_print()` para format strings con %s
- `format.cc`, `cio.cc`, `libunix.cc`, `startup.cc`, `command.cc`, `newgame.cc`, `menu.cc` — Todos con `tr()` aplicado

### Configuración
- Idioma: `language = es` en `~/.crawl/init.txt` (NO usar `LANGUAGE=es` env var)
- Binario: `~/proyectos/dcss-squashfs/squashfs-root/usr/bin/crawl`
- Traducciones: `~/proyectos/dcss-squashfs/squashfs-root/usr/dat/ui/es/`

---

## ✅ QUÉ SE PUEDE MEJORAR (opcional)

### 1. Strings de debug sin traducir (72 casos)
**Ubicación**: Código C++ en `mprf()` calls
**Impacto**: Solo visibles en modo desarrollador
**Ejemplos**:
- `AI debug: mon %d behv=%d foe=%d`
- `Failed to place %s; last builder error: %s`
- `Adding (%d,%d) to hash (total dist = %d)`

**Nota**: De los 72 restantes, 56 son debug/interno y 16 son strings con formato especial o incompletos. Los strings importantes de juego ya fueron traducidos recientemente.

**Cómo traducir**:
```bash
# 1. Extraer strings sin traducir
cd /tmp/dcss-src/crawl-ref/source
grep -rh 'mprf("' *.cc | sed 's/.*mprf("\([^"]*\)".*/\1/' | sort -u > /tmp/mprf_strings.txt

# 2. Comparar con traducciones existentes
cd ~/proyectos/dcss-es
cat translations/ui/es/*.txt | grep '|' | cut -d'|' -f1 | sort -u > /tmp/translated_keys.txt
comm -23 /tmp/mprf_strings.txt /tmp/translated_keys.txt > /tmp/untranslated.txt

# 3. Traducir y añadir a combat.txt o misc.txt
# Formato: clave|traducción
```

**Prioridad**: BAJA — solo afecta a desarrolladores

### 2. Nombres de especies en inglés
**Ubicación**: `translations/ui/es/names.txt`
**Estado actual**: Gnoll, Kobold, Tengu, Spriggan se mantienen en inglés
**Razón**: Convención del juego original
**Si se quiere traducir**:
```
Gnoll|Gnoll → Gnoll|Gnol
Kobold|Kobold → Kobold|Kobold (se mantiene)
Tengu|Tengu → Tengu|Tengu (se mantiene)
Spriggan|Spriggan → Spriggan|Spriggan (se mantiene)
```

**Prioridad**: MUY BAJA — los jugadores reconocen los nombres originales

### 3. Calidad de traducciones automáticas
**Problema**: Algunas traducciones de LibreTranslate son literales o incorrectas
**Ejemplos corregidos**:
- "the ball python" → "la pitón" (no "the ball python")
- "bites you but does no damage" → "te muerde pero no te hace daño"
- "Yanked forward" → "empujado hacia adelante"
- "Su %s" → "Tu %s" (tuteo correcto)

**Cómo revisar**:
```bash
# Buscar inglés mezclado en traducciones
grep -n '|.*\bthe\b\|\bYou\b\|\bhits\b\|\bmisses\b' translations/ui/es/*.txt

# Buscar "usted" (debe ser "tú")
grep -n '\busted\b' translations/ui/es/*.txt

# Verificar con verify.py
python3 scripts/verify.py
```

**Prioridad**: MEDIA — mejorar progresivamente

---

## 🔧 FLUJO DE TRABAJO

### Compilar el proyecto
```bash
cd ~/proyectos/dcss-es
bash scripts/build_con_traducciones.sh
```

**Qué hace**:
1. Clona DCSS v0.34.1 desde GitHub
2. Aplica parches C++ (translation.cc, message.cc, etc.)
3. Copia traducciones a `dat/ui/es/`
4. Compila el binario en `/tmp/dcss-build-*/crawl-ref/source/crawl`
5. Copia el binario a `~/proyectos/dcss-squashfs/squashfs-root/usr/bin/crawl`

### Verificar el build
```bash
cd ~/proyectos/dcss-es
python3 scripts/verify.py
```

**Debe mostrar**: `🎉 0 ERRORES`

**Si hay errores**:
- `combat.txt: translations/ vs dat/ diferente tamaño` → Ejecutar:
  ```bash
  cp translations/ui/es/combat.txt dat/ui/es/combat.txt
  cp translations/ui/es/combat.txt ~/proyectos/dcss-squashfs/squashfs-root/usr/dat/ui/es/combat.txt
  ```

### Probar el juego
```bash
# Configurar idioma (solo la primera vez)
echo "language = es" >> ~/.crawl/init.txt

# Ejecutar el juego
cd ~/proyectos/dcss-squashfs/squashfs-root/usr
./bin/crawl
```

### Bot de prueba QA
```bash
cd ~/proyectos/dcss-es
timeout 300 python3 scripts/bot_qa.py
```

**Qué hace**: Juega automáticamente y detecta texto en inglés en pantalla.

---

## ⚠️ ERRORES CONOCIDOS Y SOLUCIONES

### 1. Filtro que descartaba claves con %s
**Problema**: `translation.cc` tenía `line[0] == '%'` que descartaba TODAS las claves que empezaban con `%s`, incluyendo las 384 traducciones de combate.

**Solución aplicada**: Cambiar a `line.substr(0,2) == "%%"` para solo ignorar separadores `%%%%`.

**NO revertir este cambio**.

### 2. Hook en `_mpr()` insuficiente para format strings
**Problema**: `_mpr()` traducía DESPUÉS de `vsnprintf`, por lo que las cadenas con `%s` ya venían con nombres de monstruo interpolados (ej: "You hit the goblin") y no matcheaban con las claves (ej: "You hit %s").

**Solución aplicada**: Hook adicional en `do_message_print()` que traduce el FORMATO antes de formatear:
```cpp
string fmt = tr(format);  // Traduce "%s hits you" → "%s te golpea"
vsnprintf(buff, sizeof(buff), fmt.c_str(), argp);  // Luego sustituye args
```

**NO revertir este cambio**.

### 3. Binario no se actualiza después de compilar
**Problema**: El build script compila en `/tmp/dcss-build-*/` pero no copia automáticamente al squashfs.

**Solución**: El build script YA copia el binario al final. Si no lo hace:
```bash
cp /tmp/dcss-build-*/crawl-ref/source/crawl ~/proyectos/dcss-squashfs/squashfs-root/usr/bin/crawl
```

### 4. Traducciones no se sincronizan
**Problema**: `translations/ui/es/` y `dat/ui/es/` pueden desincronizarse.

**Solución**: Después de editar traducciones:
```bash
cp translations/ui/es/*.txt dat/ui/es/
cp translations/ui/es/*.txt ~/proyectos/dcss-squashfs/squashfs-root/usr/dat/ui/es/
```

---

## 📊 ESTADÍSTICAS ACTUALES

| Componente | Cobertura | Estado |
|------------|-----------|--------|
| UI menús/estático | 100% | ✅ Completo |
| Format strings combate | 95% (716/749) | ✅ 33 son debug interno |
| Strings importantes de juego | 100% | ✅ 16 añadidos recientemente |
| Nombres (species/jobs) | 100% | ✅ Completo |
| Descripciones | 100% | ✅ Completo |
| Base de datos | 100% | ✅ Completo |
| **Total** | **99%** | ✅ **0 errores** |

**Archivos de traducción**:
- `combat.txt`: 907 líneas (716 format strings con %s)
- `misc.txt`: ~1720 líneas (incluye 16 strings importantes añadidos)
- `commands.txt`: 295 líneas
- `inventory.txt`: 206 líneas
- `ability.txt`: 283 líneas
- `religion.txt`: 328 líneas
- `skills.txt`: 336 líneas
- `status.txt`: 180 líneas
- `menu.txt`: 77 líneas
- `names.txt`: 121 líneas

**Strings restantes sin traducir**: 72 de 840 totales en mprf()
- 56 son debug/interno (no visibles para jugadores)
- 16 son strings con formato especial o incompletos

---

## 🐍 MEJORAS DE CALIDAD PYTHON (julio 2026)

Se aplicaron 3 lotes de mejoras siguiendo los skills actualizados de Python:

### Lote 1: Type hints, validación y docstrings
**Commits**: `d442918`
**Scripts mejorados**: verify.py, translate_batch.py, bot_qa.py, fix_message_mprf.py, extract_entries.py

**Mejoras aplicadas**:
- ✅ Type hints en todas las APIs públicas (`str | None` en vez de `Optional[str]`)
- ✅ Validación temprana de inputs (fail fast)
- ✅ Docstrings estilo Google en todas las funciones
- ✅ Uso de `Path` en lugar de strings para rutas
- ✅ Sintaxis moderna Python 3.10+

### Lote 2: Dividir funciones largas
**Commits**: `b1d495d`
**Scripts mejorados**: verify.py, translate_batch.py, bot_qa.py, extract_entries.py

**Funciones divididas**:
- `verify.py`: `check_textual_problems` (104→60 líneas)
  - Extraído `_count_pattern_in_dir` y `_check_pattern_across_dirs`
  - Funciones de filtrado como callables (`will_filter`, `usted_filter`)
  
- `translate_batch.py`: `translate_batch` (118→70 líneas)
  - Extraído `_determine_entries_to_translate`
  - Extraído `_translate_single_entry`
  - Extraído `_rebuild_final_entries`
  
- `bot_qa.py`: `main` (104→50 líneas)
  - Extraído `_init_tmux_session`
  - Extraído `_process_state` (state machine)
  - Extraído `_generate_report`
  
- `extract_entries.py`: `main` (106→40 líneas)
  - Extraído `_parse_arguments`
  - Extraído `_process_single_file`
  - Extraído `_generate_pending_file`

**Principios aplicados**:
- ✅ Single Responsibility Principle (SRP)
- ✅ Funciones <50 líneas
- ✅ Nombres descriptivos

### Lote 3: Mejorar manejo de errores
**Commits**: `9fbac75`
**Scripts mejorados**: verify.py, translate_batch.py, bot_qa.py, extract_entries.py

**Mejoras aplicadas**:
- **translate_batch.py**:
  - `translate_text`: captura `TimeoutError`, valida respuesta vacía, mensajes con contexto
  - `parse_entries`: captura `IOError` con contexto
  - `write_entries`: captura `IOError` con contexto

- **bot_qa.py**:
  - `cap`: captura `FileNotFoundError` y `TimeoutExpired`, valida returncode
  - `send`: captura `FileNotFoundError`, valida returncode
  - `save`: captura `IOError` con contexto

- **extract_entries.py**:
  - `parse_entries`: captura `IOError` con contexto

- **verify.py**:
  - `check_commands_txt`, `check_menu_txt`, `check_names_txt`, `check_descript_files`: capturan `IOError`

**Principios aplicados**:
- ✅ Fail fast con validación temprana
- ✅ Excepciones específicas (`IOError`, `TimeoutError`, `FileNotFoundError`)
- ✅ Mensajes de error con contexto para debugging
- ✅ Encadenamiento de excepciones con `from e`
- ✅ Inicialización de variables antes de try blocks

---

## 🎯 PRÓXIMOS PASOS (si se quiere continuar)

### Opción A: Traducir strings de debug restantes (72 casos)
**Tiempo estimado**: 2-3 horas
**Impacto**: Bajo (56 son debug interno, 16 son formato especial)
**Cómo**: Ver sección "QUÉ SE PUEDE MEJORAR" arriba
**Nota**: Los strings importantes de juego ya fueron traducidos recientemente

### Opción B: Mejorar calidad de traducciones
**Tiempo estimado**: Variable
**Impacto**: Medio
**Cómo**: Revisar manualmente las traducciones automáticas, buscar inglés mezclado, corregir "usted" → "tú", "Su" → "Tu"

### Opción C: Traducir nombres de especies
**Tiempo estimado**: 30 minutos
**Impacto**: Muy bajo
**Cómo**: Editar `translations/ui/es/names.txt`

### Opción D: Nada — proyecto completado
**Estado**: ✅ Listo para usar y distribuir
**Recomendación**: Dejar reposar, solo mantener si se reportan bugs

---

## 📝 NOTAS IMPORTANTES

1. **Idioma**: Español de España exclusivamente (nada de modismos latinoamericanos ni argentinos)
2. **Tuteo**: "tú", nunca "usted"
3. **Nombres de monstruo**: Se muestran en inglés (el juego los genera así, no se traducen)
4. **Placeholders**: Proteger SIEMPRE `$cmd[...]`, `$item[...]`, `<tags>`, `@...@`, `%%%%`, `%s`, `%d`, `%f`
5. **Claves de traducción**: Deben coincidir EXACTAMENTE con las cadenas del código (espacios incluidos)
6. **Recompilación**: Los `.txt` se cargan en runtime (no necesitan recompilación), solo los cambios C++ necesitan recompilar
7. **Compilación remota**: Se hace en desktop remoto (ricard@100.85.246.74) via Tailscale
8. **verify.py**: Debe dar 0 errores antes de declarar "listo"

---

## 🔗 ENLACES ÚTILES

- **Repositorio**: https://github.com/Ricard1974/dcss-es (público)
- **DCSS upstream**: https://github.com/crawl/crawl (rama 0.34.1)
- **Documentación DCSS**: https://crawl.develz.org/wiki/
- **Comunidad DCSS**: https://crawl.develz.org/tavern/

---

**Última actualización**: 2026-07-02
**Estado**: ✅ Proyecto completado y estable
**Calidad Python**: ✅ 3 lotes de mejoras aplicados (type hints, SRP, manejo de errores)
**Traducciones**: ✅ 99% cobertura, 16 strings importantes añadidos, 0 errores
