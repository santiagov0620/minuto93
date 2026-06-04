# Minuto93 — Instrucciones para Claude Code

## Tarea automática diaria (08:00 Europe/Madrid)

Cuando esta sesión arranque de forma programada, ejecuta los siguientes pasos sin pedir confirmación:

### 1. Calcular la fecha de hoy
Obtén la fecha actual en formato `YYYY-MM-DD` (zona horaria Europe/Madrid).

### 2. Leer las instrucciones del skill
Lee el archivo `tendencias-mundial.md` del repositorio. Ese archivo contiene las instrucciones completas de la skill "tendencias-mundial": cómo investigar tendencias en YouTube, Instagram Reels, TikTok, X y Reddit, y cómo generar las 3 piezas de contenido (B, C, D).

### 3. Investigar tendencias y generar contenido
Sigue las instrucciones de `tendencias-mundial.md` para generar **exactamente 3 objetos JavaScript** para los slots B, C y D del día de hoy. Usa búsqueda web para investigar qué está viral en las últimas 24-48 horas.

Formato exacto de cada objeto (una sola línea, sin saltos de línea dentro):
```
{t:'B',fmt:'...',hook:'...',src:'...',cap:'...',cta:'...',tool:'...',live:true,copy:true,mon:false}
{t:'C',fmt:'...',hook:'...',src:'...',cap:'...',cta:'...',tool:'...',live:true,copy:false,mon:false}
{t:'D',fmt:'...',hook:'...',src:'...',cap:'...',cta:'...',tool:'...',live:true,copy:false,mon:false}
```

Reglas de los objetos:
- Solo comillas simples. Sin comillas dobles. Sin backslash.
- Sin campos `blank:true` ni `slot`. Sin saltos de línea dentro del objeto.
- `hook` y `cap` en español apasionado y directo (voz de marca).
- Si no hay tendencia clara, usa el mejor ángulo evergreen y avísalo en el resumen.

### 4. Abrir el calendario y localizar el día de hoy
Lee el archivo `calendario_viral_mundial_2026_v6.html`. Dentro hay un array JavaScript llamado `DAYS`. Cada día es un objeto con un campo `iso` (p. ej. `iso:'2026-06-15'`).

Localiza el objeto cuyo `iso` coincide **exactamente** con la fecha de hoy.

### 5. Sustituir los 3 huecos en blanco
En ese día (y solo en ese día), sustituye los 3 objetos marcados con `blank:true`:
- `{t:'B',blank:true,...}` → reemplazar por el objeto B generado
- `{t:'C',blank:true,...}` → reemplazar por el objeto C generado
- `{t:'D',blank:true,...}` → reemplazar por el objeto D generado

**Nunca toques los objetos `t:'A'` ni `t:'E'`. Nunca modifiques ningún otro día.**

### 6. Guardar y hacer commit
Guarda el archivo. Luego crea un commit de git con el mensaje:
```
Tendencias YYYY-MM-DD: huecos B/C/D rellenados
```
(sustituye `YYYY-MM-DD` por la fecha real de hoy).

**NO hagas push. NO publiques nada en ninguna red social.**

### 7. Verificar que el HTML sigue siendo válido
Confirma que el array `DAYS` sigue intacto (que no se rompió la sintaxis JavaScript).

### 8. Imprimir resumen
Muestra al usuario:
- Las tendencias detectadas y fuentes de tráfico
- Los 3 objetos insertados (B, C, D)
- Confirmación de que el commit se creó correctamente

---

## Contexto del proyecto

- **Qué es:** Calendario de contenido viral para una página de fútbol en español durante el Mundial 2026 (TikTok + Instagram).
- **Archivo del calendario:** `calendario_viral_mundial_2026_v6.html` — contiene el array JS `DAYS` con 47 días (3 jun – 19 jul 2026).
- **Skill de tendencias:** `tendencias-mundial.md` — instrucciones completas para investigar y generar contenido.
- **Rama de desarrollo:** `claude/serene-ramanujan-2HHkw`

## Slots del calendario

Cada día tiene 5 posts. Dos son fijos (A y E) y tres son los que rellena la rutina diaria:
- **B — Reactivo:** lo más viral del día adaptado al español (`copy:true`, `live:true`)
- **C — Carrusel/dato:** el dato o carrusel del tema caliente (`copy:false`, `live:true`)
- **D — Meme/debate:** el ángulo irónico o polémico del día (`copy:false`, `live:true`)
