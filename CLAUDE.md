# minuto93 — Instrucciones para Claude Code

## Repositorio
Calendario de contenido viral para el Mundial 2026. Branch de desarrollo: `claude/serene-ramanujan-yj62xd`.

## Rutina diaria automatizada (08:00 Europe/Madrid)

Lee `tendencias-mundial.md` para entender el esquema de contenido y la voz de marca antes de generar nada.

### Tarea

1. Calcula la fecha de hoy en formato ISO (YYYY-MM-DD).
2. Busca en la web las tendencias de fútbol y del Mundial 2026 de las últimas 24-48 horas en YouTube Shorts, Instagram Reels, TikTok, X (Twitter) y Reddit. Usa las señales de tráfico reales (vistas, velocidad, cross-plataforma) definidas en `tendencias-mundial.md`.
3. Abre `calendario_viral_mundial_2026_v6.html` y localiza el objeto del array `DAYS` cuyo campo `iso` coincide con la fecha de hoy.
4. Genera 3 objetos de contenido (slots B, C, D) siguiendo EXACTAMENTE el esquema de `tendencias-mundial.md`:
   - `{t:'B', fmt:'...', hook:'...', src:'...', cap:'...', cta:'...', tool:'...', live:true, copy:true, mon:false}` — Reactivo: lo más viral del día.
   - `{t:'C', fmt:'...', hook:'...', src:'...', cap:'...', cta:'...', tool:'...', live:true, copy:false, mon:false}` — Carrusel/dato del tema caliente.
   - `{t:'D', fmt:'...', hook:'...', src:'...', cap:'...', cta:'...', tool:'...', live:true, copy:false, mon:false}` — Meme/debate irónico o polémico.
5. En el HTML, sustituye los 3 objetos `blank:true` del día de hoy por los 3 objetos generados. Elimina `blank:true` y `slot:'...'`. Mantén el orden A, B, C, D, E. No toques ningún otro día ni los posts A y E.
6. Verifica que el array `DAYS` sigue siendo JavaScript válido (usa Node.js para parsear).
7. Haz commit con el mensaje exacto: `Tendencias YYYY-MM-DD: huecos B/C/D rellenados`. NO hagas push.
8. Imprime un resumen de las 3 piezas insertadas para que el usuario las revise.
9. Si no hay tendencia clara, usa el mejor ángulo evergreen y avísalo en el resumen.

### Reglas
- No publiques en ninguna red social. Solo edita el archivo local y haz commit.
- No toques los posts A ni E de ningún día.
- Si el día de hoy ya tiene B, C, D rellenos (sin `blank:true`), informa al usuario y no sobrescribas.
