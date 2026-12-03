"""Lógica de negocio para jugar actividades, evaluar respuestas y registrar intentos."""

from sqlmodel import Session, select

from app.esquemas import (
    ActividadJuegoRespuesta,
    IntentoEntrada,
    IntentoRespuesta,
    PreguntaJuegoRespuesta,
    RespuestaEvaluacion,
)
from app.modelos import Actividad, Intento, Pregunta
from app.servicios.fechas import ahora_colombia


def obtener_actividad_para_jugar(
    sesion: Session, actividad_id: int
) -> ActividadJuegoRespuesta | None:
    """Devuelve la actividad con sus preguntas sin exponer la respuesta correcta."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None or actividad.id is None:
        return None
    preguntas = sesion.exec(
        select(Pregunta)
        .where(Pregunta.actividad_id == actividad.id)
        .order_by(Pregunta.id)
    ).all()
    return ActividadJuegoRespuesta(
        id=actividad.id,
        titulo=actividad.titulo,
        descripcion=actividad.descripcion,
        preguntas=[PreguntaJuegoRespuesta.model_validate(p) for p in preguntas],
    )


def evaluar_respuesta(
    sesion: Session, actividad_id: int, pregunta_id: int, respuesta: str
) -> RespuestaEvaluacion | None:
    """Evalúa si la opción elegida coincide con la respuesta correcta de la pregunta."""
    pregunta = sesion.get(Pregunta, pregunta_id)
    if pregunta is None or pregunta.actividad_id != actividad_id:
        return None
    return RespuestaEvaluacion(
        correcta=respuesta == pregunta.respuesta_correcta,
        respuesta_correcta=pregunta.respuesta_correcta,
    )


def calcular_porcentaje(aciertos: int, total: int) -> int | float:
    """Calcula el porcentaje de aciertos sobre 100."""
    if (aciertos * 100) % total == 0:
        return (aciertos * 100) // total
    return round((aciertos / total) * 100, 1)


def registrar_intento(
    sesion: Session, nino_id: int, datos: IntentoEntrada
) -> IntentoRespuesta | None:
    """Guarda un intento completado del niño para una actividad existente."""
    actividad = sesion.get(Actividad, datos.actividad_id)
    if actividad is None:
        return None

    intento = Intento(
        nino_id=nino_id,
        actividad_id=datos.actividad_id,
        aciertos=datos.aciertos,
        total=datos.total,
        duracion_segundos=datos.duracion_segundos,
        fecha=ahora_colombia(),
    )
    sesion.add(intento)
    sesion.commit()
    sesion.refresh(intento)
    if intento.id is None:
        raise RuntimeError("La base de datos no asignó un identificador al intento.")

    return IntentoRespuesta(
        id=intento.id,
        actividad_id=intento.actividad_id,
        aciertos=intento.aciertos,
        total=intento.total,
        porcentaje=calcular_porcentaje(intento.aciertos, intento.total),
        fecha=intento.fecha,
    )
