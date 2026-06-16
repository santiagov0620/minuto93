# minuto93 — Instrucciones para la rutina diaria

## Tarea diaria automática (08:00 Europe/Madrid)

Cada mañana esta sesión programada debe rellenar los 3 huecos B, C, D del calendario
del día en `calendario_viral_mundial_2026_v6.html`.

### Pasos

1. **Calcula la fecha de hoy** en formato ISO (YYYY-MM-DD).

2. **Investiga las tendencias** siguiendo las instrucciones de `tendencias-mundial.md`:
   - Busca en web qué está viral hoy en fútbol / Mundial 2026 (últimas 24-48 h).
   - Prioriza: partido del día > debate activo > evergreen con gancho.
   - Detecta señales concretas: vistas, trending, upvotes — no corazonadas.

3. **Genera 3 objetos** con el esquema exacto del calendario:
   ```
   {t:'B',fmt:'...',hook:'...',src:'...',cap:'...',cta:'...',tool:'...',live:true,copy:true,mon:false}
   {t:'C',fmt:'...',hook:'...',src:'...',cap:'...',cta:'...',tool:'...',live:true,copy:false,mon:false}
   {t:'D',fmt:'...',hook:'...',src:'...',cap:'...',cta:'...',tool:'...',live:true,copy:false,mon:false}
   ```
   - B (Reactivo): lo más viral del día adaptado al español. `copy:true`.
   - C (Carrusel/dato): estadística o dato del tema caliente. `copy:false`.
   - D (Meme/debate): ángulo irónico o polémico. `copy:false`.
   - Campos `src`: `'@433 style'` / `'@goal style'` / `'@brfootball style'` / `'@ftbl style'` / `'@mundofutbol style'`.
   - Campos `tool`: `'Canva 5min'` / `'Canva 8min'` / `'Canva 15min'` / `'CapCut 5min'`.

4. **Abre el calendario** y localiza el objeto de DAYS con `iso == fecha_de_hoy`.

5. **Sustituye** los 3 objetos `blank:true` (t:'B', t:'C', t:'D') por los objetos generados.
   - Elimina `blank:true` y `slot:'...'` del objeto original.
   - No toques t:'A' ni t:'E'. No cambies ningún otro día.

6. **Guarda el archivo**. Haz commit con el mensaje:
   `Tendencias YYYY-MM-DD: huecos B/C/D rellenados`
   NO hagas push ni publiques nada.

7. **Verifica** que el array DAYS no tiene errores de sintaxis (llaves abiertas, comas faltantes).

8. **Imprime un resumen** de las 3 piezas insertadas para revisión humana.

9. **Envía una notificación** con los hooks de los 3 posts para que el usuario los revise.

### Reglas

- No publiques en ninguna red. Solo editas el archivo local y haces commit.
- Si no hay tendencia clara, rellena con el mejor ángulo evergreen y avísalo en el resumen.
- Si la fecha de hoy no existe en DAYS (torneo terminado), notifícalo y no edites nada.
- Los campos `mon` siempre son `false` para los slots B, C, D.
- La voz es: español apasionado, directo, con opinión. Como un amigo que sabe mucho de fútbol.
