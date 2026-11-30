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