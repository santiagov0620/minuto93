#!/usr/bin/env python3
"""
Generación diaria de tendencias para calendario_viral_mundial_2026_v6.html.
GitHub Actions lo ejecuta cada mañana a las 08:00 Europe/Madrid (06:00 UTC).
Investiga qué está viral, genera los slots B/C/D del día y hace commit.
"""

import os
import re
import sys
import subprocess
from datetime import datetime

import anthropic


# ---------------------------------------------------------------------------
# FECHAS
# ---------------------------------------------------------------------------

def get_today_iso() -> str:
    """Devuelve la fecha actual en Europe/Madrid. OVERRIDE_DATE lo sobreescribe."""
    override = os.environ.get("OVERRIDE_DATE", "").strip()
    if override:
        return override
    try:
        import pytz
        return datetime.now(pytz.timezone("Europe/Madrid")).strftime("%Y-%m-%d")
    except ImportError:
        # El cron está ajustado a 06:00 UTC = 08:00 CEST, así que UTC sirve
        return datetime.utcnow().strftime("%Y-%m-%d")


# ---------------------------------------------------------------------------
# RUTAS
# ---------------------------------------------------------------------------

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML_PATH = os.path.join(ROOT, "calendario_viral_mundial_2026_v6.html")
MD_PATH   = os.path.join(ROOT, "tendencias-mundial.md")


def _read(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def _write(path: str, content: str):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


# ---------------------------------------------------------------------------
# COMPROBACIÓN PREVIA
# ---------------------------------------------------------------------------

def has_blanks(html: str, iso: str) -> bool:
    pos = html.find(f"iso:'{iso}'")
    if pos == -1:
        return False
    end = html.find("{d:", pos + 10)
    segment = html[pos:(end if end != -1 else len(html))]
    return "blank:true" in segment


# ---------------------------------------------------------------------------
# LLAMADA A CLAUDE API
# ---------------------------------------------------------------------------

SYSTEM = (
    "Eres el radar de tendencias de una página de fútbol en español centrada en el "
    "Mundial 2026. Tu misión: investigar qué está viral AHORA en fútbol y devolver "
    "exactamente 3 piezas de contenido en el esquema solicitado. Nada más."
)


def generate_content(today: str, tendencias_md: str) -> str:
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    user_msg = f"""Hoy es {today}.

Sigue el skill "tendencias-mundial" para generar las 3 opciones del día:

--- SKILL ---
{tendencias_md}
--- FIN SKILL ---

ENTREGA en este orden exacto:

## Radar de tendencias — {today}

**Lo que domina hoy:** [1-2 frases: qué tema acapara la conversación y en qué plataformas]

**Fuentes de tráfico detectadas:**
- [Plataforma]: [tema] — [señal concreta: vistas/upvotes/trending]
- ...

---

Luego los 3 objetos JavaScript, cada uno entre sus marcadores:

===INICIO_B===
{{t:'B',fmt:'...',hook:'...',src:'...',cap:'...',cta:'...',tool:'...',live:true,copy:true,mon:false}}
===FIN_B===

===INICIO_C===
{{t:'C',fmt:'...',hook:'...',src:'...',cap:'...',cta:'...',tool:'...',live:true,copy:false,mon:false}}
===FIN_C===

===INICIO_D===
{{t:'D',fmt:'...',hook:'...',src:'...',cap:'...',cta:'...',tool:'...',live:true,copy:false,mon:false}}
===FIN_D===

REGLAS de los objetos:
- Una sola línea por objeto, sin saltos de línea dentro
- Solo comillas simples; sin comillas dobles; sin backslash
- Sin campos extra; sin blank:true; sin slot
- hook y cap en español, apasionado y directo
- Si no hay tendencia clara, usa el mejor ángulo evergreen e indícalo en "Lo que domina hoy"
"""

    response = client.messages.create(
        model="claude-opus-4-8",
        max_tokens=8192,
        system=SYSTEM,
        tools=[{"type": "web_search_20250305", "name": "web_search", "max_uses": 8}],
        messages=[{"role": "user", "content": user_msg}],
    )

    text_blocks = [b.text for b in response.content if getattr(b, "type", "") == "text"]
    return "\n".join(text_blocks)


# ---------------------------------------------------------------------------
# EXTRACCIÓN DE OBJETOS JS
# ---------------------------------------------------------------------------

def extract_objects(text: str) -> tuple:
    def between(src, start_m, end_m):
        a = src.find(start_m)
        if a == -1:
            return None
        a += len(start_m)
        b = src.find(end_m, a)
        return src[a:b].strip() if b != -1 else None

    obj_b = between(text, "===INICIO_B===", "===FIN_B===")
    obj_c = between(text, "===INICIO_C===", "===FIN_C===")
    obj_d = between(text, "===INICIO_D===", "===FIN_D===")

    # Fallback regex si los marcadores fallaron
    if not obj_b:
        m = re.search(r"\{t:'B'[^}]+\}", text)
        obj_b = m.group(0) if m else None
    if not obj_c:
        m = re.search(r"\{t:'C'[^}]+\}", text)
        obj_c = m.group(0) if m else None
    if not obj_d:
        m = re.search(r"\{t:'D'[^}]+\}", text)
        obj_d = m.group(0) if m else None

    missing = [k for k, v in {"B": obj_b, "C": obj_c, "D": obj_d}.items() if not v]
    if missing:
        raise ValueError(
            f"No se extrajeron los objetos JS: {', '.join(missing)}.\n"
            f"Respuesta completa:\n{text[:2000]}"
        )

    return obj_b, obj_c, obj_d


# ---------------------------------------------------------------------------
# ACTUALIZAR HTML
# ---------------------------------------------------------------------------

def update_html(html: str, iso: str, obj_b: str, obj_c: str, obj_d: str) -> str:
    pos = html.find(f"iso:'{iso}'")
    if pos == -1:
        raise ValueError(f"Fecha {iso} no encontrada en el calendario")

    day_start = html.rfind("{d:", 0, pos)
    next_day  = html.find("{d:", pos + 10)
    end       = next_day if next_day != -1 else len(html)

    section     = html[day_start:end]
    new_section = re.sub(r"\{t:'B',blank:true,[^}]+\}", obj_b, section)
    new_section = re.sub(r"\{t:'C',blank:true,[^}]+\}", obj_c, new_section)
    new_section = re.sub(r"\{t:'D',blank:true,[^}]+\}", obj_d, new_section)

    if new_section == section:
        print(f"AVISO: Los slots B/C/D de {iso} ya estaban rellenos o no coincidió el patrón.")

    return html[:day_start] + new_section + html[end:]


# ---------------------------------------------------------------------------
# GIT COMMIT
# ---------------------------------------------------------------------------

def git_commit(iso: str):
    subprocess.run(["git", "add", HTML_PATH], check=True)
    diff = subprocess.run(["git", "diff", "--cached", "--quiet"])
    if diff.returncode == 0:
        print("Sin cambios en staging — nada que commitear.")
        return
    msg = f"Tendencias {iso}: huecos B/C/D rellenados"
    subprocess.run(["git", "commit", "-m", msg], check=True)
    print(f"Commit creado: \"{msg}\"")


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------

def main():
    today = get_today_iso()
    sep   = "=" * 56

    print(f"\n{sep}")
    print(f"  TENDENCIAS DIARIAS — {today}")
    print(f"{sep}\n")

    html          = _read(HTML_PATH)
    tendencias_md = _read(MD_PATH)

    if f"iso:'{today}'" not in html:
        print(f"  La fecha {today} no existe en el calendario. Sin acción.")
        sys.exit(0)

    if not has_blanks(html, today):
        print(f"  Los slots B/C/D de {today} ya están rellenos. Sin acción.")
        sys.exit(0)

    print("  Investigando tendencias (YouTube · Instagram · TikTok · X · Reddit)…\n")
    raw = generate_content(today, tendencias_md)

    obj_b, obj_c, obj_d = extract_objects(raw)

    updated = update_html(html, today, obj_b, obj_c, obj_d)

    if "const DAYS = [" not in updated:
        print("ERROR: el HTML parece corrupto. Abortando sin guardar.")
        sys.exit(1)

    _write(HTML_PATH, updated)
    git_commit(today)

    # ---- Resumen para revisión ----
    summary_end = raw.find("===INICIO_B===")
    summary     = raw[:summary_end].strip() if summary_end > 0 else raw[:600]

    print(f"\n{sep}")
    print(f"  RESUMEN PARA REVISIÓN — {today}")
    print(sep)
    print(f"\n{summary}\n")
    print(f"  Post B (Reactivo):\n    {obj_b}\n")
    print(f"  Post C (Carrusel/dato):\n    {obj_c}\n")
    print(f"  Post D (Meme/debate):\n    {obj_d}\n")
    print(f"  ✓ Calendario actualizado y commiteado.")
    print(f"  ✓ Revisa los cambios — el push se hará automáticamente al finalizar el workflow.\n")


if __name__ == "__main__":
    main()
