# Changelog

## [1.2.0] - 2026-07-02

### Mejoras de calidad Python
- **Lote 1**: Type hints, validación y docstrings en 5 scripts
- **Lote 2**: Dividir funciones largas (SRP) en 4 scripts
- **Lote 3**: Mejorar manejo de errores en 4 scripts
- Actualizado HANDOFF.md con documentación de mejoras Python

### Traducciones adicionales
- Añadidos 16 strings importantes de juego a misc.txt:
  - Mensajes de Zot, runas, negociación, terreno
  - Mensajes de objetos especiales (flux bauble, black torch)
  - Mensajes de habilidades y poderes
- Corregidas traducciones con "Su" → "Tu" (tuteo)
- Eliminadas líneas duplicadas
- Cobertura final: 99% (72 strings restantes son debug/interno)

## [1.1.0] - 2026-07-02

### Revisión de calidad
- 40 problemas de calidad corregidos:
  - 5 casos de "usted" → "tú" (tuteo)
  - 8 casos de inglés mezclado (the ball python → la pitón, etc.)
  - 1 texto corrupto (habilidadll → habilidad)
  - 15 verbos de ataque traducidos (batter→aporrear, eviscerate→destripar, etc.)
  - 5 textos de UI (Block 1→Bloque 1, Stone Soup→Sopa de Piedra)
  - 5 mensajes importantes (runas de Zot, niveles de experiencia)
  - 1 mensaje de objeto (glowing blue amulet)
- Sincronización translations/ ↔ dat/ ↔ squashfs
- verify.py: 0 errores

### Documentación
- Creado HANDOFF.md: guía para retomar el proyecto
- Actualizado AI_CONTEXT.md con estado actual
- Optimizado SEO del repo (9 topics, descripción, homepage)

## [1.0.0] - 2026-06-24

### Añadido
- Traducción completa de UI (10 archivos): menús, comandos, estado, nombres, combate
- 716 format strings con `%s` traducidos (95% de cobertura)
- Hook en `do_message_print()` para traducir format strings antes de formatear
- Corrección del filtro en `translation.cc` que descartaba claves con `%s`
- 23 archivos de descripciones (descript) traducidos
- 23 archivos de base de datos (database) traducidos
- Parches C++ (~12) para puntos de salida de traducción
- Script de compilación automatizada (`build_con_traducciones.sh`)
- Bot de prueba QA (`bot_qa.py`)
- Verificador post-build (`verify.py`) con 0 errores

### Corregido
- Bug: filtro `line[0] == '%'` descartaba todas las claves que empezaban con `%`
- Bug: hook en `_mpr()` traducía después de formatear, inútil para strings con `%s`
- 6 casos de "usted" reemplazados por "tú" (tuteo)

### Notas
- Proyecto: https://github.com/Ricard1974/dcss-es
- Basado en DCSS v0.34.1 (crawl/crawl)
- Licencia: GPLv2+
