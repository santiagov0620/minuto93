#!/usr/bin/env python3
"""
Update calendario_viral_mundial_2026_v6.html replacing blank B/C/D slots for a given date.

Usage:
    python3 update_calendar.py <YYYY-MM-DD> <posts.json>

posts.json format:
    {
        "B": {"t":"B","fmt":"...","hook":"...","src":"...","cap":"...","cta":"...","tool":"...","live":true,"copy":true,"mon":false},
        "C": {"t":"C","fmt":"...","hook":"...","src":"...","cap":"...","cta":"...","tool":"...","live":true,"copy":false,"mon":false},
        "D": {"t":"D","fmt":"...","hook":"...","src":"...","cap":"...","cta":"...","tool":"...","live":true,"copy":false,"mon":false}
    }
"""

import sys
import json
import re
from pathlib import Path

CALENDAR_FILE = Path(__file__).parent / "calendario_viral_mundial_2026_v6.html"
FIELD_ORDER = ["t", "fmt", "hook", "src", "cap", "cta", "tool", "live", "copy", "mon"]


def dict_to_js(d):
    """Convert a Python dict to a JS object literal (single-quoted strings, bare keys)."""
    parts = []
    for key in FIELD_ORDER:
        if key not in d:
            continue
        val = d[key]
        if isinstance(val, bool):
            parts.append(f"{key}:{str(val).lower()}")
        elif isinstance(val, str):
            escaped = val.replace("\\", "\\\\").replace("'", "\\'")
            parts.append(f"{key}:'{escaped}'")
        else:
            parts.append(f"{key}:{val}")
    return "{" + ",".join(parts) + "}"


def update_calendar(date_iso, posts):
    """
    Replace blank B/C/D slots for date_iso in the HTML file.
    Returns (success: bool, message: str).
    """
    if not CALENDAR_FILE.exists():
        return False, f"Archivo no encontrado: {CALENDAR_FILE}"

    content = CALENDAR_FILE.read_text(encoding="utf-8")
    lines = content.split("\n")

    target_pattern = f"iso:'{date_iso}'"
    date_found = False
    in_target = False
    replaced = {"B": False, "C": False, "D": False}
    result = []

    for line in lines:
        if target_pattern in line:
            date_found = True
            in_target = True

        if in_target and not all(replaced.values()):
            matched = False
            for slot in ("B", "C", "D"):
                if not replaced[slot] and f"{{t:'{slot}',blank:true," in line:
                    indent = len(line) - len(line.lstrip())
                    new_obj = dict_to_js(posts[slot])
                    # preserve trailing comma if present
                    suffix = "," if line.rstrip().endswith(",") else ""
                    result.append(" " * indent + new_obj + suffix)
                    replaced[slot] = True
                    matched = True
                    break
            if not matched:
                result.append(line)
        else:
            result.append(line)

        # Once all replaced, exit target mode
        if in_target and all(replaced.values()):
            in_target = False

    if not date_found:
        return False, f"Fecha {date_iso} no encontrada en el calendario."

    missing = [s for s, done in replaced.items() if not done]
    if missing:
        already_filled = not any(replaced.values())
        if already_filled:
            return True, f"Los huecos B/C/D del {date_iso} ya estaban rellenos — no se modificó nada."
        return False, f"No se encontraron los huecos {missing} para {date_iso}. ¿Ya rellenos?"

    new_content = "\n".join(result)

    # Basic sanity check
    if "const DAYS = [" not in new_content:
        return False, "VALIDACIÓN FALLIDA: el array DAYS desapareció del HTML."

    CALENDAR_FILE.write_text(new_content, encoding="utf-8")
    return True, f"OK — huecos B/C/D del {date_iso} actualizados."


def main():
    if len(sys.argv) != 3:
        print("Uso: python3 update_calendar.py <YYYY-MM-DD> <posts.json>", file=sys.stderr)
        sys.exit(1)

    date_iso = sys.argv[1]
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", date_iso):
        print(f"Error: formato de fecha inválido '{date_iso}'. Usa YYYY-MM-DD.", file=sys.stderr)
        sys.exit(1)

    posts_path = sys.argv[2]
    with open(posts_path, "r", encoding="utf-8") as f:
        posts = json.load(f)

    for slot in ("B", "C", "D"):
        if slot not in posts:
            print(f"Error: falta el slot '{slot}' en {posts_path}.", file=sys.stderr)
            sys.exit(1)
        posts[slot]["t"] = slot  # enforce correct t value

    ok, msg = update_calendar(date_iso, posts)
    print(msg)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
