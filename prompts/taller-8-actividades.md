# Prompts del Taller 8: Actividades y modelo de datos

## Especificación

**Objetivo:** redactar la especificación completa del MVP en `specs/spec.md` para el curso de Ciencias con la mecánica Misiones e insignias, integrando las 6 historias H1-H6, sus criterios Dado/Cuando/Entonces, requisitos verificables, fuera de alcance y dudas abiertas con supuestos, respetando la prevalencia de `specs/respuestas-cliente.md`.

**Herramienta y modelo:** Antigravity (Gemini)

**Prompt:**
```text
Lee AGENTS.md, specs/dudas-encargo.md, specs/respuestas-cliente.md y specs/spec.md (si hay contradicción, prevalece respuestas-cliente.md).
Incluye exactamente las 6 historias H1 a H6 con al menos 2 criterios Dado/Cuando/Entonces cada una y sin términos vagos (rápido, fácil, adecuado).
En H5 usa los valores exactos de la mecánica (60 %, 3 o más actividades, insignia única que no se pierde).
Deja únicamente preguntas de 3 o 4 opciones con una sola respuesta correcta y mueve los demás tipos de actividad a Fuera de alcance.
Agrega las dudas sin respuesta del cliente en Dudas abiertas con su supuesto, renombrando la columna a Supuesto.
Antes de editar specs/spec.md, muestra el resumen de las 6 historias y espera mi aprobación.
```

**Resultado:** Se actualizó `specs/spec.md` con las 6 historias H1-H6 verificables, requisitos funcionales y no funcionales medibles, casos límite, fuera de alcance, criterios de terminado y 6 dudas abiertas con supuesto.

## Modelo de datos

**Objetivo:** definir los 5 modelos SQLModel (`Clase`, `Nino`, `Actividad`, `Pregunta`, `Intento`) en `app/modelos/__init__.py`, la conexión y sesión de base de datos en `app/db.py`, el `lifespan` en `app/main.py` y el diagrama `erDiagram` en `specs/plan.md`.

**Herramienta y modelo:** Antigravity (Gemini)

**Prompt:**
```text
Crea el modelo de datos en SQLModel respetando el contrato exacto (sin tildes ni ñ):
1. app/modelos/__init__.py con Clase, Nino, Actividad, Pregunta (opciones con Column(JSON)) e Intento.
2. app/db.py con motor leyendo DATABASE_URL (por defecto sqlite:///./plataforma.db), crear_tablas() y obtener_sesion().
3. app/main.py con lifespan llamando a crear_tablas() y conservando routers y /static.
4. specs/plan.md con diagrama erDiagram en Mermaid usando tipos simples int, str, datetime, sin tildes, ñ, | ni corchetes.
Antes de modificar archivos, muestra el plan con rutas completas y espera mi aprobación.
```

**Resultado:** Se crearon las 5 tablas SQLModel y la conexión en `app/db.py`, se verificaron las sentencias `CREATE TABLE` con `echo=True`, `pytest -v` (7 passed), `ruff check .` (All checks passed!) y el diagrama ER en `specs/plan.md`.

## API de actividades

**Objetivo:** implementar el CRUD de actividades y sus preguntas hasta que pasen las pruebas de aceptación.

**Herramienta y modelo:** Copilot Fusion (gpt-6-luna)

**Prompt:**
```text
Implementa según tests/aceptacion/test_actividades.py:
- GET /api/actividades: 200, lista ordenada por orden, cada una con sus preguntas.
- POST /api/actividades: 201, devuelve actividad con su id y el id de cada pregunta.
- GET /api/actividades/{id}: 200 o 404.
- PUT /api/actividades/{id}: 200 o 404; reemplaza titulo, descripcion, orden y las preguntas anteriores.
- DELETE /api/actividades/{id}: 204 o 404; elimina también sus preguntas.
- Validación Pydantic (422): titulo vacío, menos de 5 preguntas, pregunta con menos de 3 o más de 4 opciones, o respuesta_correcta no presente en opciones.

Arquitectura: lógica en app/servicios/actividades.py, rutas en app/rutas/actividades.py con tags=["Actividades"] y Annotated[Session, Depends(obtener_sesion)], esquemas Pydantic y registro del router en app/main.py.
No modifiques archivos de tests ni agregues dependencias.
```

**Resultado:** Se implementó el CRUD y las validaciones. Pasaron las 19 pruebas (12 de aceptación y 7 iniciales) y `ruff check .` respondió `All checks passed!`. En `/docs`, POST respondió 201 y GET respondió 200. Se repitió POST y el GET mostró cuatro actividades; la base local se eliminará en la Actividad 5 según la guía.

## Contenido inicial

**Objetivo:** cargar una clase, tres niños ficticios y tres actividades de Ciencias con cinco preguntas cada una.

**Herramienta y modelo:** Copilot Fusion (gpt-6-luna)

**Prompt:**
```text
Propón 1 clase (código de 6 caracteres), 3 niños ficticios con alias de animales (no nombres de personas) y avatares válidos (colibri, tortuga, delfin, jaguar, buho, rana), y 3 actividades de Ciencias (con descripción y 5 preguntas cada una, 15 en total, 3-4 opciones, lenguaje para niños de 6 a 10 años).
Muestra las 3 actividades y las 15 preguntas completas para que yo las revise una por una sin IA y llene mi tabla de revisión antes de escribir código.
Tras mi aprobación, crea app/datos_iniciales.py con cargar_datos_iniciales(sesion) idempotente (solo inserta si la tabla Clase está vacía) y llámala en el lifespan de app/main.py después de crear_tablas().
No modifiques archivos de tests ni agregues dependencias.

Correcciones de la revisión humana:
1. En la pregunta 1, reemplaza las opciones que no eran seres vivos por tres seres vivos, manteniendo Árbol como respuesta correcta.
2. Mezcla el orden de las opciones para que la respuesta correcta no aparezca siempre en la primera posición.
```

**Resultado:** Se revisaron las 15 preguntas manualmente. Se corrigieron las opciones de la pregunta 1 porque los distractores originales no eran seres vivos y se mezcló la posición de las respuestas correctas en las 15 preguntas. La carga inicial quedó idempotente; las 21 pruebas pasaron, Ruff respondió `All checks passed!` y `/api/actividades` mantuvo tres actividades tras dos arranques.