# Especificación

## Contexto

Plataforma web lúdica de cursos para niños de 6 a 10 años, enfocada en el curso de **Ciencias** (museo interactivo: seres vivos, cuerpo humano y medio ambiente). Resuelve la necesidad de que los docentes gestionen actividades de evaluación formativa y consulten el avance de su grupo sin requerir cuentas de correo electrónico ni contraseñas para los estudiantes. Los niños ingresan con un código de clase y un avatar, completan actividades agrupadas en misiones y obtienen una insignia al completar todas las actividades de cada misión.

## Historias de usuario

### H1. El docente gestiona las actividades del curso.

Como docente, quiero crear, consultar, actualizar y eliminar actividades con sus preguntas de selección múltiple, para mantener actualizado el contenido del curso de Ciencias.

**Criterios de aceptación**

- Dado que el docente envía una actividad válida con título no vacío, descripción opcional, orden numérico y al menos 5 preguntas (cada una con enunciado, de 3 a 4 opciones y una única `respuesta_correcta` incluida en sus opciones), cuando invoca `POST /api/actividades`, entonces la plataforma almacena la actividad y sus preguntas y responde con código HTTP `201` incluyendo los identificadores asignados.
- Dado que existen actividades registradas, cuando el docente consulta `GET /api/actividades`, entonces recibe código HTTP `200` y la lista de actividades ordenada ascendentemente por el campo `orden`, cada una con sus preguntas asociadas.
- Dado que el docente envía datos inválidos (título vacío, menos de 5 preguntas, una pregunta con menos de 3 o más de 4 opciones, o `respuesta_correcta` ausente en `opciones`), cuando invoca `POST /api/actividades` o `PUT /api/actividades/{id}`, entonces la plataforma rechaza la operación con código HTTP `422`.
- Dado un identificador de actividad inexistente, cuando el docente consulta `GET /api/actividades/{id}`, actualiza con `PUT /api/actividades/{id}` o elimina con `DELETE /api/actividades/{id}`, entonces la plataforma responde con código HTTP `404`.
- Dado un identificador de actividad existente, cuando el docente invoca `DELETE /api/actividades/{id}`, entonces la plataforma elimina la actividad junto con todas sus preguntas asociadas y responde con código HTTP `204`.

### H2. La plataforma inicia con contenido del curso.

Como docente, quiero que la plataforma cargue contenido inicial del curso de Ciencias al arrancar por primera vez, para contar con una clase, niños y actividades listos sin configuración manual previa.

**Criterios de aceptación**

- Dado que la base de datos está vacía (sin registros en la tabla de clases), cuando la aplicación inicia su ciclo de vida (`lifespan`), entonces crea exactamente 1 clase con código de 6 caracteres, 3 niños ficticios asociados a esa clase y 3 actividades de Ciencias con 5 preguntas cada una (15 preguntas en total).
- Dado que la base de datos ya contiene al menos una clase registrada, cuando la aplicación vuelve a iniciar, entonces omite la carga inicial y mantiene exactamente los registros existentes sin duplicarlos.

### H3. El niño entra con el código de la clase, su alias y un avatar.

Como niño, quiero ingresar escribiendo el código de mi clase, eligiendo mi alias y seleccionando un avatar, para acceder a las actividades sin usar correo electrónico ni contraseña.

**Criterios de aceptación**

- Dado que existe una clase con código de 6 caracteres y niños asociados, cuando el niño ingresa el código exacto de la clase, selecciona un alias perteneciente a esa clase y escoge uno de los 6 avatares válidos (`colibri`, `tortuga`, `delfin`, `jaguar`, `buho`, `rana`), entonces la plataforma guarda su avatar seleccionado y muestra las actividades del curso.
- Dado que el niño ingresa un código de clase inexistente o un valor de avatar fuera de los 6 permitidos, cuando intenta ingresar, entonces la plataforma impide el acceso al curso y muestra un mensaje indicando el dato inválido.

### H4. El niño resuelve una actividad y sabe de inmediato si acertó.

Como niño, quiero responder cada pregunta de una actividad y conocer al instante si acerté, para aprender sobre Ciencias mientras avanzo en la misión.

**Criterios de aceptación**

- Dado que el niño está resolviendo una actividad, cuando selecciona y confirma una opción en una pregunta, entonces la interfaz muestra sin recargar ni cambiar de actividad si la opción elegida coincide con `respuesta_correcta` o cuál era la respuesta correcta.
- Dado que el niño responde todas las preguntas de una actividad, cuando finaliza la última pregunta, entonces la plataforma registra un `Intento` con `nino_id`, `actividad_id`, `aciertos`, `total`, `duracion_segundos` y `fecha`, y muestra el porcentaje de aciertos calculado como `(aciertos / total) * 100`.

### H5. La plataforma aplica la regla de la mecánica.

Como niño, quiero que mis actividades completadas sumen al progreso de mi misión y me entreguen su insignia al completarla, para obtener la recompensa sin perderla después.

**Criterios de aceptación**

- Dado una misión del curso, cuando se configura su contenido, entonces agrupa 3 o más actividades y define un nombre y una historia corta.
- Dado que un niño finaliza una actividad, cuando su porcentaje de aciertos es mayor o igual al `60 %` (`(aciertos / total) * 100 >= 60`), entonces esa actividad queda marcada como completada para ese niño; si obtiene menos del `60 %`, la actividad no cuenta como completada.
- Dado que una misión tiene `N` actividades (`N >= 3`) y el niño ha completado `C` actividades distintas de esa misión, cuando consulta su avance, entonces el progreso reportado es `C / N` (por ejemplo, `2 / 3`).
- Dado que el niño completa todas las actividades de la misión (`C == N`), cuando se registra el intento que alcanza la totalidad de actividades, entonces la plataforma otorga la insignia de la misión una sola vez; si el niño vuelve a realizar actividades de esa misión u obtiene menos de `60 %` en un intento posterior, la insignia otorgada no se duplica ni se pierde.

### H6. El docente consulta el progreso de cada niño.

Como docente, quiero ver el resumen de avance de cada niño de mi clase, para hacer seguimiento de quiénes completaron actividades, ganaron la insignia y cuánto tiempo jugaron.

**Criterios de aceptación**

- Dado una clase con niños registrados que tienen uno o más intentos, cuando el docente consulta el progreso de la clase, entonces visualiza por cada niño: la cantidad de actividades completadas sin repetir (intentos con porcentaje `>= 60 %`), el progreso respecto al total de actividades de la misión, si posee la insignia y el tiempo total de juego calculado como la suma de `duracion_segundos` de todos sus intentos.
- Dado un niño registrado en la clase que aún no tiene intentos, cuando el docente consulta el progreso, entonces el niño aparece en el listado con `0` actividades completadas, `0` segundos de tiempo de juego y sin insignia otorgada.

## Requisitos funcionales

| Código | Requisito | Historia |
| --- | --- | --- |
| RF1 | Exponer operaciones `GET`, `POST`, `PUT` y `DELETE` sobre `/api/actividades` para gestionar actividades y sus preguntas en formato JSON. | H1 |
| RF2 | Validar en la API que toda actividad tenga título no vacío, mínimo 5 preguntas, de 3 a 4 opciones por pregunta y `respuesta_correcta` dentro de `opciones`. | H1 |
| RF3 | Ejecutar la carga inicial idempotente al iniciar la aplicación para insertar 1 clase, 3 niños y 3 actividades de Ciencias de 5 preguntas cuando la base de datos esté vacía. | H2 |
| RF4 | Permitir el acceso del niño mediante código de clase de 6 caracteres, selección de alias existente en esa clase y uno de los 6 avatares permitidos (`colibri`, `tortuga`, `delfin`, `jaguar`, `buho`, `rana`). | H3 |
| RF5 | Evaluar cada pregunta seleccionada mostrando acierto o error al instante y registrar un `Intento` completo al finalizar todas las preguntas de la actividad. | H4 |
| RF6 | Evaluar el umbral de `60 %` para marcar una actividad como completada, calcular el progreso `completadas / total` de cada misión (`>= 3` actividades) y otorgar la insignia una sola vez de forma permanente al completar todas sus actividades. | H5 |
| RF7 | Calcular y exponer por cada niño sus actividades completadas únicas, estado de insignia y suma total de `duracion_segundos` de sus intentos. | H6 |

## Requisitos no funcionales

| Código | Requisito | Cómo se verifica |
| --- | --- | --- |
| RNF1 | Persistencia relacional con SQLModel usando SQLite en desarrollo (`sqlite:///./plataforma.db`) y `DATABASE_URL` para PostgreSQL en producción. | Inspección de `app/db.py` y ejecución de `pytest -v`. |
| RNF2 | Respuesta de los endpoints `/api/actividades` en menos de `500 ms` en ejecución local con conjunto inicial de 3 actividades. | Pruebas con `TestClient` en `pytest -v` y prueba manual en `/docs`. |
| RNF3 | Cumplimiento de reglas de estilo y análisis estático sin advertencias ni errores. | Ejecución de `ruff check .` con salida `All checks passed!`. |
| RNF4 | Separación de responsabilidades en capas: `app/rutas/` sin lógica de negocio, `app/servicios/` con la lógica y `app/modelos/` con las tablas SQLModel. | Revisión de estructura de carpetas y archivos en `app/`. |
| RNF5 | Uso exclusivo de variables de entorno para configuración sensible y ausencia de credenciales en el código fuente. | Inspección de archivos fuente y `.env.example`. |

## Casos límite

- **Umbral exacto del 60 %:** en una actividad de 5 preguntas, `3 / 5 = 60 %` marca la actividad como completada; `2 / 5 = 40 %` no la marca como completada.
- **Abandono antes de finalizar:** si el niño sale de una actividad antes de responder todas sus preguntas, no se crea ningún registro `Intento` y el progreso permanece sin cambios.
- **Repetición de actividad completada:** si un niño completa una actividad con `80 %` y luego la repite obteniendo `100 %` o `40 %`, la actividad sigue contando exactamente una vez para el progreso de la misión y la insignia ya ganada no se duplica ni se revoca.
- **Actualización de actividad con `PUT`:** al editar una actividad existente, sus preguntas anteriores se eliminan y reemplazan por completo por la nueva lista validada.
- **Eliminación de actividad con `DELETE`:** al borrar una actividad, se eliminan también todas sus preguntas asociadas para evitar registros huérfanos.
- **Reinicio con base de datos poblada:** al reiniciar la aplicación cuando ya existe al menos una clase, la carga inicial no inserta nuevas clases, niños ni actividades.
- **Código de clase inválido:** un código que no tenga exactamente 6 caracteres o no corresponda a ninguna clase registrada es rechazado sin crear sesión del niño.

## Fuera de alcance

- **Otros tipos de actividad distintos a selección múltiple:** todas las actividades del MVP consisten en preguntas de 3 o 4 opciones con una sola respuesta correcta; actividades de arrastrar y soltar, relacionar columnas, emparejar tarjetas, completar texto libre o audios quedan fuera de alcance.
- **Cuentas con correo y contraseña para niños:** los estudiantes solo ingresan con código de clase, alias y avatar.
- **Autenticación y roles avanzados con JWT/OAuth para docentes** en la etapa inicial de API de actividades.
- **Sincronización offline de intentos parciales** mediante almacenamiento local diferido (IndexedDB / Service Worker background sync).
- **Tableros comparativos entre colegios o exportación a PDF/Excel** de métricas del docente.

## Criterios de terminado

- Especificación aprobada y alineada con `specs/respuestas-cliente.md`.
- Modelos SQLModel (`Clase`, `Nino`, `Actividad`, `Pregunta`, `Intento`) implementados y conectados a la base de datos en `app/db.py` y `app/main.py`.
- Todos los endpoints de `/api/actividades` implementados con separación `rutas` / `servicios` / `modelos` y documentados en `/docs`.
- Carga inicial idempotente funcionando al arranque de la aplicación.
- Todas las pruebas en `pytest -v` (incluyendo las de aceptación) pasando en verde sin modificar archivos dentro de `tests/`.
- Verificación de `ruff check .` superada sin errores y despliegue operativo en Render.

## Dudas abiertas

Las siguientes dudas provenientes de `specs/dudas-encargo.md` no fueron definidas explícitamente en `specs/respuestas-cliente.md` y se resuelven bajo los supuestos indicados para el MVP:

| Duda | Supuesto |
| --- | --- |
| ¿El niño puede repetir una actividad ya completada? | Sí; puede repetirla sin límite y las actividades completadas se cuentan sin repetir para la misión. |
| ¿Existe un límite de tiempo por cada pregunta de la actividad? | No hay límite de tiempo por pregunta en el MVP; solo se registra la duración total del intento en segundos. |
| ¿Qué sucede si se pierde la conexión mientras el niño envía una actividad finalizada? | El intento no se persiste hasta completar la petición HTTP y se muestra un aviso para reintentar al restablecer la conexión. |
| ¿El niño puede cambiar una opción seleccionada antes de confirmarla? | Sí; puede cambiar su selección antes de confirmar la respuesta de cada pregunta. |
| ¿Se muestra una explicación educativa extensa al fallar una pregunta? | En el MVP se muestra de inmediato si acertó y cuál es la respuesta correcta, sin campo de texto explicativo adicional en el modelo de pregunta. |
| ¿Las preguntas se presentan en orden aleatorio o secuencial? | Se presentan en orden secuencial fijo según el orden en que fueron registradas en la actividad. |
