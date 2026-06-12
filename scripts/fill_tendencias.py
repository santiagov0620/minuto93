#!/usr/bin/env python3
"""
fill_tendencias.py
------------------
Rellena los huecos B, C, D del calendario viral para la fecha de hoy (o la
indicada en la variable FILL_DATE) siguiendo las instrucciones de
tendencias-mundial.md.

Flujo:
  1. Llama a Claude con web_search para detectar tendencias reales.
     Si web_search no está disponible, genera contenido evergreen.
  2. Localiza la entrada del día en calendario_viral_mundial_2026_v6.html.
  3. Sustituye los 3 objetos blank:true (B, C, D) con el contenido generado.
  4. Valida que el array JS del HTML siga siendo válido.
  5. Imprime el resumen de las 3 piezas para revisión humana.
  6. Exporta la fecha a GITHUB_OUTPUT para que el workflow la use en el commit.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import anthropic

# ── Rutas ──────────────────────────────────────────────────────────────────────
REPO_ROOT = Path(__file__).parent.parent
CALENDAR_FILE = REPO_ROOT / "calendario_viral_mundial_2026_v6.html"
TENDENCIAS_FILE = REPO_ROOT / "tendencias-mundial.md"
MODEL = "claude-sonnet-4-6"

# ── Instrucciones adicionales de output ────────────────────────────────────────
OUTPUT_INSTRUCTIONS = """

═══════════════════════════════════════════════════════════════════
INSTRUCCIONES DE OUTPUT (OBLIGATORIO)
═══════════════════════════════════════════════════════════════════
Cuando hayas terminado la investigación, devuelve EXCLUSIVAMENTE el siguiente
bloque JSON (sin ningún texto antes ni después):

{
  "radar_summary": "1-2 frases sobre la tendencia dominante de hoy",
  "fuentes": [
    "Plataforma: tema — señal concreta (vistas/upvotes/trending)",
    "Plataforma: tema — señal concreta",
    "Plataforma: tema — señal concreta"
  ],
  "evergreen": false,
  "B": {
    "fmt":  "...",
    "hook": "...",
    "src":  "...",
    "cap":  "...",
    "cta":  "...",
    "tool": "...",
    "live": true,
    "copy": true,
    "mon":  false
  },
  "C": {
    "fmt":  "...",
    "hook": "...",
    "src":  "...",
    "cap":  "...",
    "cta":  "...",
    "tool": "...",
    "live": true,
    "copy": false,
    "mon":  false
  },
  "D": {
    "fmt":  "...",
    "hook": "...",
    "src":  "...",
    "cap":  "...",
    "cta":  "...",
    "tool": "...",
    "live": true,
    "copy": false,
    "mon":  false
  }
}

RESTRICCIONES CRÍTICAS:
- Ningún valor de string puede contener comillas simples (').
  Reformula la frase o usa alternativas ("el", "del", "no", etc.).
- Si no hay tendencia clara pon "evergreen": true y explícalo en radar_summary.
- El JSON debe ser válido (sin comas finales, sin comentarios).
═══════════════════════════════════════════════════════════════════
"""


# ── Utilidades JS ──────────────────────────────────────────────────────────────

def escape_js(value: str) -> str:
    """Escapa un valor para usarlo en un literal JS con comillas simples."""
    return (
        str(value)
        .replace("\\", "\\\\")
        .replace("'", "\\'")
        .replace("\n", " ")
        .replace("\r", "")
    )


def dict_to_js_post(t: str, d: dict) -> str:
    """Convierte un diccionario Python al formato de objeto JS del calendario."""
    def b(key, default=False):
        return "true" if d.get(key, default) else "false"

    return (
        f"{{t:'{t}',"
        f"fmt:'{escape_js(d.get('fmt', ''))}',"
        f"hook:'{escape_js(d.get('hook', ''))}',"
        f"src:'{escape_js(d.get('src', ''))}',"
        f"cap:'{escape_js(d.get('cap', ''))}',"
        f"cta:'{escape_js(d.get('cta', ''))}',"
        f"tool:'{escape_js(d.get('tool', ''))}',"
        f"live:{b('live', True)},"
        f"copy:{b('copy', False)},"
        f"mon:{b('mon', False)}}}"
    )


# ── Llamada a Claude ───────────────────────────────────────────────────────────

def _extract_json(text: str) -> dict:
    """Extrae el primer bloque JSON que contenga los slots B, C y D."""
    # Buscar el JSON más externo que tenga las tres claves
    m = re.search(r'\{[^{}]*"B"[^{}]*"C"[^{}]*"D"[^{}]*\}', text, re.DOTALL)
    if not m:
        # Intentar con bloques de código markdown
        m = re.search(r"```(?:json)?\s*(\{[\s\S]*?\})\s*```", text)
        if m:
            candidate = m.group(1)
        else:
            raise ValueError("No se encontró JSON con slots B/C/D en la respuesta.")
    else:
        candidate = m.group(0)

    # Parsear
    try:
        return json.loads(candidate)
    except json.JSONDecodeError:
        # Último intento: extraer entre primer { y último }
        start = text.find('{')
        end   = text.rfind('}')
        if start != -1 and end != -1 and end > start:
            return json.loads(text[start:end + 1])
        raise


def call_claude(today: str) -> dict:
    """Llama a Claude para generar los 3 posts del día."""
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    tendencias_text = TENDENCIAS_FILE.read_text(encoding="utf-8")
    system = tendencias_text + OUTPUT_INSTRUCTIONS

    user_msg = (
        f"Hoy es {today}. "
        "Investiga qué está en tendencia hoy en fútbol / Mundial 2026 usando web_search "
        "(YouTube Shorts, Instagram Reels, TikTok, X, Reddit). "
        "Luego genera las 3 opciones B, C, D para el calendario. "
        "Devuelve EXCLUSIVAMENTE el bloque JSON especificado."
    )

    web_search_tool = {"type": "web_search_20250305", "name": "web_search"}

    # — Intento 1: con web_search ──────────────────────────────────────────────
    web_search_ok = True
    try:
        print("🔍 Buscando tendencias con web search en tiempo real...")
        resp = client.messages.create(
            model=MODEL,
            max_tokens=8000,
            tools=[web_search_tool],
            system=system,
            messages=[{"role": "user", "content": user_msg}],
        )
    except (anthropic.BadRequestError, anthropic.APIStatusError) as exc:
        print(f"⚠️  Web search no disponible ({exc.__class__.__name__}). Usando evergreen.")
        web_search_ok = False

    # — Intento 2: sin web_search (fallback evergreen) ────────────────────────
    if not web_search_ok:
        fallback_system = (
            system
            + "\n\nNOTA: No tienes acceso a búsqueda web en este momento. "
            "Genera el mejor contenido evergreen posible sobre fútbol / Mundial 2026 "
            "y pon 'evergreen': true en el JSON."
        )
        resp = client.messages.create(
            model=MODEL,
            max_tokens=8000,
            system=fallback_system,
            messages=[{"role": "user", "content": user_msg}],
        )

    # — Extraer texto ──────────────────────────────────────────────────────────
    text = "".join(getattr(block, "text", "") for block in resp.content)

    # — Parsear JSON ───────────────────────────────────────────────────────────
    data = _extract_json(text)
    for slot in ("B", "C", "D"):
        if slot not in data:
            raise ValueError(f"Slot '{slot}' no está en el JSON devuelto por Claude.")
        for field in ("fmt", "hook", "src", "cap", "cta", "tool"):
            if field not in data[slot]:
                raise ValueError(f"Campo '{field}' falta en el slot {slot}.")

    return data


# ── Edición del HTML ───────────────────────────────────────────────────────────

def replace_blanks(html: str, iso: str, js_posts: dict) -> tuple[str, list[str]]:
    """
    Sustituye {t:'B/C/D', blank:true, ...} por los objetos JS generados
    DENTRO del bloque del día correspondiente a `iso`.
    """
    warnings: list[str] = []

    # Localizar el día
    marker = f"iso:'{iso}'"
    day_start = html.find(marker)
    if day_start == -1:
        raise ValueError(
            f"La fecha {iso} no existe en el calendario. "
            "Puede que el calendario no cubra ese día."
        )

    # Acotar al bloque del día (hasta el siguiente iso:'...')
    next_day = html.find("iso:'", day_start + len(marker))
    day_end = next_day if next_day != -1 else len(html)
    section = html[day_start:day_end]

    for slot, js_obj in js_posts.items():
        pattern = rf"\{{t:'{slot}',blank:true,[^}}]*\}}"
        if not re.search(pattern, section):
            warnings.append(
                f"Slot {slot} no tiene blank:true para {iso} "
                f"- puede que ya estuviera rellenado."
            )
            continue
        section = re.sub(pattern, js_obj, section, count=1)

    return html[:day_start] + section + html[day_end:], warnings


# ── Validación JS ──────────────────────────────────────────────────────────────

def validate_js_array(html_path: Path) -> bool:
    """Valida que el array DAYS del HTML siga siendo JS válido."""
    if not shutil.which("node"):
        print("⚠️  Node.js no disponible — saltando validación JS.")
        return True

    script = f"""
const h = require('fs').readFileSync({json.dumps(str(html_path))}, 'utf8');
const m = h.match(/const DAYS\\s*=\\s*\\[([\\s\\S]*?)\\];/);
if (!m) {{ console.error('Array DAYS no encontrado'); process.exit(1); }}
try {{
  const days = eval('[' + m[1] + ']');
  console.log('OK: ' + days.length + ' días en DAYS');
}} catch (e) {{
  console.error('JS inválido: ' + e.message);
  process.exit(1);
}}
"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".js", delete=False) as tmp:
        tmp.write(script)
        tmp_path = tmp.name

    try:
        result = subprocess.run(
            ["node", tmp_path], capture_output=True, text=True, timeout=15
        )
    finally:
        os.unlink(tmp_path)

    if result.returncode != 0:
        print(f"❌ Validación JS fallida:\n{result.stderr.strip()}")
        return False

    print(f"✅ Validación JS: {result.stdout.strip()}")
    return True


# ── GitHub Output ──────────────────────────────────────────────────────────────

def write_github_output(key: str, value: str) -> None:
    gho = os.environ.get("GITHUB_OUTPUT")
    if gho:
        with open(gho, "a") as f:
            f.write(f"{key}={value}\n")


# ── Main ───────────────────────────────────────────────────────────────────────

def main() -> None:
    today = (
        os.environ.get("FILL_DATE", "").strip()
        or datetime.now(tz=timezone.utc).strftime("%Y-%m-%d")
    )

    print(f"\n{'━' * 58}")
    print(f"  📅  TENDENCIAS DIARIAS — {today}")
    print(f"{'━' * 58}\n")

    # 1. Generar posts con Claude
    print("🤖 Generando contenido con Claude (tendencias-mundial)...\n")
    data = call_claude(today)

    # 2. Construir objetos JS
    js_posts = {
        "B": dict_to_js_post("B", data["B"]),
        "C": dict_to_js_post("C", data["C"]),
        "D": dict_to_js_post("D", data["D"]),
    }

    # 3. Cargar HTML original
    original_html = CALENDAR_FILE.read_text(encoding="utf-8")

    # 4. Reemplazar huecos
    new_html, warnings = replace_blanks(original_html, today, js_posts)
    for w in warnings:
        print(f"⚠️  {w}")

    if new_html == original_html:
        print("ℹ️  No hubo cambios en el calendario.")
        write_github_output("date", today)
        return

    # 5. Guardar en fichero temporal y validar
    tmp_file = CALENDAR_FILE.with_suffix(".tmp.html")
    tmp_file.write_text(new_html, encoding="utf-8")

    if not validate_js_array(tmp_file):
        tmp_file.unlink()
        print("\n🔄 Cambios revertidos por error de validación JS.")
        sys.exit(1)

    # 6. Confirmar guardado
    tmp_file.rename(CALENDAR_FILE)
    print(f"💾 Guardado: {CALENDAR_FILE.name}\n")

    # 7. Imprimir resumen para revisión
    evergreen_flag = " ⚠️  [EVERGREEN — sin tendencia clara detectada]" if data.get("evergreen") else ""
    labels = {
        "B": "Post 2 · Reactivo",
        "C": "Post 3 · Carrusel / dato",
        "D": "Post 4 · Meme / debate",
    }

    print(f"{'─' * 58}")
    print(f"📊  RESUMEN PIEZAS INSERTADAS{evergreen_flag}")
    print(f"{'─' * 58}")
    print(f"\n🌍  Tendencia dominante:\n    {data.get('radar_summary', '—')}")

    fuentes = data.get("fuentes", [])
    if fuentes:
        print("\n📡  Fuentes detectadas:")
        for s in fuentes:
            print(f"     • {s}")

    print()
    for slot in ("B", "C", "D"):
        p = data[slot]
        print(f"  [{slot}] {labels[slot]}")
        print(f"       Hook : {p.get('hook', '')}")
        print(f"       Fmt  : {p.get('fmt', '')}  |  {p.get('tool', '')}")
        print(f"       CTA  : {p.get('cta', '')}")
        print(f"       Src  : {p.get('src', '')}")
        print()

    print(f"{'━' * 58}\n")

    write_github_output("date", today)


if __name__ == "__main__":
    main()
