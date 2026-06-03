---
name: tendencias-mundial
description: >-
  Investiga qué es tendencia en fútbol y el Mundial 2026 en YouTube, Instagram Reels,
  TikTok, X (Twitter) y Reddit, mide qué tiene más tráfico (vistas, engagement, velocidad
  y presencia en varias plataformas) y devuelve EXACTAMENTE 3 opciones de contenido en
  español, listas para pegar en los huecos del calendario de contenido. Úsala SIEMPRE que
  el usuario pida tendencias de fútbol o del Mundial, "qué se está hablando hoy", "qué está
  viral", "dame opciones/ideas de contenido", el contenido reactivo o el meme del día, o
  rellenar los posts en blanco (Post 2 y Post 4) del calendario — aunque no diga las
  palabras "skill" ni "tendencias".
---

# Tendencias Mundial — radar de contenido viral diario

Esta skill convierte "¿qué está pasando hoy en el fútbol?" en 3 piezas de contenido
accionables para una página de fútbol en español (TikTok + Instagram) durante el Mundial 2026.

El calendario de esta marca deja **3 huecos por día** a propósito para que los rellene esta skill:
- **Post 2 — Reactivo:** lo más viral del día, adaptado al español.
- **Post 3 — Carrusel / dato:** el dato o carrusel del tema caliente del día.
- **Post 4 — Meme / debate:** el ángulo irónico o polémico del día.

Tu trabajo es investigar las tendencias, quedarte con lo que tiene más tráfico real, y
devolver **3 opciones** que encajan 1 a 1 con esos tres huecos (B, C, D). El usuario las revisa y ajusta.

> Antes de generar nada, lee las dos secciones del FINAL de este documento:
> **"PLATAFORMAS"** (dónde y cómo medir el tráfico en cada red) y
> **"FORMATO DEL CALENDARIO + VOZ DE MARCA"** (voz + esquema exacto para pegar en el calendario).
> Son la diferencia entre 3 ideas genéricas y 3 ideas que de verdad están volando hoy.

---

## Flujo de trabajo (3 pasos)

### Paso 1 — Investiga las 5 plataformas (lo que tiene más tráfico)

Busca señales de las últimas **24–48 horas** sobre fútbol y el Mundial 2026 en:
**YouTube (Shorts), Instagram Reels, TikTok, X (Twitter) y Reddit.**

No te quedes con "un tema de fútbol cualquiera": busca el que **más tráfico** tiene ahora.
Mide con estas señales (detalle por plataforma en la sección PLATAFORMAS, abajo):

- **Volumen**: vistas, likes, comentarios, upvotes.
- **Velocidad**: cuánto ha crecido en pocas horas (un clip con 2M en 12h pesa más que 5M en 2 semanas).
- **Saturación cross-plataforma**: si el mismo tema aparece en 3+ redes a la vez, es tendencia real, no ruido de una sola app.
- **Conversación**: en X y Reddit, mira qué genera hilos largos y discusión (eso es oro para el slot de debate).

Usa búsqueda web y, cuando puedas, las páginas/handles de referencia de la marca
(@433, @ftbl, @brfootball, @goal, @mundofutbol) para ver qué formato están reventando hoy.

### Paso 2 — Quédate con la tendencia dominante

De todo lo que encuentres, identifica **1–3 temas dominantes**. Prioriza en este orden:

1. Algo del **Mundial** que esté pasando hoy (gol, polémica, lesión, sorpresa, declaración).
2. Si no hay partido caliente, el **debate** de fútbol más activo del día.
3. Relevancia para la **audiencia hispanohablante** (España + LATAM) — un tema que mueva a esa audiencia vale más que uno anglosajón puro.

Copia el **formato** que está funcionando (split, stat en card oscura, tier list, pregunta directa,
meme con texto), nunca el material con copyright. La marca produce gráficos originales + voz en off.

### Paso 3 — Devuelve EXACTAMENTE 3 opciones (formato fijo)

Usa SIEMPRE esta plantilla de salida, en español:

```
## Radar de tendencias — [fecha de hoy]

**Lo que domina hoy:** [1–2 frases: qué tema/momento está acaparando la conversación de fútbol y en qué plataformas]

**Fuentes de tráfico detectadas:**
- [Plataforma]: [tema] — [señal concreta: ej. "Short con 3,1M en 14h" / "hilo con 8k upvotes" / "trending #2 en X España"]
- [Plataforma]: ...
- [Plataforma]: ...

---

### Opción 1 — [Reactivo · Post 2]
- **Hook:** [frase del post, en español, con gancho]
- **Formato:** [foto+texto / carrusel / clip con voz en off + texto]
- **Por qué ahora:** [la tendencia concreta que la respalda]
- **Caption:** [descripción breve de cómo montarlo]
- **CTA:** [llamada a comentar/guardar/compartir]
- **Herramienta:** [Canva 5–15 min / CapCut / InShot]

### Opción 2 — [Carrusel / dato · Post 3]
- (mismos campos; este suele ser el carrusel de stats/datos del tema caliente, para guardados)

### Opción 3 — [Meme / debate · Post 4]
- (mismos campos; el ángulo irónico o polémico, para comentarios)

---

## Para pegar en el calendario (array DAYS)

Una opción por hueco (B, C, D). Pega los tres:

{t:'B',fmt:'...',hook:'...',src:'...',cap:'...',cta:'...',tool:'...',live:true,copy:true,mon:false},
{t:'C',fmt:'...',hook:'...',src:'...',cap:'...',cta:'...',tool:'...',live:true,copy:false,mon:false},
{t:'D',fmt:'...',hook:'...',src:'...',cap:'...',cta:'...',tool:'...',live:true,copy:false,mon:false},
```

Reglas del bloque para pegar:
- El objeto `B` (reactivo) lleva `copy:true` y `live:true`.
- El objeto `C` (carrusel/dato) lleva `copy:false` y `live:true` si reacciona al tema de hoy.
- El objeto `D` (meme/debate) lleva `copy:false` y `live:true` si reacciona a algo de hoy.
- Quita el `blank:true` y el `slot` del hueco original al sustituirlo: este objeto ya es el contenido real.
- Respeta el esquema y la voz definidos en la sección FORMATO DEL CALENDARIO + VOZ DE MARCA, abajo.

---

## Principios

- **Tráfico real, no corazonadas.** Cada opción debe poder señalar la señal concreta que la respalda (vistas, upvotes, trending). Si no encuentras señal, dilo y baja la confianza, no te lo inventes.
- **Copia el formato, no el contenido.** Adapta la estructura viral al español; el material es original (gráficos + voz en off).
- **Velocidad.** Lo reactivo caduca: prioriza lo de las últimas horas y avisa si algo ya está saturado.
- **Voz de marca.** Español apasionado, directo, con opinión. Detalle en la sección FORMATO DEL CALENDARIO + VOZ DE MARCA, abajo.
- **3 opciones, ni más ni menos.** Una por hueco (B reactivo, C carrusel/dato, D meme). El usuario revisa y ajusta.

---

# PLATAFORMAS

## Plataformas — dónde y cómo medir el tráfico

Objetivo: detectar, en las últimas 24–48 h, el contenido de fútbol / Mundial 2026 con **más
tráfico real**. Para cada plataforma tienes qué buscar, qué señal mirar y queries útiles.
Prioriza temas que aparezcan en **varias** plataformas a la vez: eso es tendencia, no ruido.

## Cómo puntuar (heurística rápida)
Para cada candidato estima: **Volumen** (vistas/likes/upvotes) × **Velocidad** (crecimiento en horas)
× **Cross-plataforma** (en cuántas redes aparece). Un tema medio en 4 redes gana a uno enorme en 1.
Anota siempre la señal concreta ("Short 3M en 14h", "trending #2 X España", "hilo 8k upvotes").

---

## YouTube (Shorts)
- **Buscar:** highlights, reacciones y debate del Mundial; canales de fútbol en español e inglés.
- **Señal:** vistas absolutas + relación vistas/horas desde subida; Shorts que escalan rápido.
- **Queries:** "Mundial 2026 [selección]", "[jugador] gol", "World Cup 2026 reaction", "fútbol shorts hoy".
- **Tip:** ordena por "subidos hoy / esta semana". Un Short con cientos de miles en pocas horas marca el tema del día.

## Instagram Reels
- **Buscar:** feeds de @433, @ftbl, @brfootball, @goal, @mundofutbol y cuentas hispanas top.
- **Señal:** likes + comentarios + "compartidos" si visibles; qué FORMATO repiten varias cuentas a la vez.
- **Tip:** si 3 cuentas grandes publican el mismo ángulo en horas, ese formato está volando → cópialo en español.
- **Atajo de formato:** mira el audio/tendencia que se repite y el tipo de tarjeta (stat oscura, split, pregunta).

## TikTok
- **Buscar:** hashtags del Mundial y de selecciones; sonidos en tendencia de fútbol.
- **Señal:** vistas del sonido, nº de videos usando un formato, velocidad de un hashtag.
- **Queries / hashtags:** #Mundial2026 #WorldCup2026 #futbol #[selección], + el nombre del jugador del día.
- **Tip:** el "sonido en tendencia" + un ángulo de fútbol es la receta de mayor alcance; identifícalo y anótalo.

## X (Twitter)
- **Buscar:** Tendencias/Trending en España y LATAM; cuentas de periodistas y de debate.
- **Señal:** posición en trending, volumen de posts, calidad del debate (no solo el número).
- **Tip:** X es el mejor termómetro de **polémica** → alimenta el slot de meme/debate (Post 4).
- **Queries:** "[jugador]", "[selección] Mundial", "VAR", "árbitro", el tema del partido de hoy.

## Reddit
- **Buscar:** r/soccer, r/futbol, subreddits de selecciones; hilos de partido (match threads).
- **Señal:** upvotes + nº de comentarios en pocas horas; los match threads marcan el momento caliente.
- **Tip:** los comentarios más votados suelen ser hooks o debates ya redactados → mina ideas de ángulo.
- **Queries:** "World Cup 2026", "[match] post match thread", "[jugador]".

---

## Qué hacer si no hay un "tema del día" claro
1. Hay partido hoy → el tema es ese partido (previa, jugador clave, resultado en caliente).
2. No hay partido caliente → coge el **debate** más activo (mejor jugador del torneo, polémica arbitral, una selección que decepciona).
3. Día muerto entre rondas → contenido evergreen con gancho (ranking histórico, "nadie habla de esto", tier list).

Siempre cierra anotando la señal de tráfico de cada fuente: sin señal, baja la confianza y dilo.

---

# FORMATO DEL CALENDARIO + VOZ DE MARCA

## Formato del calendario + voz de marca

Esto define cómo deben salir las 3 opciones para que encajen en el calendario y suenen a la marca.

## Los 3 huecos que rellena la skill
Cada día del calendario tiene 5 posts. 2 son fijos (Post 1 foto+texto de identidad, Post 5 comunidad/POV + monetización).
Los **3 huecos** que rellena esta skill son:

- **Post 2 — slot `B` (Reactivo):** lo más viral del día adaptado al español. `copy:true`, `live:true`.
- **Post 3 — slot `C` (Carrusel / dato):** el dato o carrusel del tema caliente del día (para guardados). `copy:false`, `live:true`.
- **Post 4 — slot `D` (Meme / debate):** el ángulo irónico o polémico del día. `copy:false`, `live:true` si reacciona a hoy.

## Esquema exacto del objeto post (array DAYS)
Cada post del calendario es un objeto en una sola línea con estos campos:

```
{t:'B', fmt:'...', hook:'...', src:'...', cap:'...', cta:'...', tool:'...', live:true, copy:true, mon:false},
```

- `t` — slot/color: `'B'` para reactivo, `'D'` para meme. (Otros: A=foto+texto, C=carrusel, E=comunidad.)
- `fmt` — formato corto (ej. "Split debate", "Stat card oscura", "Carrusel goleadores").
- `hook` — la frase gancho del post, en español. Es lo más importante: directa, con opinión o pregunta.
- `src` — referencia de estilo: `'@433 style'`, `'@goal style'`, `'@brfootball style'`, `'@ftbl style'`, `'@mundofutbol style'` o `'Las 5 cuentas'`.
- `cap` — descripción breve de cómo montarlo (qué imagen, cuántos slides, qué texto).
- `cta` — llamada a la acción (comentar / guardar / compartir / votar), con emoji al inicio.
- `tool` — herramienta + tiempo: "Canva 5min", "Canva 15min", "CapCut 5min", "InShot 5min".
- `live` — `true` si depende de algo que pasa hoy (casi siempre true en estos slots).
- `copy` — `true` si es el "copiar viral del día" (slot B suele ir true).
- `mon` — `false` para estos dos slots (la monetización va en otros posts).

Al sustituir un hueco, **borra** el `blank:true` y el `slot:'...'` del objeto original: tu objeto ya es el contenido real.

## Mapa de qué cuenta copiar según el tipo
- **Reactivo / foto épica** → estilo `@433` o `@goal` (foto + texto bold, card oscura con dato).
- **Stat / dato** → estilo `@goal` o `@ftbl`.
- **Meme / debate / polémica** → estilo `@brfootball` (ironía, split, reacción exagerada).
- **Cultura / fans** → estilo `@mundofutbol` o `@ftbl`.

## Voz de marca
- **Español apasionado y directo.** Opinión clara, sin tono de periódico. Como un amigo que sabe mucho de fútbol.
- **Hooks con gancho:** pregunta directa, dato que sorprende, o afirmación polémica ("X es la mayor decepción del Mundial y los datos lo prueban").
- **Pensado para compartir:** cada post debería dar ganas de mandárselo a alguien o de comentar.
- **Bilingüe cultural:** referencias que conectan con España y LATAM por igual.
- **Formato sobre material:** se copia la estructura viral; el contenido es original (gráficos en Canva + voz en off). Nada de reposts de clips con copyright.

## Ejemplos de hooks que encajan
- Reactivo (B): "El error que va a costar la eliminación y casi nadie está señalando."
- Reactivo (B): "Primer gol del Mundial. Y el dato detrás es una locura."
- Meme (D): "El favorito que prometía vs lo que está dando en el campo."
- Meme (D): "La cara de la afición cuando el VAR anula el gol en el minuto 90."

## Recordatorio del objetivo de negocio
La página es el portfolio que vende el servicio de **gestión/creación de contenido para marcas**.
Los huecos reactivos y de meme no llevan venta directa (`mon:false`), pero su misión es alcance y
comentarios — el combustible que hace crecer la cuenta que luego se enseña a las marcas.
