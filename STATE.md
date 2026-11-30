# STATE.md

Estado del proyecto. Léalo al iniciar cada sesión de trabajo y actualícelo al cerrarla.

## Estado actual
Taller 8: especificación del MVP, modelo de datos, API CRUD de actividades y carga inicial de Ciencias implementados en la rama `taller-8/actividades`. El registro de prompts contiene las cuatro secciones del taller. `python -m pytest -v` pasa 21 pruebas y `ruff check .` responde `All checks passed!`. El commit `b8b4035` está publicado en la rama; falta completar la integración mediante pull request y verificar el despliegue.

## Decisiones
| Fecha | Decisión | Motivo |
|---|---|---|
| 2026-11-05 | Usar la plantilla del curso con FastAPI | Es el stack definido para el proyecto |
| 2026-11-30 | Separar la API de actividades en esquemas, rutas y servicios | Mantener las validaciones de entrada y la lógica de negocio fuera de las rutas |
| 2026-11-30 | Cargar el contenido inicial solo cuando la tabla Clase está vacía | Evitar duplicados al reiniciar la aplicación o recrear la base de datos |
| 2026-11-30 | Revisar manualmente las 15 preguntas antes de incorporarlas | Confirmar respuestas correctas, distractores coherentes y lenguaje para niños de 6 a 10 años |

## Siguiente paso
Taller 9: implementar la entrada del niño, la pantalla de juego y la regla de la mecánica, después de completar la integración y publicación del Taller 8.