"""Dependencias compartidas de FastAPI para sesión de BD y usuarios autenticados."""

from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from sqlmodel import Session

from app.db import obtener_sesion
from app.modelos import Docente, Nino

SesionDep = Annotated[Session, Depends(obtener_sesion)]


def nino_actual(request: Request, sesion: SesionDep) -> Nino:
    """Devuelve el niño autenticado en la sesión o responde 401."""
    nino_id = request.session.get("nino_id")
    if not isinstance(nino_id, int):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Debes ingresar con tu clase y avatar.",
        )
    nino = sesion.get(Nino, nino_id)
    if nino is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesión de estudiante no válida.",
        )
    return nino


NinoDep = Annotated[Nino, Depends(nino_actual)]


def docente_actual(request: Request, sesion: SesionDep) -> Docente:
    """Devuelve el docente autenticado en la sesión o responde 401."""
    docente_id = request.session.get("docente_id")
    if not isinstance(docente_id, int):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Debes iniciar sesión como docente.",
        )
    docente = sesion.get(Docente, docente_id)
    if docente is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesión de docente no válida.",
        )
    return docente


DocenteDep = Annotated[Docente, Depends(docente_actual)]
