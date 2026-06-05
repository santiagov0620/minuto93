---
description: Rellena los huecos B/C/D del calendario de hoy con tendencias de fútbol/Mundial buscadas en tiempo real
---

Ejecuta la rutina diaria de tendencias del calendario viral Mundial 2026.

## PASO 1 — Fecha de hoy
Calcula la fecha de hoy en la zona horaria Europe/Madrid (formato ISO YYYY-MM-DD).

## PASO 2 — Investigar tendencias (sigue tendencias-mundial.md)
Lee el archivo `tendencias-mundial.md` y ejecuta su flujo de trabajo completo:
- Busca en YouTube Shorts, Instagram Reels, TikTok, X (Twitter) y Reddit las tendencias de fútbol y Mundial 2026 de las últimas 24–48 h.
- Identifica el tema dominante con más tráfico real (volumen × velocidad × cross-plataforma).
- Genera **exactamente 3 opciones** de contenido:
  - **B (Reactivo):** lo más viral del día · `copy:true`, `live:true`
  - **C (Carrusel/dato):** el dato o carrusel del tema caliente · `copy:false`, `live:true`
  - **D (Meme/debate):** el ángulo irónico o polémico · `copy:false`, `live:true`
- Cada objeto debe tener todos estos campos: `t`, `fmt`, `hook`, `src`, `cap`, `cta`, `tool`, `live`, `copy`, `mon`.
- Si no hay tendencia clara, usa el mejor ángulo evergreen e indícalo en el resumen final.

## PASO 3 — Actualizar el calendario
Abre `calendario_viral_mundial_2026_v6.html`:
- Localiza en el array `DAYS` el objeto cuyo `iso` == fecha de hoy.
- En **ese día y solo ese día**, sustituye los 3 objetos con `blank:true` (slots `t:'B'`, `t:'C'`, `t:'D'`) por los 3 objetos reales.
- Elimina `blank:true` y `slot` de cada objeto sustituido.
- Mantén el orden A → B → C → D → E exactamente.
- **Nunca toques `t:'A'` ni `t:'E'`** ni ningún otro día del calendario.
- Guarda el archivo.

## PASO 4 — Verificar y commit
- Verifica que el array JS del HTML no está roto (sintaxis válida).
- Haz commit con el mensaje exacto:
  ```
  Tendencias <YYYY-MM-DD>: huecos B/C/D rellenados
  ```

## PASO 5 — Resumen para revisión
Imprime un resumen con las 3 piezas insertadas: fecha, hook de cada post, formato, herramienta, y si se apoya en tendencia real o evergreen.

---
**REGLAS ABSOLUTAS**
- No publiques en ninguna red social.
- No hagas push al repositorio remoto.
- No toques posts `A` ni `E` de ningún día.
- No modifiques ningún otro día del calendario.
- Respeta el esquema exacto: `t`, `fmt`, `hook`, `src`, `cap`, `cta`, `tool`, `live`, `copy`, `mon`.
