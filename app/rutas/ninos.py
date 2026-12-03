"""Rutas de API para ingreso, consulta y salida del niño."""

from fastapi import APIRouter, HTTPException, Request, Response, status

from app.esquemas import IngresoEntrada, NinoRespuesta
from app.rutas.dependencias import NinoDep, SesionDep
from app.servicios import ninos as servicio_ninos

router = APIRouter(tags=["Niños"])


@router.get("/api/clases/{codigo}/ninos", response_model=list[NinoRespuesta])
def listar_ninos_de_clase(codigo: str, sesion: SesionDep) -> list[NinoRespuesta]:
    """Lista los niños registrados en la clase indicada por su código."""
    ninos = servicio_ninos.listar_ninos_clase(sesion, codigo)
    if ninos is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clase no encontrada.",
        )
    return [NinoRespuesta.model_validate(nino) for nino in ninos]


@router.post("/api/ingreso", response_model=NinoRespuesta)
def ingresar(
    datos: IngresoEntrada,
    request: Request,
    sesion: SesionDep,
) -> NinoRespuesta:
    """Guarda el avatar elegido y abre la sesión del niño."""
    nino = servicio_ninos.ingresar_nino(
        sesion, datos.codigo, datos.nino_id, datos.avatar
    )
    if nino is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="La clase o el niño no corresponden.",
        )
    request.session["nino_id"] = nino.id
    return NinoRespuesta.model_validate(nino)


@router.get("/api/yo", response_model=NinoRespuesta)
def obtener_yo(nino: NinoDep) -> NinoRespuesta:
    """Devuelve los datos del niño autenticado en la sesión."""
    return NinoRespuesta.model_validate(nino)


@router.post("/api/salida", status_code=status.HTTP_204_NO_CONTENT)
def salir(request: Request) -> Response:
    """Cierra la sesión actual del niño."""
    request.session.pop("nino_id", None)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
