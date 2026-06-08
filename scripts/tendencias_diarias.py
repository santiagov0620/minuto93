#!/usr/bin/env python3
"""
Rutina diaria: genera contenido trending (slots B, C, D) para hoy
y lo inyecta en el calendario HTML. NO publica en ninguna red social.

Uso directo:
    ANTHROPIC_API_KEY=sk-... python scripts/tendencias_diarias.py
    DATE_OVERRIDE=2026-06-15 python scripts/tendencias_diarias.py
"""

import os
import re
import json
import datetime
import subprocess
import sys


# ──────────────────────────────────────────────
# Utilidades básicas
# ──────────────────────────────────────────────

def get_today_iso():
    override = os.environ.get("DATE_OVERRIDE", "").strip()
    if override:
        return override
    try:
        import pytz
        tz = pytz.timezone("Europe/Madrid")
        return datetime.datetime.now(tz).date().isoformat()
    except ImportError:
        # CEST = UTC+2 durante todo el Mundial (jun-jul 2026)
        return (datetime.datetime.utcnow() + datetime.timedelta(hours=2)).date().isoformat()


def read_file(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write_file(path, content):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


# ──────────────────────────────────────────────
# Llamada a Claude
# ──────────────────────────────────────────────

def build_prompt(today_iso, tendencias_md):
    return f"""Hoy es {today_iso}. Actúa como la skill «tendencias-mundial» definida a continuación.

{tendencias_md}

---

TAREA: Genera las 3 opciones del día para {today_iso} (slots B, C, D).

Sigue los 3 pasos del flujo de trabajo:
1. Investiga tendencias de las últimas 24-48 h (fútbol y Mundial 2026).
2. Identifica la tendencia dominante.
3. Devuelve las 3 opciones formateadas para el calendario.

Al final de tu respuesta incluye EXACTAMENTE este bloque (sin markdown extra):

<<<JSON_POSTS
[
  {{"t":"B","fmt":"[formato corto]","hook":"[hook en español]","src":"[cuenta style]","cap":"[descripción montaje]","cta":"[emoji + acción]","tool":"[herramienta + tiempo]","live":true,"copy":true,"mon":false}},
  {{"t":"C","fmt":"[formato corto]","hook":"[hook en español]","src":"[cuenta style]","cap":"[descripción montaje]","cta":"[emoji + acción]","tool":"[herramienta + tiempo]","live":true,"copy":false,"mon":false}},
  {{"t":"D","fmt":"[formato corto]","hook":"[hook en español]","src":"[cuenta style]","cap":"[descripción montaje]","cta":"[emoji + acción]","tool":"[herramienta + tiempo]","live":true,"copy":false,"mon":false}}
]
JSON_POSTS>>>

Reglas del JSON:
- Usa comillas dobles en todos los strings (JSON válido).
- Sin apóstrofes dentro de los valores; si los necesitas, usa alternativas o escápalo.
- live, copy, mon son booleanos JSON (true/false, sin comillas).
- Si no hay tendencia clara hoy, rellena con el mejor ángulo evergreen y avísame en el resumen.
"""


def call_claude(prompt):
    from anthropic import Anthropic
    client = Anthropic()
    response = client.messages.create(
        model="claude-opus-4-8",
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text


# ──────────────────────────────────────────────
# Parseo de la respuesta
# ──────────────────────────────────────────────

def parse_posts(response_text):
    m = re.search(r"<<<JSON_POSTS\s*(.*?)\s*JSON_POSTS>>>", response_text, re.DOTALL)
    if not m:
        raise ValueError("No se encontró el bloque <<<JSON_POSTS...JSON_POSTS>>> en la respuesta.")
    posts = json.loads(m.group(1))
    if len(posts) != 3:
        raise ValueError(f"Se esperaban 3 posts, llegaron {len(posts)}.")
    slots = {p["t"] for p in posts}
    if slots != {"B", "C", "D"}:
        raise ValueError(f"Slots incorrectos en la respuesta: {slots}")
    return posts


# ──────────────────────────────────────────────
# Manipulación del HTML
# ──────────────────────────────────────────────

def to_js(post):
    """Convierte dict de post a objeto literal JS en una sola línea."""
    def val(v):
        if isinstance(v, bool):
            return "true" if v else "false"
        return "'" + str(v).replace("\\", "\\\\").replace("'", "\\'") + "'"

    order = ["t", "fmt", "hook", "src", "cap", "cta", "tool", "live", "copy", "mon"]
    parts = [f"{k}:{val(post[k])}" for k in order if k in post]
    parts += [f"{k}:{val(v)}" for k, v in post.items() if k not in order]
    return "{" + ",".join(parts) + "}"


def find_day_bounds(html, today_iso):
    """Devuelve (start, end) del objeto de día para today_iso."""
    marker = f"iso:'{today_iso}'"
    iso_pos = html.find(marker)
    if iso_pos == -1:
        raise ValueError(f"Fecha {today_iso} no encontrada en el calendario.")
    start = html.rfind("{d:", 0, iso_pos)
    if start == -1:
        raise ValueError("No se encontró el inicio del objeto de día.")
    depth, pos = 0, start
    while pos < len(html):
        if html[pos] == "{":
            depth += 1
        elif html[pos] == "}":
            depth -= 1
            if depth == 0:
                return start, pos + 1
        pos += 1
    raise ValueError("No se encontró el cierre del objeto de día.")


def replace_blanks(day_str, posts_by_slot):
    """Sustituye {t:'X',blank:true,...} por el objeto real."""
    result = day_str
    for slot, post in posts_by_slot.items():
        pattern = r"\{t:'" + re.escape(slot) + r"',blank:true,[^}]+\}"
        replacement = to_js(post)
        new, n = re.subn(pattern, replacement, result)
        if n == 0:
            print(f"AVISO: slot {slot} no estaba en blanco (¿ya relleno?).")
        elif n > 1:
            print(f"AVISO: se encontraron {n} ocurrencias del slot {slot} en blanco.")
        result = new
    return result


def update_html(html, today_iso, posts):
    s, e = find_day_bounds(html, today_iso)
    new_day = replace_blanks(html[s:e], {p["t"]: p for p in posts})
    return html[:s] + new_day + html[e:]


def verify(html, today_iso):
    s, e = find_day_bounds(html, today_iso)
    remaining = re.findall(r"\{t:'[BCD]',blank:true", html[s:e])
    if remaining:
        raise ValueError(f"Slots todavía en blanco tras la edición: {remaining}")
    if "const DAYS = [" not in html:
        raise ValueError("La constante DAYS desapareció del HTML.")
    print("✓ HTML verificado — no quedan blancos en B/C/D para hoy.")


# ──────────────────────────────────────────────
# Git
# ──────────────────────────────────────────────

def git_commit(today_iso, calendar_file):
    subprocess.run(["git", "add", calendar_file], check=True)
    msg = f"Tendencias {today_iso}: huecos B/C/D rellenados"
    result = subprocess.run(["git", "commit", "-m", msg], capture_output=True, text=True)
    if result.returncode != 0:
        if "nothing to commit" in (result.stdout + result.stderr):
            print("ℹ️  Sin cambios nuevos — commit no necesario.")
        else:
            print(f"⚠️  git commit falló:\n{result.stderr}")
    else:
        print(f"✓ Commit: {msg}")


# ──────────────────────────────────────────────
# Resumen para revisión
# ──────────────────────────────────────────────

def print_summary(today_iso, posts, response_text):
    radar = re.search(r"(?:##\s*Radar de tendencias.*?)(?=\n---|\Z)", response_text, re.DOTALL)
    print("\n" + "=" * 64)
    print(f"  RESUMEN — Tendencias {today_iso}")
    print("=" * 64)
    if radar:
        snippet = radar.group(0).strip()
        print(snippet[:900] + ("…" if len(snippet) > 900 else ""))
        print()
    labels = {
        "B": "Post 2 — Reactivo",
        "C": "Post 3 — Carrusel/dato",
        "D": "Post 4 — Meme/debate",
    }
    for p in sorted(posts, key=lambda x: x["t"]):
        print(f"\n── Slot {p['t']} · {labels.get(p['t'], '')} ──────────────────")
        print(f"  Formato  : {p.get('fmt', '')}")
        print(f"  Hook     : {p.get('hook', '')}")
        print(f"  Caption  : {p.get('cap', '')}")
        print(f"  CTA      : {p.get('cta', '')}")
        print(f"  Tool     : {p.get('tool', '')}")
    print("\n" + "=" * 64)
    print("  ✅ Revisa y ajusta antes de publicar.")
    print("  🚫 NO se ha publicado nada en ninguna red social.")
    print("=" * 64 + "\n")


# ──────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────

def main():
    calendar_file = "calendario_viral_mundial_2026_v6.html"
    tendencias_file = "tendencias-mundial.md"

    print("🚀 Rutina de tendencias diarias — iniciando...")

    today_iso = get_today_iso()
    print(f"📅 Fecha (Europe/Madrid): {today_iso}")

    tendencias_md = read_file(tendencias_file)
    html = read_file(calendar_file)

    # Verifica que el día existe en el calendario
    if f"iso:'{today_iso}'" not in html:
        print(f"⚠️  {today_iso} no está en el rango del calendario. Nada que hacer.")
        sys.exit(0)

    # Verifica que hay slots en blanco
    s, e = find_day_bounds(html, today_iso)
    day_section = html[s:e]
    blanks_present = [sl for sl in ("B", "C", "D") if f"t:'{sl}',blank:true" in day_section]
    if not blanks_present:
        print(f"ℹ️  Los slots B/C/D de {today_iso} ya estaban rellenos. Nada que hacer.")
        sys.exit(0)
    print(f"🔲 Slots en blanco detectados: {blanks_present}")

    print("🤖 Llamando a Claude — investigando tendencias...")
    prompt = build_prompt(today_iso, tendencias_md)
    response_text = call_claude(prompt)

    print("🔍 Parseando respuesta de Claude...")
    try:
        posts = parse_posts(response_text)
    except (ValueError, json.JSONDecodeError) as e:
        print(f"❌ Error al parsear JSON: {e}")
        print("\n--- Últimas 2000 chars de la respuesta ---")
        print(response_text[-2000:])
        sys.exit(1)

    print("✏️  Actualizando calendario...")
    try:
        updated_html = update_html(html, today_iso, posts)
    except ValueError as e:
        print(f"❌ Error al actualizar HTML: {e}")
        sys.exit(1)

    write_file(calendar_file, updated_html)
    print(f"💾 Guardado: {calendar_file}")

    verify(updated_html, today_iso)
    git_commit(today_iso, calendar_file)
    print_summary(today_iso, posts, response_text)


if __name__ == "__main__":
    main()
