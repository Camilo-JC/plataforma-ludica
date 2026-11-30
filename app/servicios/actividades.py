"""Lógica de negocio para gestionar actividades y sus preguntas."""

from sqlmodel import Session, select

from app.esquemas import (
    ActividadEntrada,
    ActividadRespuesta,
    PreguntaEntrada,
    PreguntaRespuesta,
)
from app.modelos import Actividad, Pregunta


def _agregar_preguntas(
    sesion: Session, actividad_id: int, preguntas: list[PreguntaEntrada]
) -> None:
    for pregunta in preguntas:
        sesion.add(
            Pregunta(
                enunciado=pregunta.enunciado,
                opciones=pregunta.opciones,
                respuesta_correcta=pregunta.respuesta_correcta,
                actividad_id=actividad_id,
            )
        )


def _crear_respuesta(sesion: Session, actividad: Actividad) -> ActividadRespuesta:
    if actividad.id is None:
        raise RuntimeError("La actividad no tiene un identificador asignado.")

    preguntas = sesion.exec(
        select(Pregunta)
        .where(Pregunta.actividad_id == actividad.id)
        .order_by(Pregunta.id)
    ).all()
    return ActividadRespuesta(
        id=actividad.id,
        titulo=actividad.titulo,
        descripcion=actividad.descripcion,
        orden=actividad.orden,
        preguntas=[PreguntaRespuesta.model_validate(pregunta) for pregunta in preguntas],
    )


def listar_actividades(sesion: Session) -> list[ActividadRespuesta]:
    """Devuelve las actividades ordenadas por su campo orden."""
    actividades = sesion.exec(select(Actividad).order_by(Actividad.orden)).all()
    return [_crear_respuesta(sesion, actividad) for actividad in actividades]


def crear_actividad(
    sesion: Session, datos: ActividadEntrada
) -> ActividadRespuesta:
    """Crea una actividad junto con sus preguntas."""
    actividad = Actividad(
        titulo=datos.titulo,
        descripcion=datos.descripcion,
        orden=datos.orden,
    )
    sesion.add(actividad)
    sesion.flush()
    if actividad.id is None:
        raise RuntimeError("La base de datos no asignó un identificador a la actividad.")
    _agregar_preguntas(sesion, actividad.id, datos.preguntas)
    sesion.commit()
    sesion.refresh(actividad)
    return _crear_respuesta(sesion, actividad)


def obtener_actividad(
    sesion: Session, actividad_id: int
) -> ActividadRespuesta | None:
    """Devuelve una actividad por su identificador, si existe."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return None
    return _crear_respuesta(sesion, actividad)


def actualizar_actividad(
    sesion: Session, actividad_id: int, datos: ActividadEntrada
) -> ActividadRespuesta | None:
    """Reemplaza los datos y las preguntas de una actividad existente."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return None

    actividad.titulo = datos.titulo
    actividad.descripcion = datos.descripcion
    actividad.orden = datos.orden
    preguntas_anteriores = sesion.exec(
        select(Pregunta).where(Pregunta.actividad_id == actividad_id)
    ).all()
    for pregunta in preguntas_anteriores:
        sesion.delete(pregunta)

    _agregar_preguntas(sesion, actividad_id, datos.preguntas)
    sesion.commit()
    sesion.refresh(actividad)
    return _crear_respuesta(sesion, actividad)


def eliminar_actividad(sesion: Session, actividad_id: int) -> bool:
    """Elimina una actividad y sus preguntas; indica si existía."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return False

    preguntas = sesion.exec(
        select(Pregunta).where(Pregunta.actividad_id == actividad_id)
    ).all()
    for pregunta in preguntas:
        sesion.delete(pregunta)
    sesion.delete(actividad)
    sesion.commit()
    return True
