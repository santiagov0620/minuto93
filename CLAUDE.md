# Repositorio: Calendario Viral Mundial 2026

## Archivos principales

- **`tendencias-mundial.md`** — Skill que define cómo investigar tendencias de fútbol/Mundial y generar los 3 posts diarios (B, C, D). Lee SIEMPRE este archivo antes de generar contenido.
- **`calendario_viral_mundial_2026_v6.html`** — Calendario de 47 días (3 jun – 19 jul 2026). Contiene el array JS `DAYS`. Cada día tiene 5 posts; los slots B, C y D empiezan en blanco (`blank:true`) y se rellenan a diario. Los slots A y E son fijos: **NUNCA los toques**.
- **`update_calendar.py`** — Script Python para sustituir los huecos B/C/D de una fecha concreta en el HTML.

---

## ⏰ RUTINA DIARIA (08:00 Europe/Madrid)

Al ejecutarse, sigue estos 8 pasos en orden. No publiques en ninguna red social.

### Paso 1 — Fecha de hoy en Europe/Madrid

```bash
python3 -c "
from datetime import datetime
import zoneinfo
tz = zoneinfo.ZoneInfo('Europe/Madrid')
print(datetime.now(tz).strftime('%Y-%m-%d'))
"
```

Guarda el resultado como `FECHA_HOY` (formato `YYYY-MM-DD`).

### Paso 2 — Genera las tendencias del día

Invoca la skill **`tendencias-mundial`**:

```
Skill({ skill: 'tendencias-mundial' })
```

Esta skill investiga YouTube Shorts, Instagram Reels, TikTok, X y Reddit (últimas 24–48 h), identifica el tema de fútbol/Mundial con más tráfico y devuelve exactamente 3 objetos listos para el calendario (slots B, C, D).

> Si la skill no está disponible, lee `tendencias-mundial.md` y ejecuta tú mismo sus instrucciones: busca con WebSearch, evalúa tráfico y genera el output en el formato especificado.

### Paso 3 — Extrae y convierte los 3 objetos a JSON

Del output de la skill, localiza el bloque **"Para pegar en el calendario"** con los 3 objetos JS. Conviértelos a JSON estándar (claves entre comillas dobles, cadenas entre comillas dobles) y escribe el archivo `/tmp/posts_hoy.json`:

```json
{
  "B": {"t":"B","fmt":"...","hook":"...","src":"...","cap":"...","cta":"...","tool":"...","live":true,"copy":true,"mon":false},
  "C": {"t":"C","fmt":"...","hook":"...","src":"...","cap":"...","cta":"...","tool":"...","live":true,"copy":false,"mon":false},
  "D": {"t":"D","fmt":"...","hook":"...","src":"...","cap":"...","cta":"...","tool":"...","live":true,"copy":false,"mon":false}
}
```

Esquema de campos:
| Campo | Descripción |
|-------|-------------|
| `t`   | Slot: `"B"`, `"C"` o `"D"` |
| `fmt` | Formato corto (ej. `"Split debate"`, `"Stat card oscura"`) |
| `hook`| Frase gancho del post, en español |
| `src` | Referencia de estilo (`"@433 style"`, `"@goal style"`, etc.) |
| `cap` | Descripción breve de cómo montarlo |
| `cta` | Llamada a la acción con emoji |
| `tool`| Herramienta + tiempo (`"Canva 5min"`, `"CapCut 5min"`) |
| `live`| `true` si depende de algo de hoy |
| `copy`| `true` solo en B (reactivo viral del día) |
| `mon` | Siempre `false` para estos slots |

### Paso 4 — Actualiza el calendario HTML

```bash
cd /home/user/minuto93
python3 update_calendar.py FECHA_HOY /tmp/posts_hoy.json
```

El script localiza el día con `iso:'FECHA_HOY'` y sustituye los 3 objetos `blank:true` por los nuevos. Si ya estaban rellenos, lo indica y termina sin error.

### Paso 5 — Verifica la integridad del HTML

```bash
python3 -c "
content = open('calendario_viral_mundial_2026_v6.html').read()
assert 'const DAYS = [' in content, 'ERROR: array DAYS desaparecido'
assert content.count(\"iso:'\") > 30, 'ERROR: demasiados días perdidos'
print('HTML válido ✓')
"
```

Si falla, **no hagas commit** y notifica el error al usuario.

### Paso 6 — Commit

```bash
cd /home/user/minuto93
git add calendario_viral_mundial_2026_v6.html
git commit -m "Tendencias FECHA_HOY: huecos B/C/D rellenados"
git push -u origin claude/serene-ramanujan-rfi8z8
```

### Paso 7 — Notifica al usuario

Usa el PushNotification tool (si disponible) con el siguiente resumen:

```
<routine_summary>
Tendencias FECHA_HOY — huecos B/C/D rellenados.

POST B (Reactivo): <hook del post B>
POST C (Carrusel/dato): <hook del post C>
POST D (Meme/debate): <hook del post D>

Fuente dominante: <tema + plataforma con más tráfico>
[Si no hubo tendencia clara]: Relleno con ángulo evergreen — revisa antes de publicar.
</routine_summary>
```

### Paso 8 — Imprime el resumen completo

Aunque no haya herramienta de notificación, siempre imprime en el transcript:

```
=== RESUMEN TENDENCIAS FECHA_HOY ===

POST B — Reactivo
  Hook: ...
  Formato: ...
  Herramienta: ...
  CTA: ...

POST C — Carrusel / dato
  Hook: ...
  Formato: ...
  Herramienta: ...
  CTA: ...

POST D — Meme / debate
  Hook: ...
  Formato: ...
  Herramienta: ...
  CTA: ...

Fuente dominante: ...
Señales de tráfico: ...
```

---

## Reglas invariables

1. **NUNCA** toques los slots A ni E de ningún día.
2. **NUNCA** publiques en redes sociales. Solo editas el HTML local.
3. Si la fecha de hoy no existe en el calendario (antes del 3 jun o después del 19 jul 2026), notifica al usuario y termina limpiamente.
4. Si no hay tendencia clara, rellena con el mejor ángulo evergreen disponible y avísalo explícitamente en el resumen.
5. Si `update_calendar.py` falla, no hagas commit y notifica el error completo.
