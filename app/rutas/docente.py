"""Rutas de API para autenticación del docente."""

from fastapi import APIRouter, HTTPException, Request, Response, status

from app.esquemas import DocenteIngresoEntrada, DocenteRespuesta
from app.rutas.dependencias import SesionDep
from app.servicios import docentes as servicio_docentes

router = APIRouter(tags=["Docente"])


@router.post("/api/docente/ingreso", response_model=DocenteRespuesta)
def ingresar_docente(
    datos: DocenteIngresoEntrada,
    request: Request,
    sesion: SesionDep,
) -> DocenteRespuesta:
    """Autentica al docente y abre su sesión."""
    docente = servicio_docentes.autenticar(sesion, datos.usuario, datos.contrasena)
    if docente is None or docente.id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos.",
        )
    request.session["docente_id"] = docente.id
    return DocenteRespuesta(usuario=docente.usuario)


@router.post("/api/docente/salida", status_code=status.HTTP_204_NO_CONTENT)
def salir_docente(request: Request) -> Response:
    """Cierra la sesión del docente."""
    request.session.pop("docente_id", None)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
