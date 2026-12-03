"""Páginas HTML de la aplicación."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, Request, status
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app import proyecto
from app.modelos import Docente, Nino
from app.rutas.dependencias import SesionDep
from app.servicios import actividades as servicio_actividades
from app.servicios import docentes as servicio_docentes
from app.servicios import mecanica as servicio_mecanica
from app.servicios import ninos as servicio_ninos
from app.servicios import reporte as servicio_reporte

CARPETA_APP = Path(__file__).resolve().parent.parent
plantillas = Jinja2Templates(directory=CARPETA_APP / "templates")

router = APIRouter(include_in_schema=False)


@router.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    return plantillas.TemplateResponse(
        request,
        "inicio.html",
        {
            "aprendiz": proyecto.APRENDIZ,
            "curso": proyecto.CURSO,
            "mecanica": proyecto.MECANICA,
            "version": proyecto.VERSION,
        },
    )


@router.get("/entrar", response_class=HTMLResponse)
def pagina_entrar(request: Request):
    """Muestra el formulario para escribir el código de la clase."""
    return plantillas.TemplateResponse(
        request,
        "entrar.html",
        {"codigo": "", "error": None},
    )


@router.post("/entrar")
def enviar_codigo_clase(
    request: Request,
    codigo: Annotated[str, Form()] = "",
):
    """Normaliza el código a mayúsculas y redirige a la selección de alias y avatar."""
    codigo_limpio = codigo.strip().upper()
    if not codigo_limpio:
        return plantillas.TemplateResponse(
            request,
            "entrar.html",
            {"codigo": "", "error": "Escribe el código de tu clase."},
        )
    return RedirectResponse(
        url=f"/entrar/{codigo_limpio}",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.get("/entrar/{codigo}", response_class=HTMLResponse)
def pagina_elegir_nino(
    request: Request,
    codigo: str,
    sesion: SesionDep,
):
    """Muestra los alias de la clase y los seis avatares disponibles."""
    codigo_limpio = codigo.strip().upper()
    ninos = servicio_ninos.listar_ninos_clase(sesion, codigo_limpio)
    if ninos is None:
        return plantillas.TemplateResponse(
            request,
            "entrar.html",
            {
                "codigo": codigo_limpio,
                "error": f"No encontramos una clase con el código {codigo_limpio}.",
            },
        )
    return plantillas.TemplateResponse(
        request,
        "elegir.html",
        {
            "codigo": codigo_limpio,
            "ninos": ninos,
            "avatares": servicio_ninos.AVATARES,
            "nombres_avatares": servicio_ninos.NOMBRES_AVATARES,
            "error": None,
        },
    )


@router.post("/entrar/{codigo}")
def confirmar_ingreso_nino(
    request: Request,
    codigo: str,
    sesion: SesionDep,
    nino_id: Annotated[int, Form()],
    avatar: Annotated[str, Form()],
):
    """Guarda el avatar, abre la sesión del niño y redirige al juego."""
    codigo_limpio = codigo.strip().upper()
    if avatar not in servicio_ninos.AVATARES:
        ninos = servicio_ninos.listar_ninos_clase(sesion, codigo_limpio)
        if ninos is None:
            return plantillas.TemplateResponse(
                request,
                "entrar.html",
                {"codigo": codigo_limpio, "error": "Código de clase inválido."},
            )
        return plantillas.TemplateResponse(
            request,
            "elegir.html",
            {
                "codigo": codigo_limpio,
                "ninos": ninos,
                "avatares": servicio_ninos.AVATARES,
                "nombres_avatares": servicio_ninos.NOMBRES_AVATARES,
                "error": "Elige uno de los 6 avatares disponibles.",
            },
        )

    nino = servicio_ninos.ingresar_nino(sesion, codigo_limpio, nino_id, avatar)
    if nino is None:
        return plantillas.TemplateResponse(
            request,
            "entrar.html",
            {
                "codigo": codigo_limpio,
                "error": "El código de clase o el alias seleccionado no es válido.",
            },
        )

    request.session["nino_id"] = nino.id
    return RedirectResponse(url="/juego", status_code=status.HTTP_303_SEE_OTHER)


def _nino_en_sesion(request: Request, sesion: SesionDep) -> Nino | None:
    nino_id = request.session.get("nino_id")
    if not isinstance(nino_id, int):
        return None
    return sesion.get(Nino, nino_id)


@router.get("/juego", response_class=HTMLResponse)
def pagina_juego(request: Request, sesion: SesionDep):
    """Muestra las misiones, progreso, insignias y actividades disponibles para el niño."""
    nino = _nino_en_sesion(request, sesion)
    if nino is None or nino.id is None:
        return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)
    estado = servicio_mecanica.estado_juego_nino(sesion, nino.id)
    return plantillas.TemplateResponse(
        request,
        "juego.html",
        {
            "nino": nino,
            "misiones": estado["misiones"],
            "otras_actividades": estado["otras_actividades"],
            "nombres_avatares": servicio_ninos.NOMBRES_AVATARES,
        },
    )


@router.get("/juego/{actividad_id}", response_class=HTMLResponse)
def pagina_jugar_actividad(
    request: Request,
    actividad_id: int,
    sesion: SesionDep,
):
    """Muestra la pantalla interactiva para responder una actividad."""
    nino = _nino_en_sesion(request, sesion)
    if nino is None:
        return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)
    actividad = servicio_actividades.obtener_actividad(sesion, actividad_id)
    if actividad is None:
        return RedirectResponse(url="/juego", status_code=status.HTTP_303_SEE_OTHER)
    return plantillas.TemplateResponse(
        request,
        "jugar.html",
        {
            "nino": nino,
            "actividad": actividad,
        },
    )


@router.post("/salir")
def salir_nino(request: Request):
    """Cierra la sesión del niño y redirige al ingreso."""
    request.session.pop("nino_id", None)
    return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/docente/ingreso", response_class=HTMLResponse)
def pagina_ingreso_docente(request: Request):
    """Muestra el formulario de acceso del docente."""
    return plantillas.TemplateResponse(
        request,
        "docente_ingreso.html",
        {"usuario": "", "error": None},
    )


@router.post("/docente/ingreso")
def confirmar_ingreso_docente(
    request: Request,
    sesion: SesionDep,
    usuario: Annotated[str, Form()] = "",
    contrasena: Annotated[str, Form()] = "",
):
    """Autentica al docente y redirige a su reporte de progreso."""
    docente = servicio_docentes.autenticar(sesion, usuario.strip(), contrasena)
    if docente is None or docente.id is None:
        return plantillas.TemplateResponse(
            request,
            "docente_ingreso.html",
            {
                "usuario": usuario,
                "error": "Usuario o contraseña incorrectos.",
            },
        )
    request.session["docente_id"] = docente.id
    return RedirectResponse(
        url="/docente/reporte",
        status_code=status.HTTP_303_SEE_OTHER,
    )


def _docente_en_sesion(request: Request, sesion: SesionDep) -> Docente | None:
    docente_id = request.session.get("docente_id")
    if not isinstance(docente_id, int):
        return None
    return sesion.get(Docente, docente_id)


@router.get("/docente/reporte", response_class=HTMLResponse)
def pagina_reporte_docente(
    request: Request,
    sesion: SesionDep,
    alias: str | None = None,
):
    """Muestra la tabla de progreso de los niños para el docente autenticado."""
    docente = _docente_en_sesion(request, sesion)
    if docente is None:
        return RedirectResponse(
            url="/docente/ingreso",
            status_code=status.HTTP_303_SEE_OTHER,
        )
    filas = servicio_reporte.generar_reporte(sesion, alias)
    return plantillas.TemplateResponse(
        request,
        "reporte.html",
        {
            "docente": docente,
            "filas": filas,
            "alias": alias or "",
            "nombres_avatares": servicio_ninos.NOMBRES_AVATARES,
        },
    )


@router.post("/docente/salir")
def salir_pagina_docente(request: Request):
    """Cierra la sesión del docente y redirige al ingreso."""
    request.session.pop("docente_id", None)
    return RedirectResponse(
        url="/docente/ingreso",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.get("/sw.js")
def service_worker():
    """El service worker se sirve desde la raíz para controlar todo el sitio."""
    return FileResponse(
        CARPETA_APP / "static" / "sw.js",
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache"},
    )
