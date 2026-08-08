#!/usr/bin/env python3
"""
Bot QA v6 - Rastrea estado en lugar de detectar pantalla.

Automatiza la interacción con el juego DCSS para detectar texto en inglés.
"""

import subprocess
import re
import time
import os
import random
from pathlib import Path

TMUX = "dcss-bot"
CAP_DIR = Path("capturas")
CAP_DIR.mkdir(exist_ok=True)

STATE = "init"  # init → menu → name → species → game → death
_menuidx = 0
_english: set[str] = set()


def cap() -> str:
    """Captura el contenido actual del panel de tmux.

    Returns:
        Contenido del panel como string.

    Raises:
        subprocess.TimeoutExpired: Si tmux no responde en 5 segundos.
        RuntimeError: Si tmux no está disponible o la sesión no existe.
    """
    try:
        r = subprocess.run(
            ["tmux", "capture-pane", "-p", "-t", TMUX],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if r.returncode != 0:
            raise RuntimeError(f"tmux capture-pane falló: {r.stderr}")
        return r.stdout
    except FileNotFoundError as e:
        raise RuntimeError("tmux no está instalado o no está en PATH") from e
    except subprocess.TimeoutExpired as e:
        raise RuntimeError(f"tmux no respondió en 5 segundos") from e


def send(k: str) -> None:
    """Envía una tecla o comando a la sesión de tmux.

    Args:
        k: Tecla o comando a enviar.

    Raises:
        ValueError: Si k está vacío.
        RuntimeError: Si tmux no está disponible o la sesión no existe.
    """
    if not k:
        raise ValueError("k is required")
    try:
        r = subprocess.run(["tmux", "send-keys", "-t", TMUX, k], capture_output=True)
        if r.returncode != 0:
            raise RuntimeError(f"tmux send-keys falló: {r.stderr}")
    except FileNotFoundError as e:
        raise RuntimeError("tmux no está instalado o no está en PATH") from e


def save(t: str, nombre: str = "") -> Path:
    """Guarda una captura de pantalla en un archivo.

    Args:
        t: Texto de la captura.
        nombre: Nombre opcional para el archivo.

    Returns:
        Path al archivo guardado.

    Raises:
        ValueError: Si t está vacío.
        IOError: Si hay error al escribir el archivo.
    """
    if not t:
        raise ValueError("t is required")

    p = None
    try:
        n = len(
            [
                f
                for f in CAP_DIR.iterdir()
                if f.suffix == ".txt" and not f.name.startswith("english")
            ]
        )
        p = CAP_DIR / (f"{nombre}_{n:04d}.txt" if nombre else f"cap_{n:04d}.txt")
        p.write_text(t)
        return p
    except IOError as e:
        path_str = str(p) if p else "unknown"
        raise IOError(f"Error al guardar captura en {path_str}: {e}") from e


def find_english(text: str) -> set[str]:
    """Detecta líneas que probablemente están en inglés.

    Usa heurísticas basadas en palabras comunes en inglés y caracteres españoles.

    Args:
        text: Texto a analizar.

    Returns:
        Conjunto de líneas detectadas como inglés.
    """
    r: set[str] = set()
    for line in text.split("\n"):
        s = line.strip()
        if not s:
            continue
        score = 0
        if re.search(r"\b(The|You|Your)\s", s):
            score += 1
        if re.search(r"\bFound\b", s):
            score += 1
        if re.search(r"[áéíóúñ]", s):
            score -= 2
        if score >= 1:
            r.add(s)
    return r


MENUS = [
    ("?", "ayuda_principal", 2),
    ("e", "ayuda_explore", 1),
    ("1", "ayuda_especies", 1),
    ("2", "ayuda_clases", 1),
    ("3", "ayuda_habilidades", 1),
    ("4", "ayuda_teclas", 1),
    ("Escape", None, 0),
    ("m", "skills", 2),
    ("Escape", None, 0),
    ("i", "inventario", 2),
    ("Escape", None, 0),
    ("%", "aptitudes", 2),
    ("Escape", None, 0),
    ("@", "status", 2),
    ("Escape", None, 0),
    ("A", "habilidades", 2),
    ("Escape", None, 0),
    ("z", "hechizos", 2),
    ("Escape", None, 0),
    ("M", "biblioteca", 2),
    ("Escape", None, 0),
    ("^", "religion", 2),
    ("Escape", None, 0),
    ("\\\\", "conocimiento", 2),
    ("Escape", None, 0),
    ("}", "runas", 2),
    ("Escape", None, 0),
    ("[", "armadura", 2),
    ("Escape", None, 0),
    ('"', "joyas", 2),
    ("Escape", None, 0),
    ("$", "oro", 2),
    ("Escape", None, 0),
    ("E", "experiencia", 2),
    ("Escape", None, 0),
]


def do(action: str, delay: float = 0.3) -> None:
    """Ejecuta una acción en el juego.

    Args:
        action: Acción a ejecutar (tecla, comando especial, o "delay:N").
        delay: Segundos a esperar después de la acción.

    Raises:
        ValueError: Si action está vacío.
    """
    if not action:
        raise ValueError("action is required")

    if action.startswith("delay:"):
        time.sleep(int(action.split(":")[1]))
    elif action == "escape":
        send("Escape")
    elif action in (
        "enter",
        "explore",
        "fight",
        "help",
        "skills",
        "inventory",
        "aptitudes",
        "religion",
        "status",
        "abilities",
        "down",
    ):
        send(
            {
                "enter": "Enter",
                "explore": "o",
                "fight": "Tab",
                "help": "?",
                "skills": "m",
                "inventory": "i",
                "aptitudes": "%",
                "religion": "^",
                "status": "@",
                "abilities": "A",
                "down": ">",
            }[action]
        )
    else:
        send(action)
    time.sleep(delay)


def cycle_menus() -> None:
    """Recorre los menús del juego capturando texto."""
    global _menuidx, _english
    if _menuidx >= len(MENUS):
        _menuidx = 0
        for _ in range(15):
            do(random.choice(["h", "j", "k", "l", "o"]), 0.3)
        do(">", 1)
        return

    action = MENUS[_menuidx]
    key, name, delay = action
    _menuidx += 1

    if name:
        do(key, delay)
        t = cap()
        save(t, name)
        _english |= find_english(t)
    elif key == "Escape":
        do("escape", 0.3)
    else:
        do(key, 0.5)


def _init_tmux_session() -> None:
    """Inicializa la sesión tmux y lanza el juego."""
    subprocess.run(["tmux", "kill-session", "-t", TMUX], capture_output=True)
    time.sleep(0.5)
    subprocess.run(
        ["tmux", "new-session", "-d", "-s", TMUX, "-x", "80", "-y", "30"],
        capture_output=True,
    )
    time.sleep(0.5)

    script = Path("/tmp/run_crawl.sh")
    script.write_text(
        "#!/bin/bash\ncd ~/proyectos/dcss-squashfs/squashfs-root/usr\nexec ./bin/crawl -rc ~/.crawl/init.txt\n"
    )
    script.chmod(0o755)

    send(f"bash {script}")
    send("Enter")
    print("🔄 Iniciando...")
    time.sleep(3)


def _process_state(paso: int, t: str, stuck: int) -> tuple[int, int]:
    """Procesa la máquina de estados del bot.

    Args:
        paso: Número de paso actual.
        t: Texto capturado de la pantalla.
        stuck: Contador de pasos atascado.

    Returns:
        Tupla de (nuevo_stuck, nuevo_menuidx).
    """
    global STATE, _menuidx

    # State machine
    if STATE == "init":
        STATE = "name"

    elif STATE == "name":
        do("Bot" + str(random.randint(100, 999)), 0.3)
        do("enter", 0.5)
        STATE = "menu"

    elif STATE == "menu":
        do("enter", 0.5)
        STATE = "species"

    elif STATE == "species":
        do(random.choice("abcdefghijklmnopqrstuvwxyz"), 0.5)
        STATE = "game"

    elif STATE == "game":
        # Check if dead
        if "You die" in t or "Has muerto" in t:
            STATE = "death"
            return stuck, _menuidx

        # Check for enemy messages to fight
        if re.search(r"(hits|misses|bites|wounded|is nearby|está cerca)", t, re.I):
            do("fight", 0.3)
            return stuck, _menuidx

        cycle_menus()

    elif STATE == "death":
        do("enter", 1)
        do("enter", 2)
        STATE = "menu"
        _menuidx = 0

    # Check if stuck
    if stuck > 50:
        print("⚠️ Reinicio...")
        do("Q", 1)
        do("y", 2)
        STATE = "menu"
        stuck = 0
        _menuidx = 0

    return stuck, _menuidx


def _generate_report() -> None:
    """Genera el reporte de strings en inglés detectados."""
    print(f"\n✅ {len(_english)} strings en inglés.")
    rpt = CAP_DIR / "english_report.txt"
    rpt.write_text("\n".join(sorted(_english)) + "\n")
    print(f"Reporte: {rpt}")


def main() -> None:
    """Función principal del bot QA.

    Inicia una sesión de tmux, lanza el juego, y recorre menús
    detectando texto en inglés.
    """
    global STATE, _menuidx, _english

    print("=" * 50)
    print("BOT QA v6")
    print("=" * 50)

    _init_tmux_session()

    paso = 0
    stuck = 0
    last = ""

    while paso < 500:
        paso += 1
        t = cap()

        if not t or t.strip() == last.strip():
            stuck += 1
        else:
            stuck = 0
        last = t

        if paso % 3 == 0:
            save(t)
            _english |= find_english(t)

        if paso % 5 == 1:
            print(f"\n[{paso}] {STATE} en={len(_english)} stuck={stuck}")
            for line in t.split("\n")[-3:]:
                if line.strip():
                    print(f"  {line.strip()[:100]}")

        stuck, _menuidx = _process_state(paso, t, stuck)

    _generate_report()


if __name__ == "__main__":
    main()
