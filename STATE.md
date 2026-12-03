# STATE.md

Estado del proyecto. Léalo al iniciar cada sesión de trabajo y actualícelo al cerrarla.

## Estado actual
Taller 9 completado en su versión `1.0.0`: ingreso del niño con código de clase y avatar (`SessionMiddleware`), pantalla de juego con evaluación en el servidor y hora de Colombia, mecánica de `Misiones e insignias` (umbral 60 % e insignia única), acceso protegido del docente con PBKDF2-SHA256, reporte de progreso con filtro por alias, documentación en `README.md`, `prompts/taller-9-mvp.md` y recorrido de aceptación en Render. `python -m pytest -v` pasa 70 pruebas y `ruff check .` responde `All checks passed!`.

## Decisiones
| Fecha | Decisión | Motivo |
|---|---|---|
| 2026-11-05 | Usar la plantilla del curso con FastAPI | Es el stack definido para el proyecto |
| 2026-11-30 | Separar la API de actividades en esquemas, rutas y servicios | Mantener las validaciones de entrada y la lógica de negocio fuera de las rutas |
| 2026-11-30 | Cargar el contenido inicial solo cuando la tabla Clase está vacía | Evitar duplicados al reiniciar la aplicación o recrear la base de datos |
| 2026-11-30 | Revisar manualmente las 15 preguntas antes de incorporarlas | Confirmar respuestas correctas, distractores coherentes y lenguaje para niños de 6 a 10 años |
| 2026-12-03 | Usar `sa_column=Column(DateTime)` en `Intento.fecha` con hora de Colombia sin tzinfo | Evitar errores de SQLModel al persistir fechas naive en UTC-5 |
| 2026-12-03 | Centralizar `SesionDep`, `nino_actual` y `docente_actual` en `app/rutas/dependencias.py` | Garantizar el override único de `obtener_sesion` en pruebas y respuestas `401` consistentes |
| 2026-12-03 | Autenticar al docente con `pbkdf2_hmac` SHA-256 (600 000 iteraciones) y `hmac.compare_digest` | Evitar dependencias externas y almacenar únicamente hashes con sal aleatoria |

## Siguiente paso
Publicar la etiqueta `v1.0` tras fusionar el PR de la versión 1.0 y ejecutar la verificación final de aceptación en Render.
