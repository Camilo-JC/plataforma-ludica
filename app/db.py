"""Conexión y gestión de sesiones de base de datos con SQLModel."""

import os
from collections.abc import Generator

from sqlmodel import Session, SQLModel, create_engine

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./plataforma.db")
_connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

motor = create_engine(DATABASE_URL, connect_args=_connect_args)

def crear_tablas() -> None:
    """Crea todas las tablas definidas en app.modelos si aún no existen."""
    import app.modelos  # noqa: F401

    SQLModel.metadata.create_all(motor)


def obtener_sesion() -> Generator[Session, None, None]:
    """Genera una sesión de SQLModel para cada petición y la cierra al finalizar."""
    with Session(motor) as sesion:
        yield sesion

