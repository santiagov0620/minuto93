#!/usr/bin/env python3
"""
Tendencias diarias — rellena los huecos B/C/D del calendario del Mundial 2026.
Uso: python scripts/fill_tendencias.py
Requiere: variable de entorno ANTHROPIC_API_KEY
"""
import os
import re
import subprocess
from datetime import datetime
from zoneinfo import ZoneInfo

CALENDAR_FILE = "calendario_viral_mundial_2026_v6.html"
SKILL_FILE    = "tendencias-mundial.md"
MODEL         = "claude-opus-4-8"


def get_madrid_date() -> str:
    return datetime.now(ZoneInfo("Europe/Madrid")).strftime("%Y-%m-%d")


def read_file(path: str) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read()


def write_file(path: str, content: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def generate_bcd(today_iso: str, skill_md: str) -> str:
    import anthropic

    client = anthropic.Anthropic()  # lee ANTHROPIC_API_KEY del entorno

    system = """Eres un experto en contenido viral de fútbol en español (TikTok + Instagram)
durante el Mundial 2026. Tu misión es investigar las tendencias reales de hoy y devolver
EXACTAMENTE 3 líneas de JavaScript listas para pegar en el calendario.

REGLAS DE FORMATO (incumplirlas rompe el calendario):
- Devuelve SOLO las 3 líneas. Sin explicaciones, sin markdown, sin bloques de código.
- Cada línea es un objeto JS en UNA sola línea, terminado en coma.
- Campos obligatorios: t, fmt, hook, src, cap, cta, tool, live, copy, mon.
- Usa comillas simples para los strings (igual que el ejemplo).
- slot B → copy:true | slot C → copy:false | slot D → copy:false
- live:true en los tres (contenido de hoy).
- mon:false en los tres.

Ejemplo de salida válida (3 líneas exactas):
{t:'B',fmt:'Split debate',hook:'El error que nadie nombra y que puede costar la eliminación.',src:'@433 style',cap:'Foto del momento + texto bold sobre card oscura.',cta:'💬 ¿De acuerdo? Comenta.',tool:'Canva 5min',live:true,copy:true,mon:false},
{t:'C',fmt:'Stat card oscura',hook:'El dato del partido que cambia todo.',src:'@goal style',cap:'Card oscura con 1 stat grande + fuente verificada.',cta:'💾 Guarda esto antes del próximo partido.',tool:'Canva 8min',live:true,copy:false,mon:false},
{t:'D',fmt:'Meme split',hook:'El favorito en papel vs el favorito en el campo.',src:'@brfootball style',cap:'Antes/después. Dos fotos. Ironía sin texto adicional.',cta:'😂 Mándaselo a quien lo necesite.',tool:'Canva 5min',live:true,copy:false,mon:false},"""

    user = f"""Hoy es {today_iso}. Sigue las instrucciones de la skill tendencias-mundial:

---
{skill_md}
---

PASOS:
1. Usa web_search para investigar qué está pasando HOY en fútbol/Mundial 2026 en
   YouTube Shorts, Instagram, TikTok, X y Reddit (señales de las últimas 24-48h).
2. Elige la tendencia dominante siguiendo el criterio de la skill.
3. Genera los 3 objetos JS para los huecos B (Reactivo), C (Carrusel/dato) y D (Meme/debate).

Devuelve SOLO las 3 líneas JS. Nada más."""

    resp = client.messages.create(
        model=MODEL,
        max_tokens=1500,
        system=system,
        tools=[{
            "type": "web_search_20250305",
            "name": "web_search",
            "max_uses": 6,
        }],
        messages=[{"role": "user", "content": user}],
    )

    text = "\n".join(b.text for b in resp.content if b.type == "text")
    return text.strip()


def parse_objects(raw: str) -> tuple[str, str, str]:
    """Extrae los 3 objetos JS del output del modelo."""
    # Elimina bloques markdown si el modelo los añadió
    raw = re.sub(r"```[a-z]*\n?", "", raw).strip()

    b = c = d = None
    for line in raw.splitlines():
        line = line.strip().rstrip(",")
        if re.match(r"\{t:'B'", line):
            b = line
        elif re.match(r"\{t:'C'", line):
            c = line
        elif re.match(r"\{t:'D'", line):
            d = line

    if not all([b, c, d]):
        raise ValueError(
            f"No se pudieron extraer los 3 objetos (B/C/D) del output:\n{raw}"
        )
    return b, c, d


def update_html(today_iso: str, b_obj: str, c_obj: str, d_obj: str) -> bool:
    html = read_file(CALENDAR_FILE)

    pos = html.find(f"iso:'{today_iso}'")
    if pos == -1:
        raise ValueError(
            f"Día {today_iso} no encontrado en {CALENDAR_FILE}. "
            "Fuera del rango del calendario (3 jun – 19 jul 2026)."
        )

    # Localiza el cierre del array posts de este día
    day_end = html.find("]},", pos)
    if day_end == -1:
        day_end = html.find("]}", pos)  # último elemento del array DAYS
    if day_end == -1:
        raise ValueError("No se encontró el cierre del bloque de posts.")

    day_section = html[pos:day_end]

    if "blank:true" not in day_section:
        print(f"ℹ️  Los huecos de {today_iso} ya están rellenados. Sin cambios.")
        return False

    # Reemplaza SOLO dentro de la sección de hoy
    new_section = re.sub(r"\{t:'B',blank:true,[^}]+\}", b_obj, day_section)
    new_section = re.sub(r"\{t:'C',blank:true,[^}]+\}", c_obj, new_section)
    new_section = re.sub(r"\{t:'D',blank:true,[^}]+\}", d_obj, new_section)

    write_file(CALENDAR_FILE, html[:pos] + new_section + html[day_end:])
    return True


def validate(today_iso: str) -> None:
    html = read_file(CALENDAR_FILE)

    if "const DAYS = [" not in html:
        raise ValueError("ERROR CRÍTICO: El array DAYS desapareció del HTML.")

    pos = html.find(f"iso:'{today_iso}'")
    day_end = html.find("]},", pos)
    if day_end == -1:
        day_end = html.find("]}", pos)
    day_section = html[pos:day_end]

    if "blank:true" in day_section:
        raise ValueError(f"ERROR: Aún quedan huecos blank:true para {today_iso}.")

    for slot in ("'B'", "'C'", "'D'"):
        if f"t:{slot}" not in day_section:
            raise ValueError(f"ERROR: Falta el slot {slot} para {today_iso}.")

    print("✅ Validación HTML: OK — el array JS sigue siendo válido.")


def git_commit(today_iso: str) -> None:
    subprocess.run(["git", "add", CALENDAR_FILE], check=True)
    subprocess.run(
        ["git", "commit", "-m", f"Tendencias {today_iso}: huecos B/C/D rellenados"],
        check=True,
    )


def print_summary(today_iso: str, b: str, c: str, d: str) -> None:
    sep = "=" * 64
    print(f"\n{sep}")
    print(f"  RESUMEN — Tendencias {today_iso}")
    print(sep)
    print(f"\n🔴 Post B (Reactivo):")
    print(f"   {b}\n")
    print(f"🔵 Post C (Carrusel/dato):")
    print(f"   {c}\n")
    print(f"🟣 Post D (Meme/debate):")
    print(f"   {d}\n")
    print("📌 Commit creado. Revisa y aprueba antes de hacer push.\n")


def main() -> None:
    today_iso = get_madrid_date()
    print(f"\n📅 Fecha de hoy (Europe/Madrid): {today_iso}")

    print("📖 Leyendo skill tendencias-mundial...")
    skill_md = read_file(SKILL_FILE)

    print("🔍 Investigando tendencias con IA + búsqueda web...")
    raw = generate_bcd(today_iso, skill_md)
    print(f"\n📝 Respuesta del modelo:\n{raw}\n")

    b_obj, c_obj, d_obj = parse_objects(raw)

    print("✏️  Actualizando calendario HTML...")
    changed = update_html(today_iso, b_obj, c_obj, d_obj)
    if not changed:
        return

    validate(today_iso)
    git_commit(today_iso)
    print_summary(today_iso, b_obj, c_obj, d_obj)


if __name__ == "__main__":
    main()
