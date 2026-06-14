# Rutina diaria — Calendario viral Mundial 2026

**Horario:** todos los días a las 08:00 Europe/Madrid  
**Rama:** `claude/serene-ramanujan-n9jaj2`

---

## Tarea diaria (ejecutar en orden)

### 1. Fecha de hoy
Calcula la fecha de hoy en formato ISO `YYYY-MM-DD` (zona horaria Europe/Madrid).

### 2. Investigar tendencias (skill tendencias-mundial)

Lee el archivo `tendencias-mundial.md` del repositorio. Sigue su flujo de trabajo:
- **Paso 1:** Busca en la web las señales de tráfico de las últimas 24-48 h sobre fútbol y el Mundial 2026 en YouTube Shorts, Instagram Reels, TikTok, X (Twitter) y Reddit.
- **Paso 2:** Identifica el tema dominante (partido del día > debate activo > evergreen con gancho).
- **Paso 3:** Genera exactamente **3 opciones** en el esquema del calendario:
  - `B` — Reactivo: lo más viral adaptado al español. `copy:true, live:true`
  - `C` — Carrusel/dato: el dato o carrusel del tema caliente. `copy:false, live:true`
  - `D` — Meme/debate: el ángulo irónico o polémico. `copy:false, live:true`

Cada objeto debe seguir **exactamente** este esquema (sin campos extra, sin `blank`, sin `slot`):
```js
{t:'B',fmt:'...',hook:'...',src:'...',cap:'...',cta:'...',tool:'...',live:true,copy:true,mon:false}
{t:'C',fmt:'...',hook:'...',src:'...',cap:'...',cta:'...',tool:'...',live:true,copy:false,mon:false}
{t:'D',fmt:'...',hook:'...',src:'...',cap:'...',cta:'...',tool:'...',live:true,copy:false,mon:false}
```

### 3. Abrir el calendario

Archivo: `calendario_viral_mundial_2026_v6.html`

Localiza el objeto en el array `DAYS` cuyo campo `iso` coincide con la fecha de hoy.

### 4. Sustituir los huecos B, C, D

En ese día, reemplaza **únicamente** los 3 objetos con `blank:true` (slots `t:'B'`, `t:'C'`, `t:'D'`) por los 3 objetos generados en el paso 2.

Reglas estrictas:
- **No toques** los objetos `t:'A'` ni `t:'E'` — son fijos.
- **Elimina** los campos `blank:true` y `slot:'...'` del original — el nuevo objeto ya es el contenido real.
- **Mantén el orden** A → B → C → D → E dentro del array `posts`.
- **No cambies** ningún otro día del calendario.

### 5. Guardar y hacer commit

Guarda el archivo. Luego:
```bash
git add calendario_viral_mundial_2026_v6.html
git commit -m "Tendencias YYYY-MM-DD: huecos B/C/D rellenados"
git push -u origin claude/serene-ramanujan-n9jaj2
```
(Sustituye `YYYY-MM-DD` por la fecha real de hoy.)

### 6. Verificar el HTML

Comprueba que el array `DAYS` sigue siendo JS válido: los objetos del día de hoy tienen exactamente 5 posts (A, B, C, D, E) y ninguno tiene `blank:true`.

### 7. Imprimir resumen

Muestra al usuario las 3 piezas insertadas con este formato:

```
## Resumen de tendencias — YYYY-MM-DD

**Radar del día:** [qué tema domina y en qué plataformas]

**Post B (Reactivo)**
- Hook: ...
- Formato: ...
- Fuente de tendencia: ...

**Post C (Carrusel/dato)**
- Hook: ...
- Formato: ...
- Fuente de tendencia: ...

**Post D (Meme/debate)**
- Hook: ...
- Formato: ...
- Fuente de tendencia: ...

> ⚠️ Aviso evergreen (si aplica): [descripción si no hay tendencia clara]
```

---

## Reglas invariables

- **No publiques** en ninguna red social. Solo editas el archivo local y haces commit.
- Si no hay tendencia clara del día, rellena con el mejor ángulo evergreen e indícalo en el resumen con `⚠️ Aviso evergreen`.
- Si el día de hoy ya tiene los huecos B/C/D rellenos (no hay `blank:true`), no sobrescribas — notifica al usuario.
- Si hay un error en el HTML tras editar, revíertelo e informa al usuario.
