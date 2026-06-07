#!/usr/bin/env python3
"""
daily_tendencias.py
Genera el contenido B/C/D del calendario viral del día usando la API de Anthropic
con búsqueda web en tiempo real. Diseñado para ejecutarse a las 08:00 Europe/Madrid.
"""

import datetime
import os
import re
import subprocess
import sys
from zoneinfo import ZoneInfo

import anthropic

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML_FILE  = os.path.join(REPO_ROOT, 'calendario_viral_mundial_2026_v6.html')
SKILL_FILE = os.path.join(REPO_ROOT, 'tendencias-mundial.md')


# ──────────────────────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────────────────────

def madrid_today() -> str:
    """
    Fecha ISO (YYYY-MM-DD) en zona Europe/Madrid.
    Si la variable de entorno FECHA_OVERRIDE está definida y no vacía, la usa.
    """
    override = os.environ.get('FECHA_OVERRIDE', '').strip()
    if override:
        # Validar formato básico antes de usarla
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', override):
            raise ValueError(f'FECHA_OVERRIDE debe ser YYYY-MM-DD; recibido: "{override}"')
        return override
    return datetime.datetime.now(ZoneInfo('Europe/Madrid')).strftime('%Y-%m-%d')


def load_skill() -> str:
    with open(SKILL_FILE, encoding='utf-8') as f:
        return f.read()


# ──────────────────────────────────────────────────────────────────────────────
# 1. Generación de contenido vía Anthropic + web search
# ──────────────────────────────────────────────────────────────────────────────

SYSTEM_PROMPT_TEMPLATE = """\
Eres el asistente de contenido de una página de fútbol en español especializada
en el Mundial 2026. Tu trabajo diario es investigar qué está viral en fútbol
y devolver exactamente 3 objetos JS listos para pegar en el calendario.

━━━ SKILL COMPLETA ━━━
{skill}
━━━ FIN SKILL ━━━

INSTRUCCIÓN FINAL OBLIGATORIA
Al final de tu respuesta incluye SIEMPRE el bloque con este encabezado exacto:

## Para pegar en el calendario (array DAYS)

Y debajo, en 3 líneas separadas (una por slot), los 3 objetos JS:
{{t:'B',fmt:'...',hook:'...',src:'...',cap:'...',cta:'...',tool:'...',live:true,copy:true,mon:false}},
{{t:'C',fmt:'...',hook:'...',src:'...',cap:'...',cta:'...',tool:'...',live:true,copy:false,mon:false}},
{{t:'D',fmt:'...',hook:'...',src:'...',cap:'...',cta:'...',tool:'...',live:true,copy:false,mon:false}},

Sin backticks ni markdown extra alrededor de los objetos.
Si no hay tendencia clara hoy, usa el mejor ángulo evergreen y añade una nota
"⚠️ EVERGREEN:" antes del bloque para que el usuario lo sepa.
"""

USER_PROMPT_TEMPLATE = """\
Fecha de hoy: {fecha}

Ejecuta el flujo completo de la skill:
1. Investiga qué está viral en fútbol y Mundial 2026 en las últimas 24–48 h
   (YouTube Shorts, Instagram Reels, TikTok, X/Twitter, Reddit).
2. Identifica la tendencia dominante y los 3 mejores ángulos (B reactivo,
   C carrusel/dato, D meme/debate).
3. Devuelve el análisis + el bloque "## Para pegar en el calendario (array DAYS)"
   con los 3 objetos JS.
"""


def generate_posts(fecha: str, skill: str) -> str:
    """Llama a Claude con búsqueda web y devuelve el texto completo de la respuesta."""
    client = anthropic.Anthropic(api_key=os.environ['ANTHROPIC_API_KEY'])

    response = client.messages.create(
        model='claude-opus-4-8',
        max_tokens=4096,
        system=SYSTEM_PROMPT_TEMPLATE.format(skill=skill),
        tools=[{
            'type': 'web_search_20250305',
            'name': 'web_search',
            'max_uses': 15,
        }],
        messages=[{
            'role': 'user',
            'content': USER_PROMPT_TEMPLATE.format(fecha=fecha),
        }],
    )

    return ''.join(b.text for b in response.content if hasattr(b, 'text'))


# ──────────────────────────────────────────────────────────────────────────────
# 2. Extracción de los 3 objetos JS del texto
# ──────────────────────────────────────────────────────────────────────────────

def extract_post_objects(text: str) -> list:
    """
    Extrae los 3 objetos JS {t:'B',...}, {t:'C',...}, {t:'D',...} del texto.
    Estrategia: localiza t:'X' y extrae el {} completo que lo contiene.
    """
    objects = []
    for slot in ['B', 'C', 'D']:
        target = f"t:'{slot}'"
        idx = text.find(target)
        if idx == -1:
            raise ValueError(
                f"No se encontró t:'{slot}' en la respuesta del modelo.\n"
                f"Respuesta recibida:\n{text[:800]}"
            )

        # Apertura de { anterior al target
        obj_start = text.rfind('{', 0, idx)
        if obj_start == -1:
            raise ValueError(f"No se encontró '{{' para el slot {slot}")

        # Cierre } correspondiente (contando profundidad)
        depth, obj_end = 0, None
        for i in range(obj_start, len(text)):
            if text[i] == '{':
                depth += 1
            elif text[i] == '}':
                depth -= 1
                if depth == 0:
                    obj_end = i
                    break

        if obj_end is None:
            raise ValueError(f"No se encontró '}}' de cierre para el slot {slot}")

        raw = text[obj_start:obj_end + 1]
        # Normalizar espacios internos (el modelo puede añadir saltos de línea)
        raw = re.sub(r'\s+', ' ', raw).strip()
        objects.append(raw)

    return objects


# ──────────────────────────────────────────────────────────────────────────────
# 3. Actualización del HTML
# ──────────────────────────────────────────────────────────────────────────────

def update_html(fecha: str, posts: list) -> bool:
    """
    Reemplaza los slots B, C, D en blanco del día `fecha` en el calendario HTML.
    Devuelve True si el día fue encontrado y actualizado.
    """
    with open(HTML_FILE, encoding='utf-8') as f:
        html = f.read()

    # Localizar el bloque del día por su fecha ISO
    iso_marker = f"iso:'{fecha}'"
    pos = html.find(iso_marker)
    if pos == -1:
        print(f'⚠️  Día {fecha} no encontrado en el calendario. Nada que hacer.')
        return False

    # Localizar posts:[ tras ese marcador
    posts_open = html.find('posts:[', pos)
    if posts_open == -1:
        raise RuntimeError(f'No se encontró "posts:[" tras el día {fecha}')

    # Encontrar el ] de cierre del array posts (contando corchetes anidados)
    depth, posts_close = 0, None
    for i in range(posts_open + 7, len(html)):
        c = html[i]
        if c == '[':
            depth += 1
        elif c == ']':
            if depth == 0:
                posts_close = i
                break
            depth -= 1

    if posts_close is None:
        raise RuntimeError('No se encontró el "]" de cierre del array posts.')

    posts_block  = html[posts_open:posts_close + 1]
    updated      = posts_block

    for slot, new_obj in zip(['B', 'C', 'D'], posts):
        # Patrón: objeto en blanco para este slot (con o sin coma final)
        pattern = rf"\{{t:'{slot}',blank:true,[^}}]*\}},?"
        replacement = new_obj + ','

        new_block, n = re.subn(pattern, replacement, updated)
        if n == 0:
            print(f'⚠️  Slot {slot} no encontrado en blanco para {fecha}. '
                  '¿Ya está relleno?')
            return False
        updated = new_block

    # Verificación rápida: los 3 slots no deben tener blank:true
    for slot in ['B', 'C', 'D']:
        if f"t:'{slot}',blank:true" in updated:
            raise RuntimeError(
                f'El slot {slot} sigue siendo blank:true tras la sustitución.'
            )

    # Escribir el HTML actualizado
    new_html = html[:posts_open] + updated + html[posts_close + 1:]
    with open(HTML_FILE, 'w', encoding='utf-8') as f:
        f.write(new_html)

    print(f'✓ Calendario actualizado para {fecha}')
    return True


def validate_html() -> bool:
    """Comprueba que el array DAYS sigue siendo válido (corchete de cierre existe)."""
    with open(HTML_FILE, encoding='utf-8') as f:
        content = f.read()

    start = content.find('const DAYS = [')
    if start == -1:
        return False

    depth = 0
    for i in range(start + 14, len(content)):
        c = content[i]
        if c == '[':
            depth += 1
        elif c == ']':
            if depth == 0:
                return True
            depth -= 1

    return False


# ──────────────────────────────────────────────────────────────────────────────
# 4. Git commit
# ──────────────────────────────────────────────────────────────────────────────

def git_commit(fecha: str):
    msg = f'Tendencias {fecha}: huecos B/C/D rellenados'
    subprocess.run(
        ['git', 'add', 'calendario_viral_mundial_2026_v6.html'],
        cwd=REPO_ROOT, check=True,
    )
    subprocess.run(
        ['git', 'commit', '-m', msg],
        cwd=REPO_ROOT, check=True,
    )
    print(f'\n✓ Commit: "{msg}"')


# ──────────────────────────────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────────────────────────────

def main():
    fecha = madrid_today()
    print(f'\n{"═"*55}')
    print(f'  Tendencias diarias — {fecha}')
    print(f'{"═"*55}\n')

    print('1/5 · Cargando skill...')
    skill = load_skill()

    print('2/5 · Generando contenido con búsqueda web...')
    raw_response = generate_posts(fecha, skill)
    print('\n── Respuesta del modelo ──────────────────────────────')
    print(raw_response)
    print('──────────────────────────────────────────────────────\n')

    print('3/5 · Extrayendo objetos B/C/D...')
    posts = extract_post_objects(raw_response)
    print(f'      ✓ {len(posts)} objetos extraídos correctamente.')

    print(f'4/5 · Actualizando calendario para {fecha}...')
    ok = update_html(fecha, posts)
    if not ok:
        # Día no encontrado o ya relleno: salida limpia
        sys.exit(0)

    print('5/5 · Validando HTML y haciendo commit...')
    if not validate_html():
        raise RuntimeError('El array DAYS quedó inválido. Revisa el HTML manualmente.')

    git_commit(fecha)

    # ── Resumen para revisión ──────────────────────────────────────────────
    labels = [
        'B · Reactivo      (copy:true,  live:true)',
        'C · Carrusel/dato (copy:false, live:true)',
        'D · Meme/debate   (copy:false, live:true)',
    ]
    # Detectar si el modelo avisó de evergreen
    evergreen_flag = '⚠️ EVERGREEN' if '⚠️ EVERGREEN' in raw_response else ''
    if evergreen_flag:
        print(f'\n{evergreen_flag}: no se detectó tendencia clara hoy; '
              'se usó el mejor ángulo evergreen. Revisa antes de publicar.')

    print(f'\n{"═"*55}')
    print(f'  RESUMEN DE PIEZAS INSERTADAS — {fecha}')
    print(f'{"═"*55}')
    for label, post in zip(labels, posts):
        print(f'\n[{label}]')
        # Mostrar cada campo en su propia línea para facilitar la lectura
        fields = re.findall(r"(\w+):'([^']*)'|(\w+):(true|false)", post)
        for f in fields:
            key = f[0] or f[2]
            val = f[1] or f[3]
            print(f'  {key:6}: {val}')

    print(f'\n✓ Todo listo. Revisa los posts antes de publicar en redes.\n')


if __name__ == '__main__':
    main()
