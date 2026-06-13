# minuto93 — Calendario Viral Mundial 2026

Página de fútbol en español (TikTok + Instagram) cubriendo el Mundial 2026.
El objetivo es alcance y engagement para después vender servicios de gestión de contenido a marcas.

## Archivos clave

- `calendario_viral_mundial_2026_v6.html` — el calendario de contenido. Contiene el array JS `DAYS` con 47 días (8 pre-lanzamiento + 39 Mundial). Cada día tiene 5 posts (A–E). Los slots B, C, D empiezan vacíos (`blank:true`) y se rellenan cada mañana con la rutina diaria.
- `tendencias-mundial.md` — describe el flujo de trabajo para generar las 3 piezas de contenido diarias (B, C, D), el esquema exacto de los objetos del calendario y la voz de marca.

## Rutina diaria (08:00 Europe/Madrid)

Ver `rutina-prompt.md` para las instrucciones completas de la tarea que se ejecuta cada mañana.

## Reglas absolutas

- Los slots A y E de cada día son FIJOS. Nunca se modifican.
- Solo editar el día de hoy (por fecha ISO). Nunca tocar días pasados ni futuros.
- Después de editar, hacer commit. NUNCA hacer push ni publicar en redes.
- Formato de commit: `Tendencias YYYY-MM-DD: huecos B/C/D rellenados`
