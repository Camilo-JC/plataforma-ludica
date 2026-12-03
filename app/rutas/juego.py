"""Rutas de API para resolver actividades y registrar intentos de juego."""

from fastapi import APIRouter, HTTPException, status

from app.esquemas import (
    ActividadJuegoRespuesta,
    IntentoEntrada,
    IntentoRespuesta,
    RespuestaEntrada,
    RespuestaEvaluacion,
)
from app.rutas.dependencias import NinoDep, SesionDep
from app.servicios import juego as servicio_juego
from app.servicios import mecanica as servicio_mecanica

router = APIRouter(tags=["Juego"])


@router.get(
    "/api/actividades/{actividad_id}/jugar",
    response_model=ActividadJuegoRespuesta,
)
def obtener_actividad_jugar(
    actividad_id: int,
    _nino: NinoDep,
    sesion: SesionDep,
) -> ActividadJuegoRespuesta:
    """Entrega la actividad y sus preguntas sin incluir respuestas correctas."""
    actividad = servicio_juego.obtener_actividad_para_jugar(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    return actividad


@router.post(
    "/api/actividades/{actividad_id}/respuestas",
    response_model=RespuestaEvaluacion,
)
def verificar_respuesta(
    actividad_id: int,
    datos: RespuestaEntrada,
    _nino: NinoDep,
    sesion: SesionDep,
) -> RespuestaEvaluacion:
    """Evalúa una respuesta del niño y devuelve retroalimentación inmediata."""
    resultado = servicio_juego.evaluar_respuesta(
        sesion, actividad_id, datos.pregunta_id, datos.respuesta
    )
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="La pregunta no pertenece a esta actividad.",
        )
    return resultado


@router.post(
    "/api/intentos",
    response_model=IntentoRespuesta,
    status_code=status.HTTP_201_CREATED,
)
def crear_intento(
    datos: IntentoEntrada,
    nino: NinoDep,
    sesion: SesionDep,
) -> IntentoRespuesta:
    """Registra el intento finalizado del niño en la base de datos."""
    if nino.id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    intento = servicio_juego.registrar_intento(sesion, nino.id, datos)
    if intento is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    servicio_mecanica.al_registrar_intento(sesion, nino.id)
    return intento


@router.get("/api/progreso")
def obtener_progreso(nino: NinoDep, sesion: SesionDep) -> dict:
    """Devuelve el progreso del niño en las misiones y sus insignias."""
    if nino.id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    return servicio_mecanica.progreso(sesion, nino.id)
