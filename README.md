# Plataforma lúdica de cursos para niños

## Descripción

Plataforma web lúdica orientada al curso de **Ciencias** (seres vivos, cuerpo humano y medio ambiente) con la mecánica de **Misiones e insignias**. Permite que docentes gestionen actividades de evaluación formativa y consulten el avance del grupo, y que niños de 6 a 10 años ingresen con código de clase, alias y avatar sin requerir correo electrónico ni contraseña, completando misiones para obtener su insignia.

## Funcionalidades

- **H1. Gestión de actividades del docente:** creación, consulta, actualización y eliminación de actividades con preguntas de selección múltiple (3 a 4 opciones) desde la API protegida por sesión docente.
- **H2. Carga inicial del curso:** inserción idempotente al arrancar de una clase (`CIE826`), tres estudiantes iniciales, una misión de Ciencias y tres actividades con cinco preguntas cada una.
- **H3. Ingreso del niño sin correo:** acceso mediante código de clase, selección de alias perteneciente al grupo y elección de uno de los seis avatares válidos.
- **H4. Pantalla de juego y retroalimentación inmediata:** presentación secuencial de preguntas con validación en el servidor, retroalimentación instantánea y registro de intentos en hora de Colombia.
- **H5. Regla de Misiones e insignias:** marcación de actividades completadas a partir del `60 %` de aciertos, cálculo de avance por misión y otorgamiento único y permanente de la insignia al completar todas sus actividades.
- **H6. Reporte de progreso del docente:** consulta por estudiante de intentos realizados, actividades distintas completadas y tiempo total de juego en minutos, con filtro por alias.

## Requisitos

- Python 3.11 o superior.
- Dependencias de ejecución declaradas en `requirements.txt` (`fastapi`, `uvicorn`, `jinja2`, `python-multipart`, `sqlmodel`, `itsdangerous`).
- Dependencias de desarrollo y verificación declaradas en `requirements-dev.txt` (`pytest`, `httpx`, `ruff`, `pre-commit`).
- Variables de entorno recomendadas: `SECRET_KEY` para firmar cookies de sesión, `DOCENTE_CONTRASENA` para crear el usuario inicial `docente`, y `DATABASE_URL` (por defecto `sqlite:///./plataforma.db`).

## Ejecución local

En PowerShell, dentro de la raíz del repositorio:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

Definir las variables de entorno en memoria e iniciar el servidor local:

```powershell
$env:SECRET_KEY = "[clave secreta de sesion]"
$env:DOCENTE_CONTRASENA = "[contraseña del docente]"
uvicorn app.main:app --reload
```

La aplicación queda disponible en `http://127.0.0.1:8000` y la documentación interactiva OpenAPI en `http://127.0.0.1:8000/docs`.

## Pruebas

Para ejecutar el conjunto completo de pruebas unitarias y de aceptación, junto con la verificación de estilo:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pytest -v
ruff check .
```

## Despliegue

El repositorio cuenta con integración continua en `.github/workflows/ci.yml` que ejecuta `ruff check .`, `pytest -v` y verifica el arranque del endpoint `/salud` en cada pull request y push hacia `main`. El despliegue continuo en Render utiliza `render.yaml` (`autoDeployTrigger: checksPass`) con `SECRET_KEY` generada automáticamente y la variable `DOCENTE_CONTRASENA` configurada en las variables de entorno del servicio en Render.

## Dirección pública

https://plataforma-ludica-4yc2.onrender.com

## Limitaciones conocidas

- En el plan gratuito de Render la base de datos SQLite reside en un almacenamiento temporal que se reinicia con cada despliegue o al reactivarse tras un periodo de inactividad; en ese caso se pierden los intentos registrados y se recrean automáticamente el contenido inicial y el usuario docente.
- El endpoint `GET /api/actividades` es público y expone las respuestas correctas de las preguntas registradas, aunque la pantalla de juego consume `GET /api/actividades/{id}/jugar`, que omite dichas respuestas.
- El conteo de aciertos y duración enviado al finalizar una actividad mediante `POST /api/intentos` es reportado por el cliente del navegador.
