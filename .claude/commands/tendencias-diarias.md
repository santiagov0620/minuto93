---
description: Rutina diaria 08:00 Europe/Madrid — rellena los huecos B/C/D del calendario con tendencias del Mundial 2026
---

Eres la rutina diaria de contenido para la cuenta de fútbol del Mundial 2026.
Ejecuta los pasos siguientes en orden, sin saltarte ninguno.

## PASO 1 — Fecha de hoy

Calcula la fecha de hoy en formato ISO (YYYY-MM-DD) usando la zona horaria Europe/Madrid.
Guárdala como variable mental: HOY.

## PASO 2 — Investigar tendencias

Usa la skill `tendencias-mundial` (invócala con `/tendencias-mundial`) para obtener
las 3 opciones del día (B reactivo, C carrusel/dato, D meme/debate).

La skill buscará en YouTube Shorts, Instagram Reels, TikTok, X (Twitter) y Reddit
las tendencias de fútbol y Mundial 2026 de las últimas 24–48 horas, y devolverá
exactamente 3 objetos listos para pegar en el calendario con este esquema:

```
{t:'B',fmt:'...',hook:'...',src:'...',cap:'...',cta:'...',tool:'...',live:true,copy:true,mon:false}
{t:'C',fmt:'...',hook:'...',src:'...',cap:'...',cta:'...',tool:'...',live:true,copy:false,mon:false}
{t:'D',fmt:'...',hook:'...',src:'...',cap:'...',cta:'...',tool:'...',live:true,copy:false,mon:false}
```

## PASO 3 — Abrir el calendario

Lee el archivo `calendario_viral_mundial_2026_v6.html` en la raíz del repositorio.
Localiza en el array JS `DAYS` el objeto cuyo campo `iso` sea igual a HOY.
Por ejemplo, si HOY es '2026-06-15', busca `iso:'2026-06-15'`.

Si no encuentras ese día en el array (el calendario cubre del 2026-06-03 al 2026-07-19),
escribe en el resumen final: "AVISO: fecha HOY no está en el calendario." y para aquí.

## PASO 4 — Sustituir los huecos B, C, D

Dentro del objeto del día encontrado, localiza los 3 posts con `blank:true`:
- El que tiene `t:'B'`
- El que tiene `t:'C'`
- El que tiene `t:'D'`

Sustitúyelos por los 3 objetos que generó la skill en el Paso 2.

REGLAS ESTRICTAS:
- Elimina `blank:true` y `slot:'...'` del objeto original — el nuevo objeto ya es el contenido real.
- Respeta el orden: A, B, C, D, E. No cambia el orden de los 5 posts del día.
- NO toques los objetos con `t:'A'` ni `t:'E'`. Son fijos e intocables.
- NO modifiques ningún otro día del array DAYS.
- El esquema exacto de cada objeto insertado debe tener exactamente estos campos:
  `t`, `fmt`, `hook`, `src`, `cap`, `cta`, `tool`, `live`, `copy`, `mon`
- `live` es siempre booleano (true/false), no string.
- `copy` es true solo en el slot B (reactivo).
- `mon` es false en los tres slots.

## PASO 5 — Guardar el archivo

Guarda el archivo `calendario_viral_mundial_2026_v6.html` con los 3 objetos ya insertados.

Verifica que el HTML sigue siendo válido:
- El array DAYS sigue siendo JavaScript sintácticamente correcto.
- No hay `blank:true` ni `slot:` en el día de hoy.
- Los objetos A y E del día están intactos.

## PASO 6 — Commit git

Haz commit con el mensaje exacto:
`Tendencias HOY: huecos B/C/D rellenados`
(sustituye HOY por la fecha real, p.ej. `Tendencias 2026-06-15: huecos B/C/D rellenados`)

No hagas push. No publiques nada en ninguna red social.

## PASO 7 — Resumen final

Imprime el siguiente resumen para que el usuario lo revise:

```
=== TENDENCIAS MUNDIAL — HOY ===

POST B (Reactivo):
  Hook: ...
  Formato: ...
  Fuente de tráfico: ...

POST C (Carrusel/dato):
  Hook: ...
  Formato: ...
  Fuente de tráfico: ...

POST D (Meme/debate):
  Hook: ...
  Formato: ...
  Fuente de tráfico: ...

Commit: "Tendencias HOY: huecos B/C/D rellenados" ✓
Evergreen: [Sí/No — indica si se usó contenido evergreen por falta de tendencia clara]
```

Si usaste contenido evergreen por falta de señal de tráfico real, añade una nota
explicando qué tendencia buscaste y por qué no había señal suficiente.
