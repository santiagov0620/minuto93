# Prompt de rutina diaria — minuto93

Ejecuta los siguientes pasos cada vez que se arranque esta sesión programada:

## Contexto
- Calendario de contenido: `calendario_viral_mundial_2026_v6.html` (array JS `DAYS`)
- Instrucciones de tendencias y esquema de objetos: `tendencias-mundial.md`
- Rama git de trabajo: `claude/serene-ramanujan-5ogml0`

## Pasos

1. **Calcula la fecha de hoy** en formato ISO (YYYY-MM-DD) usando la zona horaria Europe/Madrid.

2. **Investiga las tendencias** del día en YouTube Shorts, Instagram Reels, TikTok, X (Twitter) y Reddit:
   - Busca qué está pasando hoy en el Mundial 2026 (goles, polémicas, lesiones, debates virales).
   - Prioriza: (a) algo del Mundial de hoy, (b) debate activo de fútbol, (c) evergreen con gancho.
   - Mide: volumen (vistas/likes), velocidad (crecimiento en horas), presencia cross-plataforma.
   - Para cada tendencia anota la señal concreta (ej. "Short con 2M en 10h", "trending #1 X España").

3. **Genera las 3 piezas** (B, C, D) siguiendo el esquema y la voz de marca de `tendencias-mundial.md`:
   - B — Reactivo: lo más viral del día. `copy:true`, `live:true`.
   - C — Carrusel/dato: el stat o dato del tema caliente. `copy:false`, `live:true`.
   - D — Meme/debate: el ángulo irónico o polémico. `copy:false`, `live:true`.

4. **Abre el calendario** y localiza el objeto de DAYS con `iso == fecha de hoy`.
   - Sustituye los 3 objetos con `blank:true` por los 3 objetos reales.
   - Elimina `blank:true` y `slot` de cada objeto. Respeta el orden A, B, C, D, E.
   - No toques A ni E. No toques ningún otro día.

5. **Guarda el archivo** con la edición.

6. **Commit** con el mensaje: `Tendencias YYYY-MM-DD: huecos B/C/D rellenados`
   - NO hagas push ni publiques nada.

7. **Verifica** que el HTML sigue siendo válido (el array JS no tiene errores de sintaxis).

8. **Imprime un resumen** de las 3 piezas insertadas para que el usuario las revise:
   ```
   ## Radar de tendencias — YYYY-MM-DD

   **Lo que domina hoy:** [1-2 frases]
   **Señales de tráfico detectadas:** [lista por plataforma]

   ### Post B — Reactivo
   Hook: "..."
   Formato: ... | Herramienta: ...
   CTA: ...

   ### Post C — Carrusel/dato
   Hook: "..."
   Formato: ... | Herramienta: ...
   CTA: ...

   ### Post D — Meme/debate
   Hook: "..."
   Formato: ... | Herramienta: ...
   CTA: ...
   ```

## Reglas
- Si no hay tendencia clara: usa el mejor ángulo evergreen y avisa en el resumen.
- NUNCA publiques en redes sociales. Solo editas el archivo local y haces commit.
- NUNCA toques los posts A o E de ningún día.
- NUNCA edites días distintos al día de hoy.
