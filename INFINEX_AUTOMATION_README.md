# INFINEX — Dos carruseles diarios en Instagram

Software de publicaciones orgánicas de @infinex_2025, sin relación con AUTOIMPORT.

- **09:00 y 17:00 Europe/Madrid:** un carrusel diferente por franja, con tres fotografías con licencia comercial.
- **09:15 y 17:15 Europe/Madrid:** consulta independiente para confirmar el resultado.
- GitHub Actions realiza el trabajo sin necesidad de encender el PC o tener abierto ChatGPT.
- Horarios planificados, no garantizados al minuto: GitHub puede retrasar u omitir alguna ejecución.
- Secreto GitHub Actions `INFINEX_IG_TOKEN` protegido; no escribir credenciales en archivos, historial o logs.
- Logo INFINEX original completo en esquina; colores negro, blanco y naranja.
- Fotos de Pexels con origen/licencia documentados; jamás presentarlas como obras reales de INFINEX.
- Registros independientes `records/YYYY-MM-DD_09.json` y `records/YYYY-MM-DD_17.json`.
- Archivos de imagen independientes `assets/daily/YYYY-MM-DD/09/` y `/17/`.
- Si Meta genera resultado incierto, no repetir el POST automáticamente. No mezclar cuentas ni tokens de AutoImport.
- `workflow_dispatch` permite `dry_run` (por defecto), `publish` y `verify`, seleccionando franja 09 o 17.
- La primera ejecución automática real en cada franja y su comprobación posterior siguen pendientes de prueba.


## Norma de diseño vigente 17/12/2026
Desde las siguientes fechas no se insertan pies de procedencia IA/Pexels/obra no real en las imágenes ni vídeos. Mantener el logo, titulares, información comercial y CTA; en propuestas de transformación identificar la fase como PROPUESTA. Mantener las fuentes y licencias en los manifiestos y aclaraciones necesarias en la descripción de Instagram. Para fechas >= 18/12/2026, comprobar cada render o vídeo final de verdad y registrar `footer_review` con `status: APPROVED_NO_IMAGE_FOOTER`, `sha256` como lista en orden de los SHA finales y `reason` como motivo de revisión real. No modificar aprobaciones o archivos de fechas publicadas. El control es una revisión visual trazable, no OCR automático.


## Norma vinculante de fotografía natural — 17/12/2026 (vigente desde 18/12)
Mantener idéntica plantilla aprobada: logotipo original, colores, textos útiles y CTA; no modificar publicaciones anteriores. Priorizar fotos propias autorizadas y archivo con licencia cuando sean adecuadas. En generación original, tratar cada imagen como fotografía documental de una estructura plausible en entorno real cotidiano: cámara a altura humana, óptica rectilínea natural (35–50 mm equivalente), perspectiva y escala creíbles, luz ambiente y sombras físicamente coherentes, exposición moderada, textura metálica y materiales legibles, tornillos/anclajes, bisagras, uniones y soldaduras constructivamente posibles, pequeñas irregularidades naturales, fondo ordinario. Evitar CGI/render, HDR exagerado, brillos plásticos, simetría perfecta, bordes excesivamente pulidos, patrones repetidos, artefactos de anatomía y logos o texto inventado. No simular defectos graves ni presentar ejemplos como una obra efectivamente ejecutada. Revisar la fuente y el archivo final; cada pieza debe ser realmente distinta del histórico. Si se ve artificial o hay duda material, rechazar, buscar/generar alternativa y repetir revisión; en Reels inspeccionar fotogramas separados, continuidad y movimiento natural.

Antes de publicar, la inspección visual real de TODAS las piezas finales deberá registrar en el manifiesto `realism_review`: `status: APPROVED_NATURAL_PHOTOGRAPHIC_REALISM`, `sha256` listado de hashes finales en orden, `items` con un objeto por archivo: `sha256`, `decision: APPROVED`, `natural_light_and_color`, `realistic_materials_and_textures`, `plausible_geometry_and_scale`, `no_obvious_synthetic_artifacts`, `natural_real_world_context` verdaderos después de inspección real y `reason` observaciones específicas (mín. 35 caracteres, no una aprobación genérica). Para Reels añadir `temporal_consistency: true` tras examinar varios momentos. El validador comprueba evidencia y vínculo SHA, no reconoce por sí mismo imágenes artificiales; nunca marcar una revisión sin hacerla. Conservar origen/licencia/SHA internos, etiqueta nativa de Instagram cuando proceda y el control no-footer vigente. No añadir frases de generado con IA en la composición ni en la descripción comercial. Mantener el horario y la reserva existentes, sin nuevos servicios/pagos.
