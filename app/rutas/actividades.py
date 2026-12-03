"""Rutas HTTP para gestionar actividades y sus preguntas."""

from fastapi import APIRouter, HTTPException, Response, status

from app.esquemas import ActividadEntrada, ActividadRespuesta
from app.rutas.dependencias import DocenteDep, SesionDep
from app.servicios import actividades as servicio_actividades

router = APIRouter(prefix="/api/actividades", tags=["Actividades"])


@router.get("", response_model=list[ActividadRespuesta])
def listar_actividades(sesion: SesionDep) -> list[ActividadRespuesta]:
    """Lista las actividades ordenadas y con sus preguntas."""
    return servicio_actividades.listar_actividades(sesion)


@router.post(
    "",
    response_model=ActividadRespuesta,
    status_code=status.HTTP_201_CREATED,
)
def crear_actividad(
    datos: ActividadEntrada,
    _docente: DocenteDep,
    sesion: SesionDep,
) -> ActividadRespuesta:
    """Crea una actividad con sus preguntas (requiere sesión de docente)."""
    return servicio_actividades.crear_actividad(sesion, datos)


@router.get("/{actividad_id}", response_model=ActividadRespuesta)
def obtener_actividad(
    actividad_id: int,
    sesion: SesionDep,
) -> ActividadRespuesta:
    """Devuelve una actividad o responde 404 si no existe."""
    actividad = servicio_actividades.obtener_actividad(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return actividad


@router.put("/{actividad_id}", response_model=ActividadRespuesta)
def actualizar_actividad(
    actividad_id: int,
    datos: ActividadEntrada,
    _docente: DocenteDep,
    sesion: SesionDep,
) -> ActividadRespuesta:
    """Reemplaza los datos y las preguntas de una actividad."""
    actividad = servicio_actividades.actualizar_actividad(sesion, actividad_id, datos)
    if actividad is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return actividad


@router.delete("/{actividad_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_actividad(
    actividad_id: int,
    _docente: DocenteDep,
    sesion: SesionDep,
) -> Response:
    """Elimina una actividad y sus preguntas."""
    eliminada = servicio_actividades.eliminar_actividad(sesion, actividad_id)
    if not eliminada:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
