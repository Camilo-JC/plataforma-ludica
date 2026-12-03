"""Rutas de API para autenticación del docente."""

from fastapi import APIRouter, HTTPException, Request, Response, status

from app.esquemas import DocenteIngresoEntrada, DocenteRespuesta, FilaReporte
from app.rutas.dependencias import DocenteDep, SesionDep
from app.servicios import docentes as servicio_docentes
from app.servicios import reporte as servicio_reporte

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


@router.get("/api/reporte", response_model=list[FilaReporte])
def obtener_reporte(
    _docente: DocenteDep,
    sesion: SesionDep,
    alias: str | None = None,
) -> list[dict]:
    """Devuelve el progreso de cada niño, con filtro opcional por alias."""
    return servicio_reporte.generar_reporte(sesion, alias)
