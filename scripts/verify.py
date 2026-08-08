#!/usr/bin/env python3
"""
VERIFICACIÓN POST-BUILD DCSS-es
Ejecutar después de compilar o actualizar traducciones.
Detecta errores comunes ANTES de declarar que está listo.
"""

import os
import re
from collections.abc import Callable
from pathlib import Path

# Paths configurables via variables de entorno
ROOT = Path(os.environ.get("DCSS_ROOT", "/home/ricard/proyectos/dcss-es"))
SQ = Path(
    os.environ.get(
        "DCSS_SQUASHFS", "/home/ricard/proyectos/dcss-squashfs/squashfs-root/usr"
    )
)
UI_SRC = ROOT / "translations/ui/es"
UI_DEST = ROOT / "dat/ui/es"
UI_SQ = SQ / "dat/ui/es"
DS_SRC = ROOT / "translations/descript/es"
DS_ORIG = ROOT / "dat/descript"
DS_SQ = SQ / "dat/descript/es"
DB_SQ = SQ / "dat/database/es"

errors: list[str] = []
warnings: list[str] = []


def e(msg: str) -> None:
    """Añade un error a la lista de errores."""
    errors.append(f"  ❌ {msg}")


def w(msg: str) -> None:
    """Añade un warning a la lista de warnings."""
    warnings.append(f"  ⚠️  {msg}")


def check_binary() -> None:
    """Verifica que el binario existe y tiene tamaño razonable."""
    bin_path = SQ / "bin/crawl"
    if not bin_path.exists():
        e("Binario no encontrado")
        return

    sz = bin_path.stat().st_size
    if sz > 10_000_000:
        print(f"  ✅ Tamaño: {sz / 1e6:.0f}MB")
    else:
        e(f"Binario demasiado pequeño: {sz / 1e6:.0f}MB")


def check_ui_files() -> None:
    """Verifica que los archivos UI existen en todas las ubicaciones."""
    ui_files = [
        "ability.txt",
        "combat.txt",
        "commands.txt",
        "inventory.txt",
        "menu.txt",
        "misc.txt",
        "names.txt",
        "religion.txt",
        "skills.txt",
        "status.txt",
    ]

    all_ok = True
    for f in ui_files:
        for d, lbl in [(UI_SRC, "src"), (UI_DEST, "dat"), (UI_SQ, "sq")]:
            p = d / f
            if not p.exists():
                e(f"{f}: NO EXISTE en {lbl}")
                all_ok = False

    if all_ok:
        print("  ✅ 10 archivos en todas las ubicaciones")


def check_commands_txt() -> None:
    """Verifica que commands.txt tiene las secciones de ayuda correctas."""
    cmd = UI_SQ / "commands.txt"
    if not cmd.exists():
        e("commands.txt no encontrado")
        return

    try:
        content = cmd.read_text()
    except IOError as ex:
        e(f"Error al leer commands.txt: {ex}")
        return

    sections = [
        "<h>Movimiento:",
        "<h>Descanso:",
        "<h>Movimiento extendido:",
        "<h>Guardar y salir:",
        "<h>Información del personaje:",
        "<h>Interacción con la mazmorra:",
    ]
    n = sum(1 for s in sections if s in content)
    print(f"  {'✅' if n == 6 else '❌'} {n}/6 secciones de ayuda")


def check_menu_txt() -> None:
    """Verifica que menu.txt tiene términos clave."""
    men = UI_SQ / "menu.txt"
    if not men.exists():
        e("menu.txt no encontrado")
        return

    try:
        content = men.read_text()
    except IOError as ex:
        e(f"Error al leer menu.txt: {ex}")
        return

    for term in ["Raza recomendada", "Ayuda"]:
        if term not in content:
            e(f"Falta '{term}' en menu.txt")
    print("  ✅ Términos clave presentes")


def check_names_txt() -> None:
    """Verifica que names.txt tiene especies y clases."""
    nam = UI_SQ / "names.txt"
    if not nam.exists():
        e("names.txt no encontrado")
        return

    try:
        content = nam.read_text()
    except IOError as ex:
        e(f"Error al leer names.txt: {ex}")
        return

    missing = [t for t in ["Humano", "Guerrero"] if t not in content]
    if missing:
        e(f"Faltan en names.txt: {missing}")
    else:
        print("  ✅ Especies y clases presentes")


def check_descript_files() -> None:
    """Verifica estructura de archivos descript."""
    if not DS_SRC.exists():
        e("Directorio descript no encontrado")
        return

    files = [f for f in DS_SRC.iterdir() if f.suffix == ".txt"]
    print(f"  {'✅' if len(files) == 23 else '❌'} {len(files)} archivos")

    for f in files:
        sp = DS_SRC / f.name
        op = DS_ORIG / f.name
        if not op.exists():
            continue

        try:
            tr = sp.read_text()
            or_ = op.read_text()
        except IOError as ex:
            w(f"Error al leer {f.name}: {ex}")
            continue
        te = tr.count("%%%%")
        oe = or_.count("%%%%")
        if te != oe:
            w(f"{f.name}: %%%% {te} vs {oe}")


def check_database_files() -> None:
    """Verifica que existen los archivos de base de datos."""
    if not DB_SQ.exists():
        e("Directorio database no encontrado")
        return

    files = [f for f in DB_SQ.iterdir() if f.suffix == ".txt"]
    print(f"  {'✅' if len(files) == 23 else '❌'} {len(files)} archivos")


def _count_pattern_in_dir(
    directory: Path, pattern: str, filter_fn: Callable | None = None
) -> int:
    """Cuenta ocurrencias de un patrón en archivos .txt de un directorio.

    Args:
        directory: Directorio a buscar.
        pattern: Patrón regex a buscar.
        filter_fn: Función opcional que recibe (content, match) y devuelve True si se cuenta.

    Returns:
        Número total de ocurrencias encontradas.
    """
    if not directory.exists():
        return 0

    count = 0
    for f in directory.iterdir():
        if f.suffix != ".txt":
            continue
        content = f.read_text()
        for match in re.finditer(pattern, content):
            if filter_fn is None or filter_fn(content, match):
                count += 1
    return count


def _check_pattern_across_dirs(
    pattern: str,
    problem_name: str,
    filter_fn: Callable | None = None,
) -> None:
    """Verifica un patrón en UI, Descript y Database.

    Args:
        pattern: Patrón regex a buscar.
        problem_name: Nombre del problema para el mensaje.
        filter_fn: Función opcional de filtrado.
    """
    for label, d in [("UI", UI_SQ), ("Descript", DS_SQ), ("Database", DB_SQ)]:
        count = _count_pattern_in_dir(d, pattern, filter_fn)
        if count > 0:
            e(f"{label}: {count} {problem_name}")
        else:
            print(f"  ✅ {label}: 0 {problem_name}")


def check_textual_problems() -> None:
    """Verifica problemas textuales: $cmd rotos, Will, usted, §, fideos."""
    print("\n8. PROBLEMAS TEXTUALES")

    # $cmd rotos
    _check_pattern_across_dirs(r"\$cmd\[CMD [A-Z]", "$cmd rotos")

    # Will (con filtrado especial)
    def will_filter(content: str, match: re.Match) -> bool:
        """Filtra 'Will' que son nombres de stat o diálogo."""
        ctx = content[match.start() : match.start() + 10]
        if ctx.startswith(("Will++", "Will/", "Will+", "Willpower")):
            return False
        line = content[max(0, match.start() - 20) : match.start() + 20]
        if "status" in line or "power" in line.lower():
            return False
        lc = content[max(0, match.start() - 5) : match.start() + 20]
        dialog_patterns = [
            '"Will you',
            '"Will I',
            "Will you be",
            "Will it",
            "Free Will",
            "'Will",
            "Will you forgive",
            "Will you?",
        ]
        return not any(x in lc for x in dialog_patterns)

    _check_pattern_across_dirs(
        r"\bWill\b", "Will sueltos (no nombres de stat)", will_filter
    )

    # usted (con filtrado de código Lua)
    def usted_filter(content: str, match: re.Match) -> bool:
        """Filtra 'usted' que es código Lua."""
        return not (
            match.start() + 5 < len(content) and content[match.start() + 5] in ".()"
        )

    _check_pattern_across_dirs(r"\busted\b", "'usted' sueltos", usted_filter)

    # § y AG
    for label, d in [("UI", UI_SQ), ("Descript", DS_SQ), ("Database", DB_SQ)]:
        if not d.exists():
            continue
        s = sum(
            f.read_text(errors="ignore").count("§")
            for f in d.iterdir()
            if f.suffix == ".txt"
        )
        print(f"  {'✅' if s == 0 else '❌'} {label}: §={s}")

    # fideos
    _check_pattern_across_dirs(r"fideos", "'fideos'")


def check_sync() -> None:
    """Verifica sincronización entre translations/ y dat/."""
    print("\n9. SINCRONIZACIÓN")

    ui_files = [
        "ability.txt",
        "combat.txt",
        "commands.txt",
        "inventory.txt",
        "menu.txt",
        "misc.txt",
        "names.txt",
        "religion.txt",
        "skills.txt",
        "status.txt",
    ]

    desync = 0
    for f in ui_files:
        s = UI_SRC / f
        d = UI_DEST / f
        if s.exists() and d.exists():
            if abs(s.stat().st_size - d.stat().st_size) > 100:
                e(f"{f}: translations/ vs dat/ diferente tamaño")
                desync += 1

    if desync == 0:
        print("  ✅ UI sync OK")


def print_summary() -> None:
    """Imprime el resumen final de errores y warnings."""
    print("\n" + "=" * 60)
    if errors:
        print(f"❌ {len(errors)} ERROR{(len(errors) > 1) * 'ES'}:")
        for er in errors:
            print(er)
    else:
        print("🎉 0 ERRORES")

    if warnings:
        print(f"\n⚠️  {len(warnings)} AVISO{(len(warnings) > 1) * 'S'}:")
        for wa in warnings:
            print(wa)

    ec = "❌ HAY ERRORES - REVISAR" if errors else "✅ TODO CORRECTO"
    print(f"\n{ec} - No declarar 'listo' hasta que errores=0")


def main() -> None:
    """Función principal de verificación."""
    print("=" * 60)
    print("VERIFICACIÓN POST-BUILD DCSS-es")
    print("=" * 60)

    print("\n1. BINARIO")
    check_binary()

    print("\n2. ARCHIVOS UI")
    check_ui_files()

    print("\n3. COMMANDS.TXT (ayuda de teclas)")
    check_commands_txt()

    print("\n4. MENU.TXT (creación de personaje)")
    check_menu_txt()

    print("\n5. NAMES.TXT (especies, clases)")
    check_names_txt()

    print("\n6. DESCRIPT (23 archivos)")
    check_descript_files()

    print("\n7. DATABASE (23 archivos)")
    check_database_files()

    check_textual_problems()
    check_sync()
    print_summary()


if __name__ == "__main__":
    main()
