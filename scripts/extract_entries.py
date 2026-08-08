#!/usr/bin/env python3
"""
Extrae entradas sin traducir: compara upstream/ (inglés) con
translations/ (español) y muestra las que faltan.

Uso: python3 scripts/extract_entries.py [--file FILENAME] [--missing] [--output DIR]
"""

import argparse
import re
import sys
from pathlib import Path

PROJECT = Path(__file__).parent.parent
UPSTREAM_DESCRIPT = PROJECT / "upstream" / "descript"
UPSTREAM_DATABASE = PROJECT / "upstream" / "database"
TRANS_DESCRIPT = PROJECT / "translations" / "descript" / "es"
TRANS_DATABASE = PROJECT / "translations" / "database" / "es"


def parse_entries(filepath: Path) -> list[tuple[str, str]]:
    """Parsea un archivo de texto de DCSS.

    Args:
        filepath: Ruta al archivo a parsear.

    Returns:
        Lista de tuplas (clave, valor) por cada entrada %%%%.

    Raises:
        ValueError: Si filepath es None.
        IOError: Si hay error al leer el archivo.
    """
    if not filepath:
        raise ValueError("filepath is required")

    entries: list[tuple[str, str]] = []
    if not filepath.exists():
        return entries

    try:
        content = filepath.read_text(encoding="utf-8")
    except IOError as e:
        raise IOError(f"Error al leer {filepath}: {e}") from e

    blocks = re.split(r"\n?%%%%\s*\n?", content)
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        # Saltar comentarios (líneas que empiezan con #)
        if block.startswith("#"):
            continue
        lines = block.split("\n", 1)
        key = lines[0].strip()
        value = lines[1].strip() if len(lines) > 1 else ""
        if key:
            entries.append((key, value))

    return entries


def get_entry_keys(filepath: Path) -> set[str]:
    """Obtiene solo las claves de un archivo de entradas.

    Args:
        filepath: Ruta al archivo.

    Returns:
        Conjunto de claves únicas.
    """
    return {key for key, _ in parse_entries(filepath)}


def find_missing(upstream_file: Path, trans_file: Path) -> list[str]:
    """Encuentra entradas presentes en upstream pero no en traducción.

    Args:
        upstream_file: Ruta al archivo upstream (inglés).
        trans_file: Ruta al archivo de traducción (español).

    Returns:
        Lista ordenada de claves que faltan en la traducción.
    """
    en_keys = get_entry_keys(upstream_file)
    es_keys = get_entry_keys(trans_file)
    return sorted(en_keys - es_keys)


def _parse_arguments() -> argparse.Namespace:
    """Parsea los argumentos de línea de comandos.

    Returns:
        Argumentos parseados.
    """
    parser = argparse.ArgumentParser(description="Extrae entradas sin traducir")
    parser.add_argument("--file", "-f", help="Archivo específico (sin ruta)")
    parser.add_argument(
        "--missing",
        action="store_true",
        help="Solo mostrar entradas que faltan (por defecto)",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Mostrar todas las entradas (traducidas y sin traducir)",
    )
    parser.add_argument(
        "--output", "-o", help="Directorio de salida para archivos pendientes"
    )
    parser.add_argument(
        "--section",
        choices=["descript", "database"],
        default="descript",
        help="Sección a analizar (descript o database)",
    )
    return parser.parse_args()


def _process_single_file(
    upstream_file: Path,
    trans_file: Path,
    args: argparse.Namespace,
) -> int:
    """Procesa un solo archivo upstream y muestra resultados.

    Args:
        upstream_file: Archivo upstream (inglés).
        trans_file: Archivo de traducción (español).
        args: Argumentos de línea de comandos.

    Returns:
        Número de entradas faltantes.
    """
    if not upstream_file.exists():
        print(f"⚠️  {upstream_file.name} no existe en upstream")
        return 0

    en_entries = parse_entries(upstream_file)
    es_entries = parse_entries(trans_file)
    es_keys = {k for k, _ in es_entries}

    en_count = len(en_entries)
    es_count = len(es_entries)
    missing = find_missing(upstream_file, trans_file)

    print(
        f"\n📄 {upstream_file.name}: {es_count}/{en_count} entradas traducidas "
        f"({es_count * 100 // en_count if en_count else 0}%)"
    )

    if args.all:
        # Mostrar todas las entradas EN con su estado
        for key, value in en_entries:
            if key in es_keys:
                print(f"  ✅ {key}")
            else:
                print(f"  ⬜ {key}")
    elif missing:
        print(f"  Faltan {len(missing)} entradas:")
        for key in missing[:20]:  # Mostrar max 20
            # Buscar el valor EN para contexto
            for ek, ev in en_entries:
                if ek == key:
                    preview = ev[:80].replace("\n", " ")
                    print(f"    ⬜ {key}")
                    print(f"       → {preview}...")
                    break
        if len(missing) > 20:
            print(f"    ... y {len(missing) - 20} más")
    else:
        print("  ✅ ¡Completo!")

    # Generar archivo pendiente si se solicita
    if args.output and missing:
        _generate_pending_file(upstream_file, en_entries, missing, Path(args.output))

    return len(missing)


def _generate_pending_file(
    upstream_file: Path,
    en_entries: list[tuple[str, str]],
    missing: list[str],
    out_dir: Path,
) -> None:
    """Genera un archivo con las entradas pendientes de traducir.

    Args:
        upstream_file: Archivo upstream original.
        en_entries: Todas las entradas del upstream.
        missing: Lista de claves faltantes.
        out_dir: Directorio de salida.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"pending_{upstream_file.name}"

    en_map = {k: v for k, v in en_entries}
    with out_file.open("w", encoding="utf-8") as f:
        for key in missing:
            f.write("%%%%\n")
            f.write(f"{key}\n\n")
            f.write(f"{en_map.get(key, '')}\n\n")

    print(f"  📝 Pendientes guardados en: {out_file}")


def main() -> None:
    """Función principal que extrae y muestra entradas sin traducir.

    Raises:
        SystemExit: Si no se encuentra el directorio upstream/.
    """
    args = _parse_arguments()

    if args.section == "descript":
        upstream_dir = UPSTREAM_DESCRIPT
        trans_dir = TRANS_DESCRIPT
    else:
        upstream_dir = UPSTREAM_DATABASE
        trans_dir = TRANS_DATABASE

    if not upstream_dir.exists():
        print("Error: No se encuentra upstream/. Ejecuta: scripts/update_upstream.py")
        sys.exit(1)

    if args.file:
        files_to_check = [upstream_dir / args.file]
    else:
        files_to_check = sorted(upstream_dir.glob("*.txt"))

    total_missing = 0

    for upstream_file in files_to_check:
        trans_file = trans_dir / upstream_file.name
        total_missing += _process_single_file(upstream_file, trans_file, args)

    print(f"\n{'=' * 50}")
    print(f"Total entradas sin traducir: {total_missing}")
    print(f"{'=' * 50}")


if __name__ == "__main__":
    main()
