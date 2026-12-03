# AGENTS.md

Contexto del proyecto para los agentes de IA. Léalo antes de cualquier cambio.

## Proyecto

Plataforma web lúdica de cursos para niños. Curso: Ciencias (seres vivos, cuerpo humano y medio ambiente). Mecánica: Misiones e insignias (la insignia se gana al completar todas las actividades de la misión).
Roles: docente y niño. El niño entra con código de clase y avatar, sin correo.

## Stack

- Python 3.11 o superior, FastAPI, plantillas Jinja2
- SQLModel con SQLite en desarrollo y PostgreSQL al publicar
- pytest con TestClient, Ruff
- GitHub Actions para el CI y Render para el despliegue

## Comandos

- Instalar: `pip install -r requirements-dev.txt`
- Ejecutar: `uvicorn app.main:app --reload`
- Pruebas: `pytest -v`
- Estilo: `ruff check .`

## Estructura

- `app/rutas/`: reciben la petición y llaman a los servicios; sin regla de negocio
- `app/servicios/`: regla de negocio, con pruebas propias
- `app/modelos/`: tablas de SQLModel
- `app/templates/` y `app/static/`: interfaz y PWA
- `tests/`: pruebas; `tests/aceptacion/`: criterios de la especificación

## Convenciones

- Nombres en español, claros y completos.
- Cambios pequeños, una tarea por rama y prueba antes del código.
- Al iniciar cada sesión, leer STATE.md.

## Qué no hacer

- No escribir claves ni contraseñas en el código: se leen de variables de entorno.
- No instalar dependencias sin verificar que existen en pypi.org.
- No modificar ni borrar pruebas para que pasen.
- No usar datos personales reales.
- No hacer commit ni push: los hace el desarrollador.

## Lecciones aprendidas

Cada vez que el agente se equivoque, escriba aquí la regla que evita repetir el error.
- Revisar que los distractores pertenezcan a la categoría indicada por el enunciado, que exista una sola respuesta correcta y que las respuestas correctas no ocupen siempre la misma posición.
- Mantener las líneas de código dentro del límite de Ruff y dividir cadenas largas; ejecutar `ruff check .` después de los cambios.
- Verificar el recuento real de los recursos con el GET antes de reportarlo; no inferirlo solo por el número de solicitudes POST.
- Declarar `Intento.fecha` con `sa_column=Column(DateTime)` al guardar fechas sin zona horaria en hora de Colombia (`timezone(timedelta(hours=-5))`), y compartir `SesionDep` desde `app/rutas/dependencias.py` entre rutas de API y páginas HTML para mantener la compatibilidad con las pruebas en memoria.